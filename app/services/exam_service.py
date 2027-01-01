"""Exams scheduling, auto status lifecycle, exam types, captions, and optional file attachments."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from pathlib import Path

from sqlalchemy import and_, not_, or_, select

from app.core.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P, Principal
from app.models import Department, Exam, Role, Section, Subject, User, section_subjects
from app.services import scope
from app.services.base import BaseService, clean
from app.utils import validators as v
from app.utils.formatting import iraq_now

MAX_EXAM_FILE_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTS = {".pdf", ".pptx", ".ppt", ".docx", ".doc", ".zip"}

EXAM_TYPES = ("quiz", "midterm", "custom")
EXAM_TYPE_LABELS_AR = {"quiz": "كوز", "midterm": "مد"}
EXAM_TYPE_LABELS_EN = {"quiz": "Quiz", "midterm": "Midterm"}
EXAM_MANUAL_STATUSES = ("scheduled", "cancelled", "postponed")

DEFAULT_EXAM_DURATION = timedelta(hours=2)

_EXT_MIME = {
    ".pdf": "application/pdf",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".ppt": "application/vnd.ms-powerpoint",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".doc": "application/msword",
    ".zip": "application/zip",
}

_WEEKDAYS_AR = ("الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد")
_WEEKDAYS_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def _validate_attachment(filename: str, content_bytes: bytes) -> tuple[str, str, bytes]:
    raw_name = Path(clean(filename) or "exam_material.pdf").name[:255]
    ext = Path(raw_name).suffix.lower()
    if ext not in ALLOWED_EXTS:
        raise ValidationError(
            "يُسمح برفع ملفات PDF أو مستندات المادة فقط (.pdf, .pptx, .docx, .zip).",
            field="file",
        )
    if not content_bytes:
        raise ValidationError("الملف المرفوع فارغ.", field="file")
    if len(content_bytes) > MAX_EXAM_FILE_BYTES:
        raise ValidationError("حجم الملف يتجاوز الحد الأقصى المسموح (10 MB).", field="file")
    if ext == ".pdf" and not content_bytes.lstrip()[:5].startswith(b"%PDF-"):
        raise ValidationError("الملف المرفوع ليس ملف PDF صالحاً.", field="file")
    return raw_name, _EXT_MIME.get(ext, "application/octet-stream"), content_bytes


def _resolve_exam_type(raw_type: str | None, raw_custom: str | None) -> tuple[str, str]:
    etype = clean(raw_type).lower() or "quiz"
    if etype not in EXAM_TYPES:
        raise ValidationError("نوع الامتحان غير صالح.", field="exam_type")
    ecustom = clean(raw_custom)[:80]
    if etype == "custom" and not ecustom:
        raise ValidationError("يرجى كتابة اسم نوع الامتحان المخصص.", field="exam_type_custom")
    if etype != "custom":
        ecustom = ""
    return etype, ecustom


def _compute_exam_lifecycle(e: Exam, now_dt: datetime) -> tuple[str, datetime, datetime, int]:
    """Return (effective_status, start_dt, end_dt, days_until) using Iraq local time."""
    start_dt = datetime.combine(e.exam_date, e.start_time or time(0, 0))
    if e.end_time is not None:
        end_dt = datetime.combine(e.exam_date, e.end_time)
    else:
        end_dt = start_dt + DEFAULT_EXAM_DURATION
    days_until = (e.exam_date - now_dt.date()).days
    raw_status = (e.status or "scheduled").strip().lower()
    if raw_status == "cancelled":
        return "cancelled", start_dt, end_dt, days_until
    if raw_status == "postponed":
        return "postponed", start_dt, end_dt, days_until
    if now_dt < start_dt:
        return "scheduled", start_dt, end_dt, days_until
    if start_dt <= now_dt < end_dt:
        return "in_progress", start_dt, end_dt, days_until
    return "ended", start_dt, end_dt, days_until


def _exam_tenant_filter(p: Principal):
    if p.college_id is not None:
        return Exam.college_id == p.college_id
    return Exam.college_id.is_(None)


def _is_student(p: Principal) -> bool:
    return p.role == "Student" or p.is_student_scoped


def _is_college_exam_admin(s, p: Principal) -> bool:
    if _is_student(p):
        return False
    if scope.is_subject_locked_instructor(s, p):
        return False
    return p.has_any(P.MANAGE_LECTURES, P.MANAGE_USERS, P.MANAGE_SUBJECTS)


def _student_exam_filter(s, p: Principal):
    st = scope.own_student(s, p)
    if st is None:
        return Exam.id == -1
    stu_dept_id = st.department_id or (st.section.department_id if st.section else None)
    sec_linked_subjs = select(section_subjects.c.subject_id).distinct()
    conds = []
    if st.section_id is not None:
        stu_subjs = select(section_subjects.c.subject_id).where(section_subjects.c.section_id == st.section_id)
        conds.append(Exam.section_id == st.section_id)
        conds.append(and_(Exam.section_id.is_(None), Exam.subject_id.in_(stu_subjs)))
    if stu_dept_id is not None:
        conds.append(and_(
            Exam.section_id.is_(None),
            Exam.department_id == stu_dept_id,
            not_(Exam.subject_id.in_(sec_linked_subjs)),
        ))
    if not conds:
        return Exam.id == -1
    return and_(_exam_tenant_filter(p), or_(*conds))


def _visible_exam_filter(s, p: Principal):
    if _is_student(p):
        return _student_exam_filter(s, p)
    if scope.is_subject_locked_instructor(s, p):
        subs = scope.subject_ids(s, p) or set()
        conds = [Exam.instructor_user_id == p.user_id, Exam.created_by == p.user_id]
        if subs:
            conds.append(Exam.subject_id.in_(subs))
        return and_(_exam_tenant_filter(p), or_(*conds))
    return _exam_tenant_filter(p)


def _can_manage_exam(s, p: Principal, exam: Exam, *, is_admin: bool | None = None) -> bool:
    if _is_student(p):
        return False
    if p.college_id != exam.college_id:
        return False
    if is_admin is None:
        is_admin = _is_college_exam_admin(s, p)
    if is_admin:
        return True
    if not p.has_any(P.MANAGE_ASSIGNED_LECTURES, P.MANAGE_LECTURES, P.MANAGE_SUBJECTS, P.RECORD_ATTENDANCE):
        return False
    subj_owner = exam.subject.instructor_user_id if exam.subject else None
    return (
        exam.instructor_user_id == p.user_id
        or subj_owner == p.user_id
        or exam.created_by == p.user_id
    )


def _exam_dict(e: Exam, *, now_dt: datetime, can_edit: bool, can_manage_file: bool) -> dict:
    wd = e.exam_date.weekday()
    eff_status, start_dt, end_dt, days_until = _compute_exam_lifecycle(e, now_dt)
    etype = (e.exam_type or "quiz").strip().lower()
    ecustom = (e.exam_type_custom or "").strip()
    type_label_ar = ecustom if (etype == "custom" and ecustom) else EXAM_TYPE_LABELS_AR.get(etype, ecustom or "كوز")
    type_label_en = ecustom if (etype == "custom" and ecustom) else EXAM_TYPE_LABELS_EN.get(etype, ecustom or "Quiz")
    return {
        "id": e.id,
        "college_id": e.college_id,
        "department_id": e.department_id,
        "department": e.department.name if e.department else "",
        "section_id": e.section_id,
        "section": e.section.name if e.section else "",
        "subject_id": e.subject_id,
        "subject": e.subject.name if e.subject else "",
        "subject_code": e.subject.code if e.subject else "",
        "instructor_user_id": e.instructor_user_id,
        "instructor_name": e.instructor_name or (e.subject.instructor_name if e.subject else "") or "—",
        "title": e.title,
        "exam_type": etype,
        "exam_type_custom": ecustom,
        "exam_type_label_ar": type_label_ar,
        "exam_type_label_en": type_label_en,
        "status": e.status or "scheduled",
        "effective_status": eff_status,
        "status_note": e.status_note or "",
        "exam_date": e.exam_date.isoformat(),
        "day_name_ar": _WEEKDAYS_AR[wd],
        "day_name_en": _WEEKDAYS_EN[wd],
        "start_time": e.start_time.strftime("%H:%M") if e.start_time else "",
        "end_time": e.end_time.strftime("%H:%M") if e.end_time else "",
        "effective_end_time": end_dt.strftime("%H:%M"),
        "room": e.room or "",
        "scope_from": e.scope_from or "",
        "scope_to": e.scope_to or "",
        "caption": e.caption or "",
        "has_attachment": bool(e.attachment_filename),
        "attachment_filename": e.attachment_filename or "",
        "attachment_mime": e.attachment_mime or "",
        "attachment_size": e.attachment_size or 0,
        "downloads_count": e.downloads_count or 0,
        "created_by": e.created_by,
        "created_by_name": e.created_by_name or "",
        "created_at": e.created_at,
        "days_until": days_until,
        "is_today": days_until == 0,
        "is_in_progress": eff_status == "in_progress",
        "is_past": eff_status == "ended",
        "is_cancelled": eff_status == "cancelled",
        "is_postponed": eff_status == "postponed",
        "auto_end_iso": end_dt.isoformat(),
        "auto_start_iso": start_dt.isoformat(),
        "can_edit": can_edit,
        "can_delete": can_edit,
        "can_manage_file": can_manage_file,
    }


class ExamService(BaseService):
    CREATE_PERMS = (
        P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES, P.MANAGE_SUBJECTS,
        P.MANAGE_USERS, P.RECORD_ATTENDANCE,
    )

    def form_options(self) -> dict:
        p = self.principal()
        if _is_student(p):
            return {
                "can_create": False,
                "can_manage_all": False,
                "is_instructor_locked": False,
                "subjects": [],
                "departments": [],
                "sections": [],
                "instructors": [],
            }
        with self.db.session() as s:
            is_admin = _is_college_exam_admin(s, p)
            locked = scope.is_subject_locked_instructor(s, p) or not is_admin
            can_create = p.has_any(*self.CREATE_PERMS)

            subj_q = select(Subject).where(scope.subject_tenant_filter(s, p)).order_by(Subject.code, Subject.name)
            if locked:
                subj_q = subj_q.where(Subject.instructor_user_id == p.user_id)
            subjects = [
                {
                    "id": x.id,
                    "code": x.code,
                    "name": x.name,
                    "instructor_user_id": x.instructor_user_id,
                    "instructor_name": x.instructor_name or "",
                    "section_ids": [sec.id for sec in x.sections],
                    "department_ids": sorted({sec.department_id for sec in x.sections if sec.department_id}),
                }
                for x in s.scalars(subj_q).unique()
            ]
            departments = [
                {"id": d.id, "name": d.name}
                for d in s.scalars(select(Department).where(scope.department_filter(s, p)).order_by(Department.name))
            ]
            sections = [
                {
                    "id": sec.id,
                    "name": sec.name,
                    "stage": sec.stage or "",
                    "department_id": sec.department_id,
                    "department": sec.department.name if sec.department else "",
                }
                for sec in s.scalars(
                    select(Section).join(Department).where(scope.department_filter(s, p))
                    .order_by(Department.name, Section.name)
                ).unique()
            ]
            if is_admin:
                inst_q = (
                    select(User).join(Role)
                    .where(
                        User.is_active.is_(True),
                        Role.name != "Student",
                        scope.user_tenant_filter(s, p),
                    )
                    .order_by(User.name)
                )
                instructors = [
                    {"id": u.id, "name": u.name, "username": u.username, "role": u.role.name}
                    for u in s.scalars(inst_q).unique()
                ]
            else:
                instructors = [{"id": p.user_id, "name": p.name, "username": p.username, "role": p.role}]

            return {
                "can_create": can_create,
                "can_manage_all": is_admin,
                "is_instructor_locked": locked,
                "subjects": subjects,
                "departments": departments,
                "sections": sections,
                "instructors": instructors,
            }

    def list_exams(
        self,
        *,
        search: str = "",
        subject_id: int | None = None,
        section_id: int | None = None,
        instructor_user_id: int | None = None,
        exam_type: str = "",
        time_scope: str = "all",
    ) -> list[dict]:
        p = self.principal()
        now_dt = iraq_now()
        scope_val = clean(time_scope).lower() or "all"
        etype_filter = clean(exam_type).lower()
        with self.db.session() as s:
            q = (
                select(Exam)
                .join(Subject, Exam.subject_id == Subject.id)
                .where(_visible_exam_filter(s, p))
            )
            if subject_id:
                q = q.where(Exam.subject_id == subject_id)
            if section_id:
                q = q.where(or_(Exam.section_id == section_id, Exam.section_id.is_(None)))
            if instructor_user_id and not _is_student(p):
                q = q.where(Exam.instructor_user_id == instructor_user_id)
            if etype_filter in EXAM_TYPES:
                q = q.where(Exam.exam_type == etype_filter)
            if txt := clean(search):
                like = f"%{txt}%"
                q = q.where(or_(
                    Exam.title.ilike(like),
                    Exam.exam_type_custom.ilike(like),
                    Subject.name.ilike(like),
                    Subject.code.ilike(like),
                    Exam.instructor_name.ilike(like),
                    Exam.room.ilike(like),
                    Exam.scope_from.ilike(like),
                    Exam.scope_to.ilike(like),
                    Exam.caption.ilike(like),
                    Exam.status_note.ilike(like),
                ))
            is_admin = _is_college_exam_admin(s, p)
            rows = list(s.scalars(q.order_by(Exam.exam_date.asc(), Exam.start_time.asc(), Exam.id.desc()).limit(500)).unique())
            out = []
            for e in rows:
                can_edit = _can_manage_exam(s, p, e, is_admin=is_admin)
                d = _exam_dict(e, now_dt=now_dt, can_edit=can_edit, can_manage_file=can_edit)
                eff = d["effective_status"]
                if scope_val == "upcoming" and eff not in ("in_progress", "scheduled", "postponed"):
                    continue
                if scope_val == "active" and eff != "in_progress":
                    continue
                if scope_val == "past" and eff not in ("ended", "cancelled"):
                    continue
                out.append(d)

            if scope_val == "upcoming":
                rank = {"in_progress": 0, "scheduled": 1, "postponed": 2}
                out.sort(key=lambda x: (rank.get(x["effective_status"], 9), x["exam_date"], x["start_time"]))
            elif scope_val == "past":
                out.sort(key=lambda x: (x["exam_date"], x["start_time"]), reverse=True)
            else:
                rank = {"in_progress": 0, "scheduled": 1, "postponed": 2, "ended": 3, "cancelled": 4}
                out.sort(key=lambda x: (rank.get(x["effective_status"], 9), x["exam_date"], x["start_time"]))

        # Lazily check 24h / started reminders in background without failing the read path.
        nt = getattr(self.ctx, "notifications", None)
        if nt is not None and hasattr(nt, "process_exam_reminders_throttled"):
            try:
                nt.process_exam_reminders_throttled(college_id=p.college_id)
            except Exception:
                pass
        return out

    @staticmethod
    def _find_conflicts(
        s,
        *,
        college_id: int | None,
        subject: Subject,
        section: Section | None,
        department_id: int | None,
        exam_date: date,
        start_time: time,
        end_time: time | None,
        exclude_exam_id: int | None = None,
    ) -> list[dict]:
        """Find non-cancelled, non-postponed exams conflicting with the target date/time/section."""
        cand_start = datetime.combine(exam_date, start_time)
        cand_end = datetime.combine(exam_date, end_time) if end_time else (cand_start + DEFAULT_EXAM_DURATION)
        cand_secs = {section.id} if section is not None else {sec.id for sec in subject.sections}
        cand_dept_id = section.department_id if section is not None else department_id

        col_pred = (Exam.college_id == college_id) if college_id is not None else Exam.college_id.is_(None)
        q = select(Exam).where(
            col_pred,
            Exam.exam_date == exam_date,
            Exam.status.notin_(("cancelled", "postponed")),
        )
        if exclude_exam_id:
            q = q.where(Exam.id != exclude_exam_id)

        conflicts: list[dict] = []
        for other in s.scalars(q).unique():
            other_subj = other.subject
            other_secs = {other.section_id} if other.section_id else (
                {sec.id for sec in other_subj.sections} if other_subj else set()
            )
            shared_secs: set[int] = set()
            if cand_secs and other_secs:
                shared_secs = cand_secs & other_secs
                if not shared_secs:
                    continue
            elif cand_dept_id is not None and other.department_id is not None and other.department_id == cand_dept_id:
                pass
            elif other.subject_id == subject.id:
                pass
            else:
                continue

            other_start = datetime.combine(other.exam_date, other.start_time or time(0, 0))
            other_end = datetime.combine(other.exam_date, other.end_time) if other.end_time else (other_start + DEFAULT_EXAM_DURATION)
            overlap = cand_start < other_end and other_start < cand_end
            etype = (other.exam_type or "quiz").strip().lower()
            ecustom = (other.exam_type_custom or "").strip()
            sec_names = []
            if shared_secs:
                if other.section is not None and other.section.id in shared_secs:
                    sec_names = [other.section.name]
                elif other_subj:
                    sec_names = sorted(sec.name for sec in other_subj.sections if sec.id in shared_secs)
            elif other.section is not None:
                sec_names = [other.section.name]

            conflicts.append({
                "id": other.id,
                "title": other.title,
                "subject": other_subj.name if other_subj else "",
                "subject_code": other_subj.code if other_subj else "",
                "exam_type": etype,
                "exam_type_label_ar": ecustom if (etype == "custom" and ecustom) else EXAM_TYPE_LABELS_AR.get(etype, ecustom or "كوز"),
                "exam_type_label_en": ecustom if (etype == "custom" and ecustom) else EXAM_TYPE_LABELS_EN.get(etype, ecustom or "Quiz"),
                "section": ", ".join(sec_names) if sec_names else (other.department.name if other.department else ""),
                "exam_date": other.exam_date.isoformat(),
                "start_time": other.start_time.strftime("%H:%M") if other.start_time else "",
                "end_time": other.end_time.strftime("%H:%M") if other.end_time else "",
                "effective_end_time": other_end.strftime("%H:%M"),
                "room": other.room or "",
                "instructor_name": other.instructor_name or (other_subj.instructor_name if other_subj else "") or "—",
                "severity": "time_overlap" if overlap else "same_day",
            })

        conflicts.sort(key=lambda c: (0 if c["severity"] == "time_overlap" else 1, c["start_time"], c["id"]))
        return conflicts

    def check_conflicts(self, data: dict) -> dict:
        """Check whether a proposed exam date/time/section conflicts with existing exams."""
        p = self.authorize_any(*self.CREATE_PERMS)
        raw_sid = data.get("subject_id")
        raw_date = clean(data.get("exam_date"))
        raw_start = clean(data.get("start_time"))
        if not raw_sid or not raw_date or not raw_start:
            return {"conflicts": [], "has_overlap": False, "has_same_day": False}
        subject_id = v.to_int(raw_sid, "المادة الدراسية", "subject_id")
        section_id = v.to_int(data.get("section_id"), "الشعبة", "section_id", optional=True)
        department_id = v.to_int(data.get("department_id"), "القسم", "department_id", optional=True)
        exclude_id = v.to_int(data.get("exclude_exam_id"), "exam_id", "exclude_exam_id", optional=True)
        exam_date = v.to_date(raw_date, "exam_date")
        start_time = v.to_time(raw_start, "start_time")
        raw_end = clean(data.get("end_time"))
        end_time: time | None = v.to_time(raw_end, "end_time") if raw_end else None
        if end_time is not None and end_time <= start_time:
            return {"conflicts": [], "has_overlap": False, "has_same_day": False}

        with self.db.session() as s:
            subject = s.get(Subject, subject_id)
            if subject is None or subject.college_id != p.college_id:
                return {"conflicts": [], "has_overlap": False, "has_same_day": False}
            section = s.get(Section, section_id) if section_id else None
            if section is not None and section.department and section.department.college_id != p.college_id:
                section = None
            if section is not None:
                department_id = section.department_id
            elif department_id is None and subject.sections:
                dept_ids = {sec.department_id for sec in subject.sections if sec.department_id}
                if len(dept_ids) == 1:
                    department_id = next(iter(dept_ids))
            conflicts = self._find_conflicts(
                s,
                college_id=p.college_id,
                subject=subject,
                section=section,
                department_id=department_id,
                exam_date=exam_date,
                start_time=start_time,
                end_time=end_time,
                exclude_exam_id=exclude_id,
            )
            return {
                "conflicts": conflicts,
                "has_overlap": any(c["severity"] == "time_overlap" for c in conflicts),
                "has_same_day": any(c["severity"] == "same_day" for c in conflicts),
            }

    def save_exam(
        self,
        exam_id: int | None,
        data: dict,
        *,
        attachment: tuple[str, bytes] | None = None,
        remove_attachment: bool = False,
        notify: bool | None = None,
    ) -> dict:
        p = self.authorize_any(*self.CREATE_PERMS)
        title = v.required(data.get("title"), "عنوان الامتحان", "title", 200)
        subject_id = v.to_int(data.get("subject_id"), "المادة الدراسية", "subject_id")
        section_id = v.to_int(data.get("section_id"), "الشعبة", "section_id", optional=True)
        department_id = v.to_int(data.get("department_id"), "القسم", "department_id", optional=True)
        instructor_user_id = v.to_int(data.get("instructor_user_id"), "التدريسي", "instructor_user_id", optional=True)
        exam_type, exam_type_custom = _resolve_exam_type(data.get("exam_type"), data.get("exam_type_custom"))
        exam_date = v.to_date(data.get("exam_date"), "exam_date")
        start_time = v.to_time(data.get("start_time"), "start_time")
        raw_end = clean(data.get("end_time"))
        end_time: time | None = v.to_time(raw_end, "end_time") if raw_end else None
        if end_time is not None and end_time <= start_time:
            raise ValidationError("وقت انتهاء الامتحان يجب أن يكون بعد وقت البدء.", field="end_time")

        raw_status = clean(data.get("status")).lower()
        status_note = clean(data.get("status_note"))[:300]
        if raw_status and raw_status not in EXAM_MANUAL_STATUSES:
            raise ValidationError("حالة الامتحان غير صالحة.", field="status")

        should_notify = bool(data.get("notify", True)) if notify is None else bool(notify)
        room = clean(data.get("room"))[:64]
        scope_from = clean(data.get("scope_from"))[:200]
        scope_to = clean(data.get("scope_to"))[:200]
        caption = clean(data.get("caption"))[:2000]

        safe_att: tuple[str, str, bytes] | None = None
        if attachment is not None:
            safe_att = _validate_attachment(attachment[0], attachment[1])

        prev_status: str | None = None
        with self.db.session() as s:
            is_admin = _is_college_exam_admin(s, p)
            subject = s.get(Subject, subject_id)
            if subject is None or subject.college_id != p.college_id:
                raise ValidationError("يرجى اختيار مادة دراسية صالحة.", field="subject_id")

            if not is_admin:
                if subject.instructor_user_id != p.user_id:
                    raise PermissionDeniedError("لا يمكنك إضافة أو تعديل امتحان إلا للمواد المرتبطة بحسابك فقط.")
                instructor = s.get(User, p.user_id)
            else:
                if instructor_user_id:
                    instructor = s.scalar(
                        select(User).join(Role).where(
                            User.id == instructor_user_id,
                            Role.name != "Student",
                            User.is_active.is_(True),
                            scope.user_tenant_filter(s, p),
                        )
                    )
                    if instructor is None:
                        raise ValidationError("حساب التدريسي المختار غير موجود أو غير نشط.", field="instructor_user_id")
                elif subject.instructor_user_id:
                    instructor = s.get(User, subject.instructor_user_id)
                else:
                    instructor = None

            section = None
            if section_id:
                section = s.get(Section, section_id)
                if section is None or (section.department and section.department.college_id != p.college_id):
                    raise ValidationError("يرجى اختيار شعبة صالحة.", field="section_id")
                department_id = section.department_id
            elif department_id:
                dept = s.scalar(select(Department).where(Department.id == department_id, scope.department_filter(s, p)))
                if dept is None:
                    raise ValidationError("يرجى اختيار قسم صالح.", field="department_id")
            elif subject.sections:
                dept_ids = {sec.department_id for sec in subject.sections if sec.department_id}
                if len(dept_ids) == 1:
                    department_id = next(iter(dept_ids))

            if exam_id:
                exam = s.get(Exam, exam_id)
                if exam is None or exam.college_id != p.college_id:
                    raise NotFoundError("الامتحان غير موجود.")
                if not _can_manage_exam(s, p, exam, is_admin=is_admin):
                    raise PermissionDeniedError("ليس لديك صلاحية تعديل هذا الامتحان.")
                prev_status = exam.status
            else:
                exam = Exam(
                    college_id=p.college_id,
                    created_by=p.user_id,
                    created_by_name=p.name,
                    status="scheduled",
                )
                s.add(exam)

            exam.subject_id = subject.id
            exam.section_id = section.id if section else None
            exam.department_id = department_id
            exam.instructor_user_id = instructor.id if instructor else None
            exam.instructor_name = (
                (instructor.name if instructor else "")
                or clean(data.get("instructor_name"))[:120]
                or subject.instructor_name
                or ""
            )
            exam.title = title
            exam.exam_type = exam_type
            exam.exam_type_custom = exam_type_custom
            if raw_status:
                exam.status = raw_status
                exam.status_note = status_note if raw_status in ("cancelled", "postponed") else ""
            elif "status_note" in data and exam.status in ("cancelled", "postponed"):
                exam.status_note = status_note
            exam.exam_date = exam_date
            exam.start_time = start_time
            exam.end_time = end_time
            exam.room = room
            exam.scope_from = scope_from
            exam.scope_to = scope_to
            exam.caption = caption

            if remove_attachment and safe_att is None:
                exam.attachment_filename = None
                exam.attachment_mime = None
                exam.attachment_size = 0
                exam.attachment_content = None
            if safe_att is not None:
                exam.attachment_filename, exam.attachment_mime, exam.attachment_content = safe_att
                exam.attachment_size = len(safe_att[2])
                exam.downloads_count = 0

            s.flush()
            conflicts = []
            if exam.status not in ("cancelled", "postponed"):
                conflicts = self._find_conflicts(
                    s,
                    college_id=p.college_id,
                    subject=subject,
                    section=section,
                    department_id=department_id,
                    exam_date=exam_date,
                    start_time=start_time,
                    end_time=end_time,
                    exclude_exam_id=exam.id,
                )
            self.audit(
                s,
                "exam.edited" if exam_id else "exam.created",
                principal=p,
                entity_type="exam",
                entity_id=exam.id,
                details={
                    "title": title,
                    "type": exam_type_custom or exam_type,
                    "subject": subject.code,
                    "date": exam_date.isoformat(),
                    "status": exam.status,
                    "instructor": exam.instructor_name,
                    "has_file": bool(exam.attachment_filename),
                    "conflicts": len(conflicts),
                },
            )
            s.refresh(exam)
            result = _exam_dict(exam, now_dt=iraq_now(), can_edit=True, can_manage_file=True)
            result["conflicts"] = conflicts
            saved_id = exam.id
            saved_status = exam.status

        if should_notify:
            if not exam_id:
                evt = "created"
            elif raw_status and raw_status != prev_status and saved_status in ("cancelled", "postponed"):
                evt = saved_status
            elif safe_att is not None:
                evt = "updated_with_file"
            else:
                evt = "updated"
            result["notification"] = self._fire_exam_notification(saved_id, evt, actor_principal=p)
        return result

    def set_exam_status(self, exam_id: int, status: str, note: str = "", *, notify: bool = True) -> dict:
        """Manually cancel, postpone, or restore automatic scheduling for an exam."""
        p = self.authorize_any(*self.CREATE_PERMS)
        new_status = clean(status).lower()
        if new_status not in EXAM_MANUAL_STATUSES:
            raise ValidationError("الحالة يجب أن تكون: مجدول (تلقائي) أو ملغي أو مؤجل.", field="status")
        clean_note = clean(note)[:300] if new_status in ("cancelled", "postponed") else ""
        with self.db.session() as s:
            exam = s.get(Exam, exam_id)
            if exam is None or exam.college_id != p.college_id:
                raise NotFoundError("الامتحان غير موجود.")
            if not _can_manage_exam(s, p, exam):
                raise PermissionDeniedError("ليس لديك صلاحية تغيير حالة هذا الامتحان.")
            exam.status = new_status
            exam.status_note = clean_note
            s.flush()
            self.audit(
                s, "exam.status_changed", principal=p, entity_type="exam", entity_id=exam.id,
                details={"title": exam.title, "status": new_status, "note": clean_note},
            )
            s.refresh(exam)
            result = _exam_dict(exam, now_dt=iraq_now(), can_edit=True, can_manage_file=True)

        if notify:
            evt = new_status if new_status in ("cancelled", "postponed") else "restored"
            result["notification"] = self._fire_exam_notification(exam_id, evt, actor_principal=p)
        return result

    def upload_attachment(self, exam_id: int, filename: str, content_bytes: bytes, *, notify: bool = True) -> dict:
        p = self.authorize_any(*self.CREATE_PERMS)
        raw_name, safe_mime, raw_bytes = _validate_attachment(filename, content_bytes)
        with self.db.session() as s:
            exam = s.get(Exam, exam_id)
            if exam is None or exam.college_id != p.college_id:
                raise NotFoundError("الامتحان غير موجود.")
            if not _can_manage_exam(s, p, exam):
                raise PermissionDeniedError("ليس لديك صلاحية رفع ملف لهذا الامتحان.")
            exam.attachment_filename = raw_name
            exam.attachment_mime = safe_mime
            exam.attachment_size = len(raw_bytes)
            exam.attachment_content = raw_bytes
            exam.downloads_count = 0
            s.flush()
            self.audit(
                s, "exam.attachment_uploaded", principal=p, entity_type="exam", entity_id=exam.id,
                details={"filename": raw_name, "size": len(raw_bytes)},
            )
            s.refresh(exam)
            result = _exam_dict(exam, now_dt=iraq_now(), can_edit=True, can_manage_file=True)

        if notify:
            result["notification"] = self._fire_exam_notification(exam_id, "file_uploaded", actor_principal=p)
        return result

    def _fire_exam_notification(self, exam_id: int, event_type: str, *, actor_principal: Principal | None = None) -> dict:
        nt = getattr(self.ctx, "notifications", None)
        if nt is None or not hasattr(nt, "notify_exam_event"):
            return {"sent": False, "push_sent": 0, "telegram_sent": 0, "in_app": 0}
        try:
            return nt.notify_exam_event(exam_id, event_type, actor_principal=actor_principal)
        except Exception:
            return {"sent": False, "push_sent": 0, "telegram_sent": 0, "in_app": 0}

    def delete_attachment(self, exam_id: int) -> dict:
        p = self.authorize_any(*self.CREATE_PERMS)
        with self.db.session() as s:
            exam = s.get(Exam, exam_id)
            if exam is None or exam.college_id != p.college_id:
                raise NotFoundError("الامتحان غير موجود.")
            if not _can_manage_exam(s, p, exam):
                raise PermissionDeniedError("ليس لديك صلاحية حذف ملف هذا الامتحان.")
            old_name = exam.attachment_filename or ""
            exam.attachment_filename = None
            exam.attachment_mime = None
            exam.attachment_size = 0
            exam.attachment_content = None
            s.flush()
            self.audit(
                s, "exam.attachment_deleted", principal=p, entity_type="exam", entity_id=exam.id,
                details={"filename": old_name},
            )
            s.refresh(exam)
            return _exam_dict(exam, now_dt=iraq_now(), can_edit=True, can_manage_file=True)

    def download_attachment(self, exam_id: int) -> tuple[str, str, bytes]:
        p = self.principal()
        with self.db.session() as s:
            exam = s.scalar(select(Exam).where(Exam.id == exam_id, _visible_exam_filter(s, p)))
            if exam is None:
                raise NotFoundError("الملف غير موجود أو ليس لديك صلاحية الوصول إليه.")
            if not exam.attachment_filename or exam.attachment_content is None:
                raise NotFoundError("لا يوجد ملف مرفق بهذا الامتحان.")
            exam.downloads_count = (exam.downloads_count or 0) + 1
            return (
                exam.attachment_filename,
                exam.attachment_mime or "application/octet-stream",
                bytes(exam.attachment_content),
            )

    def delete_exam(self, exam_id: int) -> None:
        p = self.authorize_any(*self.CREATE_PERMS)
        with self.db.session() as s:
            exam = s.get(Exam, exam_id)
            if exam is None or exam.college_id != p.college_id:
                raise NotFoundError("الامتحان غير موجود.")
            if not _can_manage_exam(s, p, exam):
                raise PermissionDeniedError("ليس لديك صلاحية حذف هذا الامتحان.")
            title = exam.title
            s.delete(exam)
            self.audit(s, "exam.deleted", principal=p, entity_type="exam", entity_id=exam_id,
                       details={"title": title})
