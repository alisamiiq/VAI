"""Cloud-Connected Tenant Pull/Push Bridge for VAI Desktop (``VAI.exe``).

Two clean halves live here:
1. **Server-side (Vercel / Cloud):** ``export_tenant_snapshot`` and
   ``import_tenant_push`` expose strict tenant- and role-scoped JSON sync over
   normal HTTPS session cookies (zero database credentials ever leave Vercel!).
2. **Client-side (Desktop ``VAI.exe``):** ``CloudAppBridge`` authenticates
   directly against ``https://vaisystem.vercel.app``, caches the user's hashed
   password + scoped academic data into local SQLite for 100% offline classroom
   use, and pushes offline attendance/lectures/biometrics back automatically
   whenever internet is available.
"""
from __future__ import annotations

from datetime import date as dt_date, datetime, time as dt_time
import http.client
from http.cookies import SimpleCookie
import json
import logging
import os
from pathlib import Path
import threading
import time
import urllib.error
from urllib.parse import urlsplit
import urllib.request

from sqlalchemy import delete as sa_delete, func, select

from app.core import security
from app.core.exceptions import AuthenticationError, PermissionDeniedError, ValidationError
from app.core.permissions import ADMIN_ROLE, P, Principal
from app.models import (
    Attendance,
    College,
    Department,
    Lecture,
    LectureStatus,
    Notification,
    NotificationRead,
    Permission,
    PushSubscription,
    Role,
    Section,
    Setting,
    Student,
    StudentStatus,
    Subject,
    TelegramLink,
    University,
    User,
    UserSession,
)
from app.services import scope
from app.services.container import ServiceContainer
from app.utils.qrcode_svg import student_qr_payload

DIRTY_STUDENTS_KEY = "cloud:dirty_students"
DELETED_STUDENTS_KEY = "cloud:deleted_students"
OFFLINE_DIRTY_KEY = "cloud:offline_dirty"


def _read_setting_set(s, key: str) -> set[str]:
    row = s.get(Setting, key)
    if row is None or not row.value:
        return set()
    try:
        data = json.loads(row.value)
        if isinstance(data, list):
            return {str(x).strip().lower() for x in data if str(x).strip()}
    except Exception:
        pass
    return set()


def _write_setting_set(s, key: str, values: set[str]) -> None:
    enc = json.dumps(sorted(values), ensure_ascii=False)
    row = s.get(Setting, key)
    if row is None:
        s.add(Setting(key=key, value=enc))
    else:
        row.value = enc


def _purge_student_and_data(s, st: Student, stu_role_id: int | None) -> None:
    """Delete a student plus ALL dependent records (attendance, pushes, notifications, portal user)."""
    s.execute(sa_delete(Attendance).where(Attendance.student_id == st.id))
    s.execute(sa_delete(PushSubscription).where(PushSubscription.student_id == st.id))
    s.execute(sa_delete(Notification).where(Notification.target_student_id == st.id))
    if stu_role_id is not None and st.student_number:
        stu_user = s.scalar(select(User).where(
            func.lower(User.username) == st.student_number.strip().lower(),
            User.role_id == stu_role_id,
        ))
        if stu_user is not None:
            s.execute(sa_delete(UserSession).where(UserSession.user_id == stu_user.id))
            s.execute(sa_delete(TelegramLink).where(TelegramLink.user_id == stu_user.id))
            s.execute(sa_delete(NotificationRead).where(NotificationRead.user_id == stu_user.id))
            s.execute(sa_delete(PushSubscription).where(PushSubscription.user_id == stu_user.id))
            s.delete(stu_user)
    s.delete(st)

_log = logging.getLogger("vai.cloud_bridge")
_LEC_RANK = {LectureStatus.SCHEDULED: 0, LectureStatus.ACTIVE: 1, LectureStatus.CLOSED: 2}


def _parse_iso_date(raw) -> dt_date | None:
    if isinstance(raw, dt_date) and not isinstance(raw, datetime):
        return raw
    s = str(raw or "").strip()[:10]
    if not s:
        return None
    try:
        return dt_date.fromisoformat(s)
    except ValueError:
        return None


def _parse_iso_time(raw) -> dt_time | None:
    if isinstance(raw, dt_time):
        return raw
    s = str(raw or "").strip()
    if not s:
        return None
    try:
        return dt_time.fromisoformat(s[:8])
    except ValueError:
        return None


def _parse_iso_dt(raw) -> datetime | None:
    if isinstance(raw, datetime):
        return raw
    s = str(raw or "").strip()
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)
    except ValueError:
        return None


def _iso(v) -> str | None:
    if v is None:
        return None
    if isinstance(v, (datetime, dt_date, dt_time)):
        return v.isoformat()
    return str(v)


def _is_assigned_instructor(s, p: Principal) -> bool:
    return scope.is_subject_locked_instructor(s, p)


# ---------------------------------------------------------------------------
# Server-Side (Cloud API)
# ---------------------------------------------------------------------------
def export_tenant_snapshot(services: ServiceContainer) -> dict:
    """Export ONLY the authenticated principal's scoped academic snapshot."""
    p = services.auth.current_principal()
    with services.db.session() as s:
        col_info = None
        if p.college_id is not None:
            col = s.get(College, p.college_id)
            if col is not None:
                uni_name, col_name = scope.tenant_institution_names(s, p, services.ctx.settings)
                col_info = {
                    "name": col_name,
                    "university_name": uni_name,
                    "is_active": bool(col.is_active),
                    "college_named": bool(services.ctx.settings.raw_college_value(p.college_id, "college_name")),
                }

        d_pred = scope.department_filter(s, p)
        dept_rows = list(s.scalars(select(Department).where(d_pred))) if d_pred is not None else list(s.scalars(select(Department)))
        dept_by_id = {d.id: d for d in dept_rows}
        departments = [{"name": d.name, "code": d.code} for d in dept_rows]

        allowed_sec_ids = scope.section_ids(s, p)
        if allowed_sec_ids is None:
            sec_rows = list(s.scalars(select(Section)).unique())
        elif allowed_sec_ids:
            sec_rows = list(s.scalars(select(Section).where(Section.id.in_(allowed_sec_ids))).unique())
        else:
            sec_rows = []
        sec_by_id = {x.id: x for x in sec_rows}

        allowed_sub_ids = scope.subject_ids(s, p)
        if allowed_sub_ids is None:
            sub_rows = list(s.scalars(select(Subject)).unique())
        elif allowed_sub_ids:
            sub_rows = list(s.scalars(select(Subject).where(Subject.id.in_(allowed_sub_ids))).unique())
        else:
            sub_rows = []
        allowed_sub_codes = {x.code.upper() for x in sub_rows}
        subjects = [{
            "code": x.code,
            "name": x.name,
            "instructor_name": x.instructor_name,
            "assigned_to_me": bool(x.instructor_user_id == p.user_id),
        } for x in sub_rows]

        sections = [{
            "name": x.name,
            "dept_name": x.department.name if x.department else "",
            "stage": x.stage or "",
            "subject_codes": [sub.code for sub in x.subjects if sub.code.upper() in allowed_sub_codes],
        } for x in sec_rows if x.department is not None]

        st_pred = scope.student_filter(s, p)
        st_rows = list(s.scalars(select(Student).where(st_pred)).unique()) if st_pred is not None else list(s.scalars(select(Student)).unique())
        qr_secret = services.ctx.config.auth_secret or "VAI-QR-KEY"
        students = [{
            "student_number": st.student_number,
            "full_name": st.full_name,
            "dept_name": st.department.name if st.department else None,
            "sec_name": st.section.name if st.section else None,
            "stage": st.stage or "",
            "gender": st.gender or "",
            "phone": st.phone,
            "email": st.email,
            "fingerprint_id": st.fingerprint_id,
            "nfc_uid": st.nfc_uid,
            "face_descriptor": st.face_descriptor,
            "qr_payload": student_qr_payload(st.student_number, secret=qr_secret),
            "status": st.status,
        } for st in st_rows]

        lec_pred = scope.lecture_filter(s, p)
        lec_rows = list(s.scalars(select(Lecture).where(lec_pred)).unique()) if lec_pred is not None else list(s.scalars(select(Lecture)).unique())
        lec_ids = [l.id for l in lec_rows]
        lectures = [{
            "subject_code": l.subject.code,
            "dept_name": l.section.department.name if l.section and l.section.department else "",
            "sec_name": l.section.name if l.section else "",
            "instructor_name": l.instructor_name or "",
            "date": _iso(l.date),
            "start_time": _iso(l.start_time),
            "end_time": _iso(l.end_time),
            "room": l.room or "",
            "attendance_timing": l.attendance_timing or "",
            "status": l.status,
            "opened_at": _iso(l.opened_at),
            "closed_at": _iso(l.closed_at),
        } for l in lec_rows if l.subject is not None and l.section is not None]

        attendance = []
        if lec_ids:
            att_rows = list(s.scalars(select(Attendance).where(Attendance.lecture_id.in_(lec_ids))).unique())
            st_id_set = {st.id for st in st_rows}
            for r in att_rows:
                if r.student_id not in st_id_set:
                    continue
                attendance.append({
                    "student_number": r.student.student_number,
                    "subject_code": r.lecture.subject.code,
                    "dept_name": r.lecture.section.department.name if r.lecture.section and r.lecture.section.department else "",
                    "sec_name": r.lecture.section.name if r.lecture.section else "",
                    "lec_date": _iso(r.lecture.date),
                    "start_time": _iso(r.lecture.start_time),
                    "date": _iso(r.date),
                    "recorded_at": _iso(r.recorded_at),
                    "status": r.status,
                    "method": r.method,
                })

        schedules = []
        for srow in s.scalars(select(Setting).where(Setting.key.like("sched:d:%"))):
            parts = srow.key.split(":")
            if len(parts) == 5 and parts[0] == "sched" and parts[1] == "d" and parts[3] == "s":
                try:
                    did_i, sid_i = int(parts[2]), int(parts[4])
                except ValueError:
                    continue
                d_obj = dept_by_id.get(did_i)
                if d_obj is None:
                    continue
                if sid_i:
                    s_obj = sec_by_id.get(sid_i)
                    if s_obj is None:
                        continue
                    sec_name = s_obj.name
                else:
                    sec_name = ""
                schedules.append({"dept_name": d_obj.name, "sec_name": sec_name, "value": srow.value})

        return {
            "user": {
                "name": p.name,
                "username": p.username,
                "role": p.role,
                "is_primary": bool(p.is_primary),
                "is_platform_developer": bool(p.is_platform_developer),
                "permissions": sorted(p.permissions),
                "college": col_info,
            },
            "colleges": [
                {
                    "name": c.name,
                    "university_name": c.university.name if c.university else "",
                    "is_active": bool(c.is_active),
                }
                for c in s.scalars(select(College))
            ] if p.is_platform_developer else [],
            "departments": departments,
            "sections": sections,
            "subjects": subjects,
            "students": students,
            "schedules": schedules,
            "lectures": lectures,
            "attendance": attendance,
        }


def import_tenant_push(services: ServiceContainer, payload: dict) -> dict:
    """Safely merge offline lectures, attendance, and student biometrics into cloud DB."""
    p = services.auth.current_principal()
    if p.role == "Student":
        raise PermissionDeniedError("Students cannot push sync payloads.")

    can_sec = p.has(P.MANAGE_SECTIONS)
    can_lec = p.has_any(P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE)
    can_att = p.has_any(P.RECORD_ATTENDANCE, P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES)
    can_stu = p.has_any(P.MANAGE_STUDENTS, P.RECORD_ATTENDANCE)
    if not (can_sec or can_lec or can_att or can_stu):
        raise PermissionDeniedError("Missing sync push permissions.")

    counts = {"departments": 0, "sections": 0, "students": 0, "deleted_students": 0, "lectures": 0, "attendance": 0, "biometrics": 0}
    raw_depts = payload.get("departments") if isinstance(payload.get("departments"), list) else []
    raw_secs = payload.get("sections") if isinstance(payload.get("sections"), list) else []
    raw_stus = payload.get("students") if isinstance(payload.get("students"), list) else []
    raw_del_stus = payload.get("deleted_student_numbers") if isinstance(payload.get("deleted_student_numbers"), list) else []
    raw_lecs = payload.get("lectures") if isinstance(payload.get("lectures"), list) else []
    raw_att = payload.get("attendance") if isinstance(payload.get("attendance"), list) else []
    raw_bio = payload.get("biometrics") if isinstance(payload.get("biometrics"), list) else []
    del_set = {str(x).strip().lower() for x in raw_del_stus if str(x).strip()}

    with services.db.session() as s:
        d_pred = scope.department_filter(s, p)
        depts = list(s.scalars(select(Department).where(d_pred))) if d_pred is not None else list(s.scalars(select(Department)))
        dept_by_name = {d.name.lower(): d for d in depts}
        if can_sec:
            for d in raw_depts:
                if not isinstance(d, dict):
                    continue
                dname = str(d.get("name") or "").strip()[:120]
                if not dname or dname.lower() in dept_by_name:
                    continue
                dobj = Department(name=dname, code=str(d.get("code") or "")[:16] or None, college_id=p.college_id)
                s.add(dobj)
                s.flush()
                depts.append(dobj)
                dept_by_name[dname.lower()] = dobj
                counts["departments"] += 1
        dept_ids = {d.id for d in depts}

        allowed_sec_ids = scope.section_ids(s, p)
        sec_rows = (
            list(s.scalars(select(Section)).unique())
            if allowed_sec_ids is None
            else (list(s.scalars(select(Section).where(Section.id.in_(allowed_sec_ids))).unique()) if allowed_sec_ids else [])
        )
        sec_by_key = {
            (x.department.name.lower(), x.name.lower()): x
            for x in sec_rows
            if x.department is not None and x.department_id in dept_ids
        }
        if can_sec:
            for sc in raw_secs:
                if not isinstance(sc, dict):
                    continue
                dname = str(sc.get("dept_name") or "").strip().lower()
                sname = str(sc.get("name") or "").strip()[:64]
                d_obj = dept_by_name.get(dname)
                if d_obj is None or not sname:
                    continue
                skey = (dname, sname.lower())
                if skey not in sec_by_key:
                    sobj = Section(name=sname, department_id=d_obj.id, stage=str(sc.get("stage") or "")[:32])
                    s.add(sobj)
                    s.flush()
                    sec_by_key[skey] = sobj
                    counts["sections"] += 1

        allowed_sub_ids = scope.subject_ids(s, p)
        if allowed_sub_ids is None:
            sub_rows = list(s.scalars(select(Subject)).unique())
        elif allowed_sub_ids:
            sub_rows = list(s.scalars(select(Subject).where(Subject.id.in_(allowed_sub_ids))).unique())
        else:
            sub_rows = []
        sub_by_code = {x.code.upper(): x for x in sub_rows}

        st_pred = scope.student_filter(s, p)
        st_rows = list(s.scalars(select(Student).where(st_pred)).unique()) if st_pred is not None else list(s.scalars(select(Student)).unique())
        st_by_num = {st.student_number.lower(): st for st in st_rows}
        # 0. Apply tombstones (deleted students) strictly within caller's scope FIRST
        if p.has(P.MANAGE_STUDENTS) and del_set:
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            for dkey in list(del_set):
                target = st_by_num.pop(dkey, None)
                if target is not None:
                    _purge_student_and_data(s, target, stu_role_id)
                    counts["deleted_students"] += 1
            s.flush()
            st_rows = list(st_by_num.values())
        used_fps = {st.fingerprint_id for st in st_rows if st.fingerprint_id}
        used_nfcs = {st.nfc_uid for st in st_rows if st.nfc_uid}
        if p.has(P.MANAGE_STUDENTS):
            for st in raw_stus:
                if not isinstance(st, dict):
                    continue
                snum = str(st.get("student_number") or "").strip()[:32]
                if not snum or snum.lower() in del_set:
                    continue
                dname = str(st.get("dept_name") or "").strip().lower()
                sname = str(st.get("sec_name") or "").strip().lower()
                d_obj = dept_by_name.get(dname) if dname else None
                sec_obj = sec_by_key.get((dname, sname)) if (dname and sname) else None
                if snum.lower() in st_by_num:
                    ex = st_by_num[snum.lower()]
                    if st.get("full_name"):
                        ex.full_name = str(st["full_name"])[:160]
                    if d_obj is not None:
                        ex.department_id = d_obj.id
                    if sec_obj is not None:
                        ex.section_id = sec_obj.id
                        if d_obj is None:
                            ex.department_id = sec_obj.department_id
                    if "stage" in st and st.get("stage") is not None:
                        ex.stage = str(st.get("stage") or "")[:32]
                    if "gender" in st and st.get("gender") is not None:
                        ex.gender = str(st.get("gender") or "")[:16]
                    if "phone" in st and st.get("phone") is not None:
                        ex.phone = st.get("phone")
                    if "email" in st and st.get("email") is not None:
                        ex.email = st.get("email")
                    st_status = str(st.get("status") or "")
                    if st_status in StudentStatus.ALL:
                        ex.status = st_status
                    if st.get("face_descriptor"):
                        ex.face_descriptor = str(st["face_descriptor"])
                    nfc_upd = str(st.get("nfc_uid") or "").strip() or None
                    if nfc_upd and nfc_upd != ex.nfc_uid and nfc_upd not in used_nfcs:
                        ex.nfc_uid = nfc_upd
                        used_nfcs.add(nfc_upd)
                    continue
                # Avoid unique collisions with students outside scope
                if s.scalar(select(Student.id).where(Student.student_number == snum)) is not None:
                    continue
                fp = str(st.get("fingerprint_id") or "").strip() or None
                if fp and fp in used_fps:
                    fp = None
                elif fp:
                    used_fps.add(fp)
                nfc = str(st.get("nfc_uid") or "").strip() or None
                if nfc and nfc in used_nfcs:
                    nfc = None
                elif nfc:
                    used_nfcs.add(nfc)
                status_val = str(st.get("status") or StudentStatus.ACTIVE)
                if status_val not in StudentStatus.ALL:
                    status_val = StudentStatus.ACTIVE
                obj = Student(
                    student_number=snum,
                    full_name=str(st.get("full_name") or snum)[:160],
                    department_id=d_obj.id if d_obj else (sec_obj.department_id if sec_obj else None),
                    section_id=sec_obj.id if sec_obj else None,
                    stage=str(st.get("stage") or "")[:32],
                    gender=str(st.get("gender") or "")[:16],
                    phone=st.get("phone"),
                    email=st.get("email"),
                    fingerprint_id=fp,
                    nfc_uid=nfc,
                    face_descriptor=st.get("face_descriptor"),
                    status=status_val,
                )
                s.add(obj)
                s.flush()
                st_by_num[snum.lower()] = obj
                counts["students"] += 1

        lec_pred = scope.lecture_filter(s, p)
        lec_rows = list(s.scalars(select(Lecture).where(lec_pred)).unique()) if lec_pred is not None else list(s.scalars(select(Lecture)).unique())
        lec_by_key = {
            (
                l.subject.code.upper(),
                l.section.department.name.lower() if l.section and l.section.department else "",
                l.section.name.lower() if l.section else "",
                l.date,
                l.start_time,
            ): l
            for l in lec_rows
            if l.subject is not None and l.section is not None
        }

        # 1. Biometrics (non-destructive backfill / update for authorized scope)
        if can_stu:
            for item in raw_bio:
                if not isinstance(item, dict):
                    continue
                snum = str(item.get("student_number") or "").strip().lower()
                st = st_by_num.get(snum)
                if st is None:
                    continue
                changed = False
                fd = item.get("face_descriptor")
                if fd and not st.face_descriptor:
                    st.face_descriptor = str(fd)
                    changed = True
                nfc = str(item.get("nfc_uid") or "").strip() or None
                if nfc and not st.nfc_uid and nfc not in used_nfcs:
                    st.nfc_uid = nfc
                    used_nfcs.add(nfc)
                    changed = True
                if changed:
                    counts["biometrics"] += 1

        # 2. Lectures (strictly within principal's allowed subjects & sections)
        if can_lec:
            locked = _is_assigned_instructor(s, p)
            for l in raw_lecs:
                if not isinstance(l, dict):
                    continue
                code = str(l.get("subject_code") or "").strip().upper()
                dname = str(l.get("dept_name") or "").strip().lower()
                sname = str(l.get("sec_name") or "").strip().lower()
                ldate = _parse_iso_date(l.get("date"))
                st_time = _parse_iso_time(l.get("start_time"))
                en_time = _parse_iso_time(l.get("end_time"))
                if not code or not ldate or not st_time or not en_time or en_time <= st_time:
                    continue
                sub = sub_by_code.get(code)
                sec = sec_by_key.get((dname, sname))
                if sub is None or sec is None:
                    continue
                if locked and sub.instructor_user_id != p.user_id:
                    continue
                key = (code, dname, sname, ldate, st_time)
                obj = lec_by_key.get(key)
                status = str(l.get("status") or LectureStatus.SCHEDULED)
                if status not in _LEC_RANK:
                    status = LectureStatus.SCHEDULED
                if obj is None:
                    obj = Lecture(
                        subject_id=sub.id,
                        section_id=sec.id,
                        instructor_name=str(l.get("instructor_name") or p.name)[:120],
                        instructor_user_id=sub.instructor_user_id or (p.user_id if locked else None),
                        date=ldate,
                        start_time=st_time,
                        end_time=en_time,
                        room=str(l.get("room") or "")[:48],
                        attendance_timing=str(l.get("attendance_timing") or "")[:16],
                        status=status,
                        opened_at=_parse_iso_dt(l.get("opened_at")),
                        closed_at=_parse_iso_dt(l.get("closed_at")),
                    )
                    s.add(obj)
                    s.flush()
                    lec_by_key[key] = obj
                    counts["lectures"] += 1
                elif _LEC_RANK.get(status, 0) > _LEC_RANK.get(obj.status, 0):
                    obj.status = status
                    obj.opened_at = obj.opened_at or _parse_iso_dt(l.get("opened_at"))
                    obj.closed_at = obj.closed_at or _parse_iso_dt(l.get("closed_at"))
                    counts["lectures"] += 1

        # 3. Attendance records (scoped strictly to relevant lectures)
        if can_att:
            rel_lec_ids = [l.id for l in lec_by_key.values()]
            existing_att = (
                {
                    (r.student_id, r.lecture_id, r.date): r
                    for r in s.scalars(select(Attendance).where(Attendance.lecture_id.in_(rel_lec_ids)))
                }
                if rel_lec_ids else {}
            )
            valid_statuses = {"present", "late", "absent", "excused"}
            for r in raw_att:
                if not isinstance(r, dict):
                    continue
                snum = str(r.get("student_number") or "").strip().lower()
                st = st_by_num.get(snum)
                code = str(r.get("subject_code") or "").strip().upper()
                dname = str(r.get("dept_name") or "").strip().lower()
                sname = str(r.get("sec_name") or "").strip().lower()
                ldate = _parse_iso_date(r.get("lec_date"))
                st_time = _parse_iso_time(r.get("start_time"))
                adate = _parse_iso_date(r.get("date")) or ldate
                status = str(r.get("status") or "").strip().lower()
                if st is None or not ldate or not st_time or not adate or status not in valid_statuses:
                    continue
                lec = lec_by_key.get((code, dname, sname, ldate, st_time))
                if lec is None:
                    continue
                akey = (st.id, lec.id, adate)
                if akey not in existing_att:
                    att = Attendance(
                        student_id=st.id,
                        lecture_id=lec.id,
                        date=adate,
                        recorded_at=_parse_iso_dt(r.get("recorded_at")) or datetime.now(),
                        status=status,
                        method=str(r.get("method") or "manual")[:24],
                    )
                    s.add(att)
                    existing_att[akey] = att
                    counts["attendance"] += 1

        qr_secret = services.ctx.config.auth_secret or "VAI-QR-KEY"
        qr_payloads = {
            st.student_number: student_qr_payload(st.student_number, secret=qr_secret)
            for st in st_by_num.values()
        }
        services.sync.audit(s, "sync.tenant_push", principal=p, entity_type="sync", details=counts)
    return {"ok": True, "merged": counts, "qr_payloads": qr_payloads}


# ---------------------------------------------------------------------------
# Desktop Client Bridge (runs inside VAI.exe when VAI_CLOUD_APP_URL is set)
# ---------------------------------------------------------------------------
def _extract_cookie(headers, name: str = "vai_session") -> str | None:
    raw_list = headers.get_all("Set-Cookie") or []
    for raw in raw_list:
        c = SimpleCookie()
        try:
            c.load(raw)
        except Exception:
            continue
        if name in c and c[name].value:
            return c[name].value
    return None


class CloudAppBridge:
    """HTTPS-based cloud auth + offline-cache sync bridge for ``VAI.exe``."""

    def __init__(self, base_url: str | None = None) -> None:
        self._explicit_url = (base_url or "").strip().rstrip("/")
        self._sessions: dict[str, tuple[str, str]] = {}  # study_mode -> (cookie_val, username)
        self._lock = threading.Lock()
        self._push_lock = threading.Lock()
        self._pull_lock = threading.Lock()
        self._sessions_loaded = False
        self._last_pull_mono: dict[str, float] = {}
        self._last_offline_mono: dict[str, float] = {}
        self._offline_until: dict[str, float] = {}
        self._tlocal = threading.local()
        self._last_sync_at: datetime | None = None
        self._last_status: str = "idle"
        self._last_error: str | None = None
        self._sync_rev: int = 0
        self._session_expired: dict[str, bool] = {}

    def reset_offline_cooldown(self, study_mode: str | None = None) -> None:
        with self._lock:
            if study_mode is None:
                self._offline_until.clear()
                self._last_offline_mono.clear()
            else:
                self._offline_until.pop(study_mode, None)
                self._last_offline_mono.pop(study_mode, None)

    def _is_in_offline_cooldown(self, study_mode: str) -> bool:
        with self._lock:
            until = self._offline_until.get(study_mode, 0.0)
        return bool(until and time.monotonic() < until)

    def _mark_offline(self, study_mode: str, err: str = "", cooldown: float = 15.0) -> None:
        now_m = time.monotonic()
        with self._lock:
            self._offline_until[study_mode] = now_m + cooldown
            self._last_offline_mono[study_mode] = now_m
        self._last_status = "offline"
        if err:
            self._last_error = err[:180]

    def _close_thread_conn(self) -> None:
        conn = getattr(self._tlocal, "conn", None)
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass
            self._tlocal.conn = None
            self._tlocal.conn_base = None

    def _http_exchange(
        self,
        method: str,
        path_and_query: str,
        *,
        body: bytes = b"",
        headers: dict[str, str] | None = None,
        timeout: float = 15.0,
    ) -> tuple[int, bytes, http.client.HTTPMessage]:
        """Thread-local HTTP/HTTPS Keep-Alive request with 1 automatic stale-socket retry."""
        base = self.base_url
        parts = urlsplit(base)
        scheme = (parts.scheme or "https").lower()
        host = parts.hostname or ""
        port = parts.port or (443 if scheme == "https" else 80)
        base_path = (parts.path or "").rstrip("/")
        full_target = f"{base_path}{path_and_query}" if path_and_query.startswith("/") else f"{base_path}/{path_and_query}"
        req_headers = {
            "Accept-Encoding": "identity",
            "User-Agent": "VAI-Desktop/1.25",
            "Connection": "keep-alive",
        }
        if headers:
            req_headers.update(headers)
        if body:
            req_headers["Content-Length"] = str(len(body))
        elif method.upper() in ("POST", "PUT", "PATCH"):
            req_headers.setdefault("Content-Length", "0")

        for attempt in range(2):
            conn = getattr(self._tlocal, "conn", None)
            conn_base = getattr(self._tlocal, "conn_base", None)
            if conn is None or conn_base != base:
                self._close_thread_conn()
                if scheme == "https":
                    conn = http.client.HTTPSConnection(host, port, timeout=timeout)
                else:
                    conn = http.client.HTTPConnection(host, port, timeout=timeout)
                self._tlocal.conn = conn
                self._tlocal.conn_base = base
            else:
                try:
                    conn.timeout = timeout
                    if getattr(conn, "sock", None) is not None:
                        conn.sock.settimeout(timeout)
                except Exception:
                    pass
            try:
                conn.request(method.upper(), full_target, body=(body if body else None), headers=req_headers)
                resp = conn.getresponse()
                resp_body = resp.read()
                resp_headers = resp.headers
                status = int(resp.status)
                if resp_headers.get("Connection", "").lower() == "close":
                    self._close_thread_conn()
                return status, resp_body, resp_headers
            except (http.client.RemoteDisconnected, http.client.BadStatusLine,
                    BrokenPipeError, ConnectionResetError):
                self._close_thread_conn()
                if attempt == 0:
                    continue
                raise
            except (OSError, TimeoutError, http.client.HTTPException):
                self._close_thread_conn()
                raise
        raise ConnectionError("Cloud connection failed")

    @staticmethod
    def mark_offline_dirty(services: ServiceContainer, dirty: bool = True) -> None:
        try:
            with services.db.session() as s:
                val = "true" if dirty else "false"
                row = s.get(Setting, OFFLINE_DIRTY_KEY)
                if row is None:
                    s.add(Setting(key=OFFLINE_DIRTY_KEY, value=val))
                else:
                    row.value = val
        except Exception:
            pass

    @staticmethod
    def has_offline_dirty(services: ServiceContainer | None) -> bool:
        if services is None:
            return False
        try:
            with services.db.session() as s:
                row = s.get(Setting, OFFLINE_DIRTY_KEY)
                if row is not None and row.value == "true":
                    return True
                if _read_setting_set(s, DIRTY_STUDENTS_KEY):
                    return True
                if _read_setting_set(s, DELETED_STUDENTS_KEY):
                    return True
        except Exception:
            pass
        return False

    def get_sync_rev(self, study_mode: str = "morning") -> int:
        with self._lock:
            return self._sync_rev

    def _bump_sync_rev(self) -> None:
        with self._lock:
            self._sync_rev += 1

    @staticmethod
    def mark_dirty_students(services: ServiceContainer, student_numbers) -> None:
        nums = {str(x).strip().lower() for x in (student_numbers or []) if str(x).strip()}
        if not nums:
            return
        try:
            with services.db.session() as s:
                dirty = _read_setting_set(s, DIRTY_STUDENTS_KEY)
                deleted = _read_setting_set(s, DELETED_STUDENTS_KEY)
                dirty.update(nums)
                deleted.difference_update(nums)
                _write_setting_set(s, DIRTY_STUDENTS_KEY, dirty)
                _write_setting_set(s, DELETED_STUDENTS_KEY, deleted)
        except Exception:
            pass

    @staticmethod
    def mark_deleted_students(services: ServiceContainer, student_numbers) -> None:
        nums = {str(x).strip().lower() for x in (student_numbers or []) if str(x).strip()}
        if not nums:
            return
        try:
            with services.db.session() as s:
                dirty = _read_setting_set(s, DIRTY_STUDENTS_KEY)
                deleted = _read_setting_set(s, DELETED_STUDENTS_KEY)
                deleted.update(nums)
                dirty.difference_update(nums)
                _write_setting_set(s, DIRTY_STUDENTS_KEY, dirty)
                _write_setting_set(s, DELETED_STUDENTS_KEY, deleted)
        except Exception:
            pass

    def verify_or_clear_session_user(self, study_mode: str, username: str,
                                     services: ServiceContainer | None = None) -> bool:
        """Ensure saved cloud session belongs to ``username``; otherwise clear it."""
        if services is not None:
            self._load_sessions(services)
        uname = str(username or "").strip().lower()
        with self._lock:
            sess = self._sessions.get(study_mode)
        if sess is not None and sess[1].lower() != uname:
            self.clear_session(study_mode, services)
            return False
        return sess is not None

    @staticmethod
    def _session_file(services: ServiceContainer) -> Path:
        return services.ctx.config.data_dir / ".vai_cloud_sessions.json"

    def _load_sessions(self, services: ServiceContainer | None) -> None:
        if services is None:
            return
        with self._lock:
            if self._sessions_loaded:
                return
            self._sessions_loaded = True
            sf = self._session_file(services)
            if sf.is_file():
                try:
                    raw = json.loads(sf.read_text(encoding="utf-8"))
                    if isinstance(raw, dict):
                        for mode, entry in raw.items():
                            if isinstance(entry, list) and len(entry) == 2 and entry[0] and entry[1]:
                                self._sessions[str(mode)] = (str(entry[0]), str(entry[1]))
                except Exception:
                    pass

    def _save_sessions(self, services: ServiceContainer | None) -> None:
        if services is None:
            return
        try:
            sf = self._session_file(services)
            sf.parent.mkdir(parents=True, exist_ok=True)
            with self._lock:
                data = {m: [c, u] for m, (c, u) in self._sessions.items()}
            sf.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    @property
    def base_url(self) -> str:
        if self._explicit_url:
            return self._explicit_url
        return (os.environ.get("VAI_CLOUD_APP_URL") or "").strip().rstrip("/")

    @property
    def enabled(self) -> bool:
        return bool(self.base_url)

    def has_session(self, study_mode: str = "morning", services: ServiceContainer | None = None) -> bool:
        if services is not None:
            self._load_sessions(services)
        with self._lock:
            return study_mode in self._sessions

    def status(self, study_mode: str = "morning", services: ServiceContainer | None = None) -> dict:
        with self._lock:
            rev = self._sync_rev
            expired = bool(self._session_expired.get(study_mode, False))
            last_st = self._last_status
            in_off = bool(self._offline_until.get(study_mode, 0.0) and time.monotonic() < self._offline_until.get(study_mode, 0.0))
        return {
            "enabled": self.enabled,
            "cloud_url": self.base_url,
            "connected": self.has_session(study_mode, services),
            "online_live": (last_st == "live" and not in_off and not expired),
            "offline_dirty": self.has_offline_dirty(services) if services is not None else False,
            "last_sync_at": self._last_sync_at,
            "last_status": "session_expired" if expired else ("offline" if in_off else last_st),
            "last_error": self._last_error,
            "sync_rev": rev,
            "session_expired": expired,
        }

    def clear_session(self, study_mode: str = "morning", services: ServiceContainer | None = None) -> None:
        with self._lock:
            self._sessions.pop(study_mode, None)
            self._last_pull_mono.pop(study_mode, None)
            self._last_offline_mono.pop(study_mode, None)
            self._offline_until.pop(study_mode, None)
            self._session_expired.pop(study_mode, None)
        self._save_sessions(services)

    def probe_auth_status(self, services: ServiceContainer, study_mode: str = "morning") -> tuple[str, dict | None]:
        """Check live cloud auth status.

        Returns ``("online", data)``, ``("online_no_session", data)``, or ``("offline", None)``.
        """
        if not self.enabled:
            return "offline", None
        self._load_sessions(services)
        if self._is_in_offline_cooldown(study_mode):
            return "offline", None
        with self._lock:
            sess = self._sessions.get(study_mode)
        headers = {"X-VAI-CSRF": "1", "X-VAI-Study": study_mode}
        if sess:
            headers["Cookie"] = f"vai_session={sess[0]}; vai_study_mode={study_mode}"
        try:
            st, body, _ = self._http_exchange(
                "GET", "/api/auth/status", headers=headers,
                timeout=(5.0 if sess else 2.5),
            )
            if st == 200:
                data = json.loads(body.decode("utf-8", errors="replace")) if body else {}
                self.reset_offline_cooldown(study_mode)
                self._last_error = None
                if sess:
                    if isinstance(data, dict) and data.get("user") is not None:
                        self._last_status = "live"
                        return "online", data
                    # Cloud session expired / logged out
                    self.clear_session(study_mode, services)
                    with self._lock:
                        self._session_expired[study_mode] = True
                    return "online_no_session", data
                self._last_status = "ready"
                return "online_no_session", data
            if st in (502, 503, 504):
                self._mark_offline(study_mode, f"HTTP {st}")
                return "offline", None
            return "offline", None
        except (OSError, TimeoutError, http.client.HTTPException, ValueError) as exc:
            self._mark_offline(study_mode, str(exc))
            return "offline", None

    def proxy_request(
        self,
        services: ServiceContainer,
        method: str,
        path_and_query: str,
        *,
        body: bytes = b"",
        content_type: str = "",
        portal_header: str = "",
        study_mode: str = "morning",
        timeout: float = 15.0,
    ) -> dict | None:
        """Proxy an API call live to Cloud; return ``None`` to fall back to offline SQLite."""
        if not self.enabled:
            return None
        self._load_sessions(services)
        if self._is_in_offline_cooldown(study_mode):
            return None
        with self._lock:
            sess = self._sessions.get(study_mode)
        if not sess:
            return None

        # Pre-flush any queued offline writes before forwarding live requests
        if self.has_offline_dirty(services):
            flush_res = self.push_now(services, study_mode, timeout=8.0, wait=True)
            if not flush_res.get("online") and flush_res.get("status") not in ("busy", "no_cloud_session"):
                self._mark_offline(study_mode, str(flush_res.get("error") or "offline"))
                return None

        cookie, uname = sess
        headers = {
            "X-VAI-CSRF": "1",
            "X-VAI-Study": study_mode,
            "Cookie": f"vai_session={cookie}; vai_study_mode={study_mode}",
        }
        if content_type:
            headers["Content-Type"] = content_type
        if portal_header:
            headers["X-VAI-Portal"] = portal_header

        try:
            status, resp_body, resp_headers = self._http_exchange(
                method, path_and_query, body=body, headers=headers, timeout=timeout,
            )
        except (OSError, TimeoutError, http.client.HTTPException) as exc:
            self._mark_offline(study_mode, str(exc))
            return None

        if status in (502, 503, 504):
            self._mark_offline(study_mode, f"HTTP {status}")
            return None

        resp_ct = resp_headers.get("Content-Type", "application/json; charset=utf-8")
        resp_cd = resp_headers.get("Content-Disposition", "")
        if status == 401:
            self.clear_session(study_mode, services)
            with self._lock:
                self._session_expired[study_mode] = True
            self._last_status = "session_expired"
            self._last_error = "HTTP 401"
            return {
                "status": 401,
                "body": resp_body,
                "content_type": resp_ct,
                "content_disposition": "",
                "clear_cookie": True,
            }

        new_cookie = _extract_cookie(resp_headers, "vai_session")
        if new_cookie and new_cookie != cookie:
            with self._lock:
                self._sessions[study_mode] = (new_cookie, uname)
            self._save_sessions(services)

        self.reset_offline_cooldown(study_mode)
        with self._lock:
            self._session_expired.pop(study_mode, None)
        self._last_sync_at = datetime.now().replace(microsecond=0)
        self._last_status = "live"
        self._last_error = None
        return {
            "status": status,
            "body": resp_body,
            "content_type": resp_ct,
            "content_disposition": resp_cd,
            "clear_cookie": False,
        }

    def notify_cloud_logout(self, services: ServiceContainer, study_mode: str = "morning") -> None:
        if not self.enabled:
            return
        self._load_sessions(services)
        with self._lock:
            sess = self._sessions.get(study_mode)
        if not sess:
            return
        try:
            self._http_exchange(
                "POST", "/api/auth/logout", body=b"{}",
                headers={
                    "Content-Type": "application/json",
                    "X-VAI-CSRF": "1",
                    "X-VAI-Study": study_mode,
                    "Cookie": f"vai_session={sess[0]}; vai_study_mode={study_mode}",
                },
                timeout=3.0,
            )
        except Exception:
            pass

    def _req(self, method: str, path: str, *, payload: dict | None = None,
             cookie: str | None = None, study_mode: str = "morning", timeout: float = 12.0) -> tuple[int, dict, object]:
        url = f"{self.base_url}{path}"
        headers = {
            "X-VAI-CSRF": "1",
            "X-VAI-Study": study_mode,
            "User-Agent": "VAI-Desktop/1.25",
        }
        data = None
        if payload is not None:
            data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            headers["Content-Type"] = "application/json; charset=utf-8"
        if cookie:
            headers["Cookie"] = f"vai_session={cookie}; vai_study_mode={study_mode}"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                return resp.status, (json.loads(raw) if raw else {}), resp.headers
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(raw) if raw else {}
            except Exception:
                parsed = {"error": raw[:200]}
            return exc.code, parsed, exc.headers

    def cloud_login_and_pull(self, services: ServiceContainer, username: str, password: str,
                             study_mode: str = "morning") -> tuple[str, Principal] | None:
        """Authenticate against cloud HTTPS API, cache user + scoped data locally.

        Returns ``(local_token, local_principal)`` on online success, ``None``
        when offline/unreachable, and raises ``AuthenticationError`` on explicit
        HTTP 401/403 rejection from the cloud server.
        """
        if not self.enabled:
            return None
        uname = str(username or "").strip().lower()
        if not uname or not password:
            raise AuthenticationError("Enter your username and password.")
        try:
            status, data, headers = self._req(
                "POST", "/api/auth/login",
                payload={"username": uname, "password": password, "study_mode": study_mode},
                study_mode=study_mode, timeout=8.0,
            )
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self._last_status = "offline"
            self._last_error = str(exc)[:180]
            return None

        if status in (401, 403):
            msg = str(data.get("error") or "اسم المستخدم أو كلمة المرور غير صحيحة.")
            raise AuthenticationError(msg)
        if status != 200 or not isinstance(data.get("user"), dict):
            # Temporary server error (5xx etc.): allow offline fallback if cached locally
            self._last_status = "offline"
            self._last_error = f"HTTP {status}"
            return None

        cookie = _extract_cookie(headers, "vai_session")
        user_info = dict(data["user"])
        if isinstance(data.get("college"), dict) and not isinstance(user_info.get("college"), dict):
            user_info["college"] = data["college"]

        # Cache account/role/college immediately (<10ms) for offline login & instant Live Cloud open!
        self._upsert_local_account_and_snapshot(services, uname, password, user_info, None)
        if cookie:
            with self._lock:
                self._sessions[study_mode] = (cookie, uname)
                self._last_pull_mono.pop(study_mode, None)
                self._last_offline_mono.pop(study_mode, None)
                self._offline_until.pop(study_mode, None)
                self._session_expired.pop(study_mode, None)
            self._save_sessions(services)
        self._bump_sync_rev()
        self._last_sync_at = datetime.now().replace(microsecond=0)
        self._last_status = "live"
        self._last_error = None
        # Warm the offline classroom SQLite snapshot asynchronously in the background
        if cookie:
            self.pull_pending_async(services, study_mode, min_interval=0.0)
        return services.auth.issue_token_login(uname, password, client="desktop")

    def _fallback_pull(self, cookie: str, study_mode: str, user_info: dict) -> dict | None:
        """Minimal pull using pre-existing endpoints if tenant-pull isn't deployed yet."""
        try:
            _, depts, _ = self._req("GET", "/api/departments", cookie=cookie, study_mode=study_mode)
            _, secs, _ = self._req("GET", "/api/sections", cookie=cookie, study_mode=study_mode)
            _, subjs, _ = self._req("GET", "/api/subjects", cookie=cookie, study_mode=study_mode)
            _, stus, _ = self._req("GET", "/api/students", cookie=cookie, study_mode=study_mode)
            return {
                "user": user_info,
                "departments": [{"name": d["name"], "code": d.get("code", "")} for d in (depts if isinstance(depts, list) else [])],
                "sections": [{"name": x["name"], "dept_name": x.get("department", ""), "stage": x.get("stage", ""), "subject_codes": []} for x in (secs if isinstance(secs, list) else [])],
                "subjects": [{"code": x["code"], "name": x["name"], "instructor_name": x.get("instructor_name", ""), "assigned_to_me": False} for x in (subjs if isinstance(subjs, list) else [])],
                "students": [{
                    "student_number": st["student_number"], "full_name": st["full_name"],
                    "dept_name": st.get("department"), "sec_name": st.get("section"),
                    "stage": st.get("stage", ""), "gender": st.get("gender", ""),
                    "phone": st.get("phone"), "email": st.get("email"),
                    "fingerprint_id": st.get("fingerprint_id"), "nfc_uid": st.get("nfc_uid"),
                    "face_descriptor": None, "status": st.get("status", StudentStatus.ACTIVE),
                } for st in (stus if isinstance(stus, list) else [])],
                "schedules": [], "lectures": [], "attendance": [],
            }
        except Exception:
            return None

    @staticmethod
    def _upsert_local_account_and_snapshot(
        services: ServiceContainer, username: str, password: str | None,
        user_info: dict, snapshot: dict | None,
    ) -> None:
        with services.db.session() as s:
            # 1. Ensure Role + exact Permission list
            role_name = str(user_info.get("role") or ADMIN_ROLE).strip() or ADMIN_ROLE
            role = s.scalar(select(Role).where(Role.name == role_name))
            perm_codes = [str(c) for c in (user_info.get("permissions") or [])]
            if role is None:
                role = Role(name=role_name, description="Synced from cloud", is_system=(role_name in (ADMIN_ROLE, "Student")))
                s.add(role)
                s.flush()
            if perm_codes:
                perm_rows = list(s.scalars(select(Permission).where(Permission.code.in_(perm_codes))))
                existing_codes = {pm.code for pm in role.permissions}
                for pm in perm_rows:
                    if pm.code not in existing_codes:
                        role.permissions.append(pm)

            # 2. Ensure Tenant College / University (preserve existing IDs & update in place on rename!)
            existing_user = s.scalar(select(User).where(User.username == username))
            col_id = None
            uni_id = None
            is_dev = bool(user_info.get("is_platform_developer")) or role_name in ("Platform Admin", "Developer")
            col_info = user_info.get("college") if isinstance(user_info.get("college"), dict) else None
            if not is_dev and col_info and col_info.get("name"):
                uni_name = str(col_info.get("university_name") or col_info["name"]).strip()
                uni = s.scalar(select(University).where(University.name == uni_name))
                if uni is None:
                    uni = University(name=uni_name, invite_code=f"SYNC-U-{security.new_session_token()[:8]}")
                    s.add(uni)
                    s.flush()
                col = None
                if existing_user is not None and existing_user.college_id is not None:
                    col = s.get(College, existing_user.college_id)
                if col is None:
                    col = s.scalar(select(College).where(College.name == col_info["name"], College.university_id == uni.id))
                if col is None:
                    col = College(
                        university_id=uni.id,
                        name=col_info["name"],
                        invite_code=f"SYNC-C-{security.new_session_token()[:8]}",
                        is_active=bool(col_info.get("is_active", True)),
                    )
                    s.add(col)
                    s.flush()
                else:
                    col.name = col_info["name"]
                    col.university_id = uni.id
                    col.is_active = bool(col_info.get("is_active", True))
                uni_id = uni.id
                col_id = col.id
            elif not is_dev and existing_user is not None and existing_user.college_id is not None:
                # Never wipe an existing local college association on transient pull failure
                col_id = existing_user.college_id
                uni_id = existing_user.university_id

            # 3. Upsert local User with hashed password for seamless offline login
            user = existing_user
            if user is None:
                if password is None:
                    return
                user = User(
                    name=str(user_info.get("name") or username)[:120],
                    username=username,
                    password_hash=security.hash_password(password),
                    role_id=role.id,
                    university_id=uni_id,
                    college_id=col_id,
                    is_active=True,
                )
                s.add(user)
                s.flush()
            else:
                user.name = str(user_info.get("name") or user.name)[:120]
                if password is not None:
                    user.password_hash = security.hash_password(password)
                user.role_id = role.id
                if is_dev:
                    user.university_id = None
                    user.college_id = None
                else:
                    if uni_id is not None:
                        user.university_id = uni_id
                    if col_id is not None:
                        user.college_id = col_id
                user.is_active = True
                user.failed_attempts = 0
                user.locked_until = None
                s.flush()

            # Persist JSON-encoded college-scoped settings so SettingsService & DashboardService
            # recognize the college name immediately and NEVER re-show "أكمل إعداد حساب كليتك"!
            if col_id is not None and col_info:
                def _upsert_json_setting(k: str, val: str) -> None:
                    enc = json.dumps(val, ensure_ascii=False)
                    row = s.get(Setting, k)
                    if row is None:
                        s.add(Setting(key=k, value=enc))
                    else:
                        row.value = enc
                if col_info.get("college_named", True) and col_info.get("name"):
                    _upsert_json_setting(f"col:{col_id}:college_name", str(col_info["name"]))
                if col_info.get("university_name"):
                    _upsert_json_setting(f"col:{col_id}:university_name", str(col_info["university_name"]))

            if not snapshot:
                return

            # 3b. Merge Colleges (for Platform Developer view)
            if is_dev:
                for c_item in snapshot.get("colleges") or []:
                    cname = str(c_item.get("name") or "").strip()
                    if not cname:
                        continue
                    uname = str(c_item.get("university_name") or cname).strip()
                    uni_o = s.scalar(select(University).where(University.name == uname))
                    if uni_o is None:
                        uni_o = University(name=uname, invite_code=f"SYNC-U-{security.new_session_token()[:8]}")
                        s.add(uni_o)
                        s.flush()
                    if s.scalar(select(College.id).where(College.name == cname, College.university_id == uni_o.id)) is None:
                        s.add(College(
                            university_id=uni_o.id,
                            name=cname,
                            invite_code=f"SYNC-C-{security.new_session_token()[:8]}",
                            is_active=bool(c_item.get("is_active", True)),
                        ))
                        s.flush()

            # 4. Merge Departments (STRICTLY scoped to caller's college_id so legacy NULL rows never collide!)
            dept_scope = (Department.college_id == col_id) if col_id is not None else Department.college_id.is_(None)
            dept_by_name = {d.name.lower(): d for d in s.scalars(select(Department).where(dept_scope))}
            for d in snapshot.get("departments") or []:
                dname = str(d.get("name") or "").strip()
                if not dname:
                    continue
                if dname.lower() not in dept_by_name:
                    obj = Department(name=dname, code=str(d.get("code") or "")[:16] or None, college_id=col_id)
                    s.add(obj)
                    s.flush()
                    dept_by_name[dname.lower()] = obj

            # 5. Merge Subjects (strictly scoped to caller's college_id)
            sub_scope = (Subject.college_id == col_id) if col_id is not None else Subject.college_id.is_(None)
            sub_by_code = {x.code.upper(): x for x in s.scalars(select(Subject).where(sub_scope))}
            for sub in snapshot.get("subjects") or []:
                code = str(sub.get("code") or "").strip().upper()
                if not code:
                    continue
                obj = sub_by_code.get(code)
                if obj is None:
                    obj = Subject(
                        code=code,
                        name=str(sub.get("name") or code)[:160],
                        instructor_name=str(sub.get("instructor_name") or "")[:120],
                        instructor_user_id=(user.id if sub.get("assigned_to_me") else None),
                        college_id=col_id,
                    )
                    s.add(obj)
                    s.flush()
                    sub_by_code[code] = obj
                elif sub.get("assigned_to_me") and obj.instructor_user_id != user.id:
                    obj.instructor_user_id = user.id

            # 6. Merge Sections + Subject links (strictly scoped to caller's college_id)
            sec_by_key = {
                (x.department.name.lower(), x.name.lower()): x
                for x in s.scalars(select(Section)).unique()
                if x.department is not None and x.department.college_id == col_id
            }
            for sc in snapshot.get("sections") or []:
                dname = str(sc.get("dept_name") or "").strip().lower()
                sname = str(sc.get("name") or "").strip()
                d_obj = dept_by_name.get(dname)
                if not d_obj or not sname:
                    continue
                key = (dname, sname.lower())
                obj = sec_by_key.get(key)
                if obj is None:
                    obj = Section(name=sname, department_id=d_obj.id, stage=str(sc.get("stage") or "")[:32])
                    s.add(obj)
                    s.flush()
                    sec_by_key[key] = obj
                elif not obj.stage and sc.get("stage"):
                    obj.stage = str(sc["stage"])[:32]
                ex_codes = {x.code.upper() for x in obj.subjects}
                for code in sc.get("subject_codes") or []:
                    so = sub_by_code.get(str(code).upper())
                    if so and so.code.upper() not in ex_codes:
                        obj.subjects.append(so)
                        ex_codes.add(so.code.upper())

            # 7. Merge Students (+ biometrics), honoring local dirty edits & tombstones
            dirty_set = _read_setting_set(s, DIRTY_STUDENTS_KEY)
            deleted_set = _read_setting_set(s, DELETED_STUDENTS_KEY)
            stu_by_num = {st.student_number.lower(): st for st in s.scalars(select(Student))}
            used_fps = {st.fingerprint_id for st in stu_by_num.values() if st.fingerprint_id}
            used_nfcs = {st.nfc_uid for st in stu_by_num.values() if st.nfc_uid}
            remote_students_list = snapshot.get("students") if isinstance(snapshot.get("students"), list) else None
            remote_stu_nums: set[str] = set()
            for st in (remote_students_list or []):
                snum = str(st.get("student_number") or "").strip()
                if not snum:
                    continue
                key = snum.lower()
                remote_stu_nums.add(key)
                if key in deleted_set:
                    # Deleted locally offline — wait for push_now() to delete it on Cloud!
                    continue
                d_obj = dept_by_name.get(str(st.get("dept_name") or "").lower())
                sec_obj = sec_by_key.get((str(st.get("dept_name") or "").lower(), str(st.get("sec_name") or "").lower()))
                if key not in stu_by_num:
                    fp = st.get("fingerprint_id") if (st.get("fingerprint_id") and st["fingerprint_id"] not in used_fps) else None
                    if fp:
                        used_fps.add(fp)
                    nfc = st.get("nfc_uid") if (st.get("nfc_uid") and st["nfc_uid"] not in used_nfcs) else None
                    if nfc:
                        used_nfcs.add(nfc)
                    obj = Student(
                        student_number=snum,
                        full_name=str(st.get("full_name") or snum)[:160],
                        department_id=d_obj.id if d_obj else None,
                        section_id=sec_obj.id if sec_obj else None,
                        stage=str(st.get("stage") or "")[:32],
                        gender=str(st.get("gender") or "")[:16],
                        phone=st.get("phone"),
                        email=st.get("email"),
                        fingerprint_id=fp,
                        nfc_uid=nfc,
                        face_descriptor=st.get("face_descriptor"),
                        qr_payload=(str(st["qr_payload"]).strip() if st.get("qr_payload") else None),
                        status=str(st.get("status") or StudentStatus.ACTIVE),
                    )
                    s.add(obj)
                    s.flush()
                    stu_by_num[key] = obj
                else:
                    ex = stu_by_num[key]
                    if st.get("qr_payload"):
                        ex.qr_payload = str(st["qr_payload"]).strip()
                    if key in dirty_set:
                        # Preserve pending local edits until push_now() succeeds
                        continue
                    if d_obj is not None:
                        ex.department_id = d_obj.id
                    if sec_obj is not None:
                        ex.section_id = sec_obj.id
                    if st.get("full_name"):
                        ex.full_name = str(st["full_name"])[:160]
                    if st.get("status") in StudentStatus.ALL:
                        ex.status = str(st["status"])
                    if st.get("phone"):
                        ex.phone = st["phone"]
                    if st.get("email"):
                        ex.email = st["email"]
                    if not ex.face_descriptor and st.get("face_descriptor"):
                        ex.face_descriptor = st["face_descriptor"]
                    if not ex.nfc_uid and st.get("nfc_uid") and st["nfc_uid"] not in used_nfcs:
                        ex.nfc_uid = st["nfc_uid"]
                        used_nfcs.add(st["nfc_uid"])
                    if not ex.stage and st.get("stage"):
                        ex.stage = str(st["stage"])[:32]
                    if not ex.gender and st.get("gender"):
                        ex.gender = str(st["gender"])[:16]

            # 7b. Prune local tenant students that were deleted on Cloud!
            if remote_students_list is not None:
                stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
                tenant_dept_ids = {d.id for d in dept_by_name.values()}
                tenant_sec_ids = {sc.id for sc in sec_by_key.values()}
                for key, ex in list(stu_by_num.items()):
                    if key in remote_stu_nums or key in dirty_set:
                        continue
                    in_tenant = (
                        is_dev
                        or col_id is None
                        or ex.department_id in tenant_dept_ids
                        or ex.section_id in tenant_sec_ids
                    )
                    if in_tenant:
                        _purge_student_and_data(s, ex, stu_role_id)
                        stu_by_num.pop(key, None)
                s.flush()

            # 8. Merge Lectures (strictly scoped to caller's college_id)
            lec_by_key = {
                (
                    l.subject.code.upper(),
                    l.section.department.name.lower(),
                    l.section.name.lower(),
                    l.date,
                    l.start_time,
                ): l
                for l in s.scalars(select(Lecture)).unique()
                if l.subject is not None and l.section is not None and l.section.department is not None and l.section.department.college_id == col_id
            }
            for l in snapshot.get("lectures") or []:
                code = str(l.get("subject_code") or "").upper()
                dname = str(l.get("dept_name") or "").lower()
                sname = str(l.get("sec_name") or "").lower()
                ldate = _parse_iso_date(l.get("date"))
                st_time = _parse_iso_time(l.get("start_time"))
                en_time = _parse_iso_time(l.get("end_time"))
                sub = sub_by_code.get(code)
                sec = sec_by_key.get((dname, sname))
                if not sub or not sec or not ldate or not st_time or not en_time or en_time <= st_time:
                    continue
                key = (code, dname, sname, ldate, st_time)
                obj = lec_by_key.get(key)
                if obj is None:
                    obj = Lecture(
                        subject_id=sub.id, section_id=sec.id,
                        instructor_name=str(l.get("instructor_name") or "")[:120],
                        instructor_user_id=sub.instructor_user_id,
                        date=ldate, start_time=st_time, end_time=en_time,
                        room=str(l.get("room") or "")[:48],
                        attendance_timing=str(l.get("attendance_timing") or "")[:16],
                        status=str(l.get("status") or LectureStatus.SCHEDULED),
                        opened_at=_parse_iso_dt(l.get("opened_at")),
                        closed_at=_parse_iso_dt(l.get("closed_at")),
                    )
                    s.add(obj)
                    s.flush()
                    lec_by_key[key] = obj
                elif _LEC_RANK.get(l.get("status", ""), 0) > _LEC_RANK.get(obj.status, 0):
                    obj.status = l["status"]
                    obj.opened_at = obj.opened_at or _parse_iso_dt(l.get("opened_at"))
                    obj.closed_at = obj.closed_at or _parse_iso_dt(l.get("closed_at"))

            # 9. Merge Attendance (update statuses + prune cloud-deleted records when not offline-dirty)
            off_dirty_row = s.get(Setting, OFFLINE_DIRTY_KEY)
            is_off_dirty = bool((off_dirty_row is not None and off_dirty_row.value == "true") or dirty_set or deleted_set)
            remote_att_list = snapshot.get("attendance") if isinstance(snapshot.get("attendance"), list) else None
            rel_lec_ids = [l.id for l in lec_by_key.values()]
            ex_att_map = (
                {
                    (r.student_id, r.lecture_id, r.date): r
                    for r in s.scalars(select(Attendance).where(Attendance.lecture_id.in_(rel_lec_ids)))
                }
                if rel_lec_ids else {}
            )
            remote_att_keys: set[tuple[int, int, dt_date]] = set()
            for r in (remote_att_list or []):
                st = stu_by_num.get(str(r.get("student_number") or "").lower())
                ldate = _parse_iso_date(r.get("lec_date"))
                st_time = _parse_iso_time(r.get("start_time"))
                adate = _parse_iso_date(r.get("date")) or ldate
                lec = lec_by_key.get((str(r.get("subject_code") or "").upper(), str(r.get("dept_name") or "").lower(), str(r.get("sec_name") or "").lower(), ldate, st_time))
                if not (st and lec and adate):
                    continue
                akey = (st.id, lec.id, adate)
                remote_att_keys.add(akey)
                new_status = str(r.get("status") or "present")
                new_method = str(r.get("method") or "manual")[:24]
                if akey not in ex_att_map:
                    att_obj = Attendance(
                        student_id=st.id, lecture_id=lec.id, date=adate,
                        recorded_at=_parse_iso_dt(r.get("recorded_at")) or datetime.now(),
                        status=new_status,
                        method=new_method,
                    )
                    s.add(att_obj)
                    ex_att_map[akey] = att_obj
                elif not is_off_dirty:
                    existing_a = ex_att_map[akey]
                    existing_a.status = new_status
                    existing_a.method = new_method
            if remote_att_list is not None and not is_off_dirty:
                synced_lec_ids = {l.id for l in lec_by_key.values()}
                for akey, existing_a in list(ex_att_map.items()):
                    if akey[1] in synced_lec_ids and akey not in remote_att_keys:
                        s.delete(existing_a)

            # 10. Merge Weekly Schedules
            for sc in snapshot.get("schedules") or []:
                d_obj = dept_by_name.get(str(sc.get("dept_name") or "").lower())
                if not d_obj:
                    continue
                if sc.get("sec_name"):
                    s_obj = sec_by_key.get((str(sc["dept_name"]).lower(), str(sc["sec_name"]).lower()))
                    if not s_obj:
                        continue
                    key = f"sched:d:{d_obj.id}:s:{s_obj.id}"
                else:
                    key = f"sched:d:{d_obj.id}:s:0"
                if s.get(Setting, key) is None:
                    s.add(Setting(key=key, value=str(sc.get("value") or "{}")))

        try:
            services.ctx.settings.invalidate()
        except Exception:
            pass
        try:
            services.auth.invalidate_cache()
        except Exception:
            pass

    def pull_pending_async(self, services: ServiceContainer, study_mode: str = "morning",
                           *, min_interval: float = 15.0) -> None:
        if not self.enabled or not self.has_session(study_mode, services):
            return
        with self._lock:
            last_pull = self._last_pull_mono.get(study_mode, 0.0)
            last_off = self._last_offline_mono.get(study_mode, 0.0)
        now_m = time.monotonic()
        if last_off and (now_m - last_off) < 25.0:
            return
        if last_pull and (now_m - last_pull) < min_interval:
            return
        if self._pull_lock.locked():
            return
        threading.Thread(
            target=self.pull_now,
            args=(services, study_mode),
            kwargs={"timeout": 8.0, "min_interval": min_interval},
            daemon=True,
            name="vai-cloud-pull",
        ).start()

    def pull_now(self, services: ServiceContainer, study_mode: str = "morning",
                 *, timeout: float = 8.0, min_interval: float = 0.0) -> dict:
        if not self.enabled:
            return {"online": False, "status": "disabled"}
        self._load_sessions(services)
        with self._lock:
            sess = self._sessions.get(study_mode)
            last_pull = self._last_pull_mono.get(study_mode, 0.0)
            last_off = self._last_offline_mono.get(study_mode, 0.0)
        if not sess:
            return {"online": False, "status": "no_cloud_session"}
        now_m = time.monotonic()
        if min_interval > 0:
            if last_off and (now_m - last_off) < 25.0:
                return {"online": False, "status": "offline_backoff"}
            if last_pull and (now_m - last_pull) < min_interval:
                return {"online": True, "status": "recent"}
        if not self._pull_lock.acquire(blocking=False):
            return {"online": True, "status": "busy"}
        cookie, uname = sess
        try:
            ps, pdata, _ = self._req("GET", "/api/sync/tenant-pull", cookie=cookie, study_mode=study_mode, timeout=timeout)
            if ps == 401:
                self.clear_session(study_mode, services)
                with self._lock:
                    self._session_expired[study_mode] = True
                self._last_status = "session_expired"
                self._last_error = "HTTP 401"
                return {"online": True, "status": "session_expired"}
            if ps == 200 and isinstance(pdata, dict) and "departments" in pdata:
                user_info = pdata.get("user") if isinstance(pdata.get("user"), dict) else {"username": uname}
                self._upsert_local_account_and_snapshot(services, uname, None, user_info, pdata)
                with self._lock:
                    self._last_pull_mono[study_mode] = time.monotonic()
                    self._last_offline_mono.pop(study_mode, None)
                    self._session_expired.pop(study_mode, None)
                self._bump_sync_rev()
                self._last_sync_at = datetime.now().replace(microsecond=0)
                self._last_status = "synced"
                self._last_error = None
                return {"online": True, "status": "synced", "students": len(pdata.get("students") or [])}
            self._last_status = "offline" if ps >= 500 or ps == 404 else "error"
            self._last_error = f"HTTP {ps}"
            return {"online": False, "status": self._last_status, "error": self._last_error}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            with self._lock:
                self._last_offline_mono[study_mode] = time.monotonic()
            self._last_status = "offline"
            self._last_error = str(exc)[:180]
            return {"online": False, "status": "offline", "error": self._last_error}
        finally:
            self._pull_lock.release()

    def push_settings_async(self, services: ServiceContainer, payload: dict, study_mode: str = "morning") -> None:
        if not self.enabled or not self.has_session(study_mode, services):
            return
        safe_keys = {k: v for k, v in payload.items() if k in ("college_name", "university_name")}
        if not safe_keys:
            return
        def _send() -> None:
            with self._lock:
                sess = self._sessions.get(study_mode)
            if not sess:
                return
            try:
                self._req("PUT", "/api/settings", payload=safe_keys, cookie=sess[0], study_mode=study_mode, timeout=10.0)
            except Exception:
                pass
        threading.Thread(target=_send, daemon=True, name="vai-cloud-settings").start()

    def push_now(self, services: ServiceContainer, study_mode: str = "morning",
                 *, timeout: float = 22.0, wait: bool = False) -> dict:
        if not self.enabled:
            return {"online": False, "status": "disabled"}
        self._load_sessions(services)
        with self._lock:
            sess = self._sessions.get(study_mode)
        if not sess:
            return {"online": False, "status": "no_cloud_session"}
        if wait:
            if not self._push_lock.acquire(timeout=timeout):
                return {"online": True, "status": "busy"}
        elif not self._push_lock.acquire(blocking=False):
            return {"online": True, "status": "busy"}
        cookie, uname = sess
        try:
            with services.db.session() as s:
                sess_user = s.scalar(select(User).where(func.lower(User.username) == uname.lower()))
                user_col_id = sess_user.college_id if sess_user is not None else None
                role_name = sess_user.role.name if (sess_user is not None and sess_user.role is not None) else ""
                is_dev = role_name in ("Platform Admin", "Developer")

                if user_col_id is not None:
                    dept_rows = list(s.scalars(select(Department).where(Department.college_id == user_col_id)))
                elif is_dev:
                    dept_rows = list(s.scalars(select(Department)))
                else:
                    dept_rows = []
                dept_ids = {d.id for d in dept_rows}
                departments = [{"name": d.name, "code": d.code} for d in dept_rows]

                if user_col_id is not None:
                    sec_rows = [x for x in s.scalars(select(Section)).unique() if x.department is not None and x.department_id in dept_ids]
                elif is_dev:
                    sec_rows = [x for x in s.scalars(select(Section)).unique() if x.department is not None]
                else:
                    sec_rows = []
                sec_ids = {x.id for x in sec_rows}
                sections = [{
                    "dept_name": x.department.name,
                    "name": x.name,
                    "stage": x.stage or "",
                } for x in sec_rows]

                if user_col_id is not None:
                    st_rows = [
                        st for st in s.scalars(select(Student)).unique()
                        if (st.department_id in dept_ids) or (st.section_id in sec_ids)
                    ]
                elif is_dev:
                    st_rows = list(s.scalars(select(Student)).unique())
                else:
                    st_rows = []
                st_ids = {st.id for st in st_rows}
                dirty_set = _read_setting_set(s, DIRTY_STUDENTS_KEY)
                deleted_set = _read_setting_set(s, DELETED_STUDENTS_KEY)
                pushed_dirty = [
                    st.student_number.strip().lower()
                    for st in st_rows
                    if (st.student_number.strip().lower() in dirty_set) or not (st.qr_payload or "").strip()
                ]
                pushed_deleted = sorted(deleted_set)
                # ONLY push dirty or never-yet-synced students so cloud-deleted students NEVER resurrect!
                students_out = [{
                    "student_number": st.student_number,
                    "full_name": st.full_name,
                    "dept_name": st.department.name if st.department else None,
                    "sec_name": st.section.name if st.section else None,
                    "stage": st.stage or "",
                    "gender": st.gender or "",
                    "phone": st.phone,
                    "email": st.email,
                    "fingerprint_id": st.fingerprint_id,
                    "nfc_uid": st.nfc_uid,
                    "face_descriptor": st.face_descriptor,
                    "status": st.status,
                } for st in st_rows if (st.student_number.strip().lower() in dirty_set) or not (st.qr_payload or "").strip()]

                if user_col_id is not None:
                    lec_rows = [
                        l for l in s.scalars(select(Lecture)).unique()
                        if l.subject is not None and l.section is not None and l.section_id in sec_ids
                    ]
                elif is_dev:
                    lec_rows = [l for l in s.scalars(select(Lecture)).unique() if l.subject is not None and l.section is not None]
                else:
                    lec_rows = []
                lec_ids = {l.id for l in lec_rows}
                lectures = [{
                    "subject_code": l.subject.code,
                    "dept_name": l.section.department.name if l.section and l.section.department else "",
                    "sec_name": l.section.name if l.section else "",
                    "instructor_name": l.instructor_name or "",
                    "date": _iso(l.date),
                    "start_time": _iso(l.start_time),
                    "end_time": _iso(l.end_time),
                    "room": l.room or "",
                    "attendance_timing": l.attendance_timing or "",
                    "status": l.status,
                    "opened_at": _iso(l.opened_at),
                    "closed_at": _iso(l.closed_at),
                } for l in lec_rows]

                att_rows = (
                    list(s.scalars(select(Attendance).where(Attendance.lecture_id.in_(lec_ids))).unique())
                    if lec_ids else []
                )
                attendance = [{
                    "student_number": r.student.student_number,
                    "subject_code": r.lecture.subject.code,
                    "dept_name": r.lecture.section.department.name if r.lecture.section and r.lecture.section.department else "",
                    "sec_name": r.lecture.section.name if r.lecture.section else "",
                    "lec_date": _iso(r.lecture.date),
                    "start_time": _iso(r.lecture.start_time),
                    "date": _iso(r.date),
                    "recorded_at": _iso(r.recorded_at),
                    "status": r.status,
                    "method": r.method,
                } for r in att_rows if r.student_id in st_ids and r.student.student_number.strip().lower() not in deleted_set]

                biometrics = [{
                    "student_number": st.student_number,
                    "face_descriptor": st.face_descriptor,
                    "nfc_uid": st.nfc_uid,
                } for st in st_rows if (st.face_descriptor or st.nfc_uid) and st.student_number.strip().lower() not in deleted_set]

            status, data, _ = self._req(
                "POST", "/api/sync/tenant-push",
                payload={
                    "departments": departments,
                    "sections": sections,
                    "students": students_out,
                    "deleted_student_numbers": pushed_deleted,
                    "lectures": lectures,
                    "attendance": attendance,
                    "biometrics": biometrics,
                },
                cookie=cookie, study_mode=study_mode, timeout=timeout,
            )
            if status == 401:
                self.clear_session(study_mode, services)
                with self._lock:
                    self._session_expired[study_mode] = True
                self._last_status = "session_expired"
                self._last_error = "HTTP 401"
                return {"online": True, "status": "session_expired"}
            if status == 200:
                qr_map = data.get("qr_payloads") if isinstance(data, dict) else None
                with services.db.session() as s:
                    if pushed_dirty:
                        cur_dirty = _read_setting_set(s, DIRTY_STUDENTS_KEY)
                        cur_dirty.difference_update(pushed_dirty)
                        _write_setting_set(s, DIRTY_STUDENTS_KEY, cur_dirty)
                    if pushed_deleted:
                        cur_del = _read_setting_set(s, DELETED_STUDENTS_KEY)
                        cur_del.difference_update(pushed_deleted)
                        _write_setting_set(s, DELETED_STUDENTS_KEY, cur_del)
                    off_row = s.get(Setting, OFFLINE_DIRTY_KEY)
                    if off_row is None:
                        s.add(Setting(key=OFFLINE_DIRTY_KEY, value="false"))
                    else:
                        off_row.value = "false"
                    changed_qr = False
                    if isinstance(qr_map, dict) and qr_map:
                        lower_map = {str(k).strip().lower(): str(v).strip() for k, v in qr_map.items() if k and v}
                        for st in s.scalars(select(Student)):
                            signed = lower_map.get(st.student_number.strip().lower())
                            if signed and st.qr_payload != signed:
                                st.qr_payload = signed
                                changed_qr = True
                if changed_qr:
                    self._bump_sync_rev()
                with self._lock:
                    self._session_expired.pop(study_mode, None)
                self._last_sync_at = datetime.now().replace(microsecond=0)
                self._last_status = "synced"
                self._last_error = None
                return {"online": True, "status": "synced", "synced_at": self._last_sync_at, "pushed": data.get("merged", {})}
            self._last_status = "offline" if status >= 500 or status == 404 else "error"
            self._last_error = f"HTTP {status}"
            return {"online": False, "status": self._last_status, "error": self._last_error}
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            self._last_status = "offline"
            self._last_error = str(exc)[:180]
            return {"online": False, "status": "offline", "error": self._last_error}
        finally:
            self._push_lock.release()

    def sync_bidirectional(self, services: ServiceContainer, study_mode: str = "morning") -> dict:
        push_res = self.push_now(services, study_mode, wait=True)
        pull_res = self.pull_now(services, study_mode, timeout=12.0, min_interval=0.0)
        return {
            "online": bool(push_res.get("online") or pull_res.get("online")),
            "status": pull_res.get("status") if pull_res.get("online") else push_res.get("status"),
            "synced_at": self._last_sync_at,
            "pushed": push_res.get("pushed", {}),
            "pulled": {"students": pull_res.get("students", 0)},
        }

    def sync_bidirectional_async(self, services: ServiceContainer, study_mode: str = "morning") -> None:
        if not self.enabled or not self.has_session(study_mode, services):
            return
        t = threading.Thread(target=self.sync_bidirectional, args=(services, study_mode), daemon=True, name="vai-cloud-bi")
        t.start()

    def push_pending_async(self, services: ServiceContainer, study_mode: str = "morning") -> None:
        if not self.enabled or not self.has_session(study_mode, services) or self._is_in_offline_cooldown(study_mode):
            return
        t = threading.Thread(target=self.push_now, args=(services, study_mode), daemon=True, name="vai-cloud-push")
        t.start()


_CLOUD_BRIDGE = CloudAppBridge()


def get_cloud_bridge() -> CloudAppBridge:
    return _CLOUD_BRIDGE
