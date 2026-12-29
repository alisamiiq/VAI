"""Student directory and profiles."""
from __future__ import annotations

import json
import math
import secrets
from datetime import date, timedelta

from sqlalchemy import func, or_, select

from app.core import security
from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.models import Attendance, Role, Section, Student, StudentStatus, User
from app.services import analytics, scope
from app.services.base import BaseService, clean, optional
from app.services.section_service import SectionService
from app.utils import validators as v
from app.utils.qrcode_svg import qr_svg, student_qr_payload


def _validate_face_descriptor(raw) -> list[float]:
    if not isinstance(raw, list) or len(raw) != 128:
        raise ValidationError("Face descriptor must be a list of exactly 128 numeric values.")
    out: list[float] = []
    for item in raw:
        if isinstance(item, bool) or not isinstance(item, (int, float)):
            raise ValidationError("Face descriptor must contain only numeric values.")
        val = float(item)
        if not math.isfinite(val):
            raise ValidationError("Face descriptor contains invalid non-finite values.")
        out.append(round(val, 5))
    return out


def _parse_stored_descriptors(raw_str: str | None) -> list[list[float]]:
    """Parse legacy single 128-D vector or multi-template [[128], ...] JSON into a list of vectors."""
    if not raw_str:
        return []
    try:
        parsed = json.loads(raw_str)
    except Exception:
        return []
    if not isinstance(parsed, list) or not parsed:
        return []
    if isinstance(parsed[0], (int, float)) and len(parsed) == 128:
        return [[float(x) for x in parsed]]
    vecs: list[list[float]] = []
    for item in parsed:
        if isinstance(item, list) and len(item) == 128 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in item):
            vecs.append([float(x) for x in item])
    return vecs


def student_dict(st: Student) -> dict:
    return {
        "id": st.id, "student_number": st.student_number, "full_name": st.full_name,
        "department_id": st.department_id, "department": st.department.name if st.department else "—",
        "section_id": st.section_id, "section": st.section.name if st.section else "—",
        "stage": st.stage or (st.section.stage if st.section else "") or "",
        "gender": st.gender or "",
        "phone": st.phone or "", "email": st.email or "",
        "fingerprint_id": st.fingerprint_id or "", "nfc_uid": st.nfc_uid or "",
        "has_face": bool(st.face_descriptor),
        "status": st.status, "created_at": st.created_at,
    }


class StudentService(BaseService):
    VIEW = (P.MANAGE_STUDENTS, P.VIEW_STUDENTS, P.VIEW_DEPARTMENT_DATA, P.VIEW_ASSIGNED_SUBJECTS,
            P.RECORD_ATTENDANCE)

    @staticmethod
    def ensure_student_account(s, st: Student) -> User | None:
        """Auto-create (or sync name of) a Student portal account matching Student ID."""
        uname = (st.student_number or "").strip().lower()
        if not uname:
            return None
        stu_role = s.scalar(select(Role).where(Role.name == "Student"))
        if stu_role is None:
            return None
        user = s.scalar(select(User).where(User.username == uname))
        dept_obj = st.department
        uni_id = None
        col_id = (
            dept_obj.college_id
            if dept_obj is not None
            else (st.section.department.college_id if (st.section and st.section.department) else None)
        )
        if col_id is not None:
            from app.models import College
            col = s.get(College, col_id)
            if col is not None:
                uni_id = col.university_id
        if user is not None:
            if user.role_id == stu_role.id:
                user.name = st.full_name
                active_flag = (st.status == StudentStatus.ACTIVE)
                if user.is_active != active_flag:
                    user.is_active = active_flag
                    if not active_flag:
                        from app.models import UserSession
                        from sqlalchemy import delete as sa_delete
                        s.execute(sa_delete(UserSession).where(UserSession.user_id == user.id))
                if col_id is not None:
                    user.college_id = col_id
                    user.university_id = uni_id
            return user
        user = User(
            name=st.full_name,
            username=uname,
            password_hash=security.hash_password(secrets.token_urlsafe(24)),
            role_id=stu_role.id,
            university_id=uni_id,
            college_id=col_id,
            is_active=(st.status == StudentStatus.ACTIVE),
        )
        s.add(user)
        s.flush()
        return user

    def list_students(self, search: str = "", section_id: int | None = None, department_id: int | None = None,
                      status: str | None = None) -> list[dict]:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            q = select(Student).order_by(Student.full_name)
            pred = scope.student_filter(s, p)
            if pred is not None:
                q = q.where(pred)
            if search := clean(search):
                like = f"%{search}%"
                q = q.where(or_(Student.full_name.ilike(like), Student.student_number.ilike(like),
                                Student.fingerprint_id.ilike(like), Student.nfc_uid.ilike(like),
                                Student.email.ilike(like)))
            if section_id:
                q = q.where(Student.section_id == section_id)
            if department_id:
                q = q.where(Student.department_id == department_id)
            if status:
                q = q.where(Student.status == status)
            return [student_dict(st) for st in s.scalars(q).unique()]

    def save_student(self, student_id: int | None, data: dict) -> int:
        p = self.authorize(P.MANAGE_STUDENTS)
        number = v.required(data.get("student_number"), "Student ID", "student_number", 32)
        name = v.required(data.get("full_name"), "Full name", "full_name", 160)
        email = v.email(data.get("email"))
        phone = v.phone(data.get("phone"))
        fingerprint = optional(data.get("fingerprint_id"))
        nfc_uid = optional(data.get("nfc_uid"))
        status = data.get("status") or StudentStatus.ACTIVE
        if status not in StudentStatus.ALL:
            raise ValidationError("Invalid status.", field="status")
        section_id = v.to_int(data.get("section_id"), "Section", "section_id", optional=True)

        with self.db.session() as s:
            def taken(col, value):
                q = select(Student.id).where(func.lower(col) == value.lower())
                if student_id:
                    q = q.where(Student.id != student_id)
                return s.scalar(q) is not None

            if taken(Student.student_number, number):
                raise ConflictError(f"Student ID {number} already exists.", field="student_number")
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            colliding_staff = s.scalar(
                select(User.id).where(func.lower(User.username) == number.lower(),
                                      User.role_id != stu_role_id if stu_role_id is not None else True)
            )
            if colliding_staff is not None:
                raise ConflictError("Student ID conflicts with an existing staff username.", field="student_number")
            if fingerprint and taken(Student.fingerprint_id, fingerprint):
                raise ConflictError("This fingerprint ID is already linked to another student.",
                                    field="fingerprint_id")
            if nfc_uid and taken(Student.nfc_uid, nfc_uid):
                raise ConflictError("This NFC card UID is already linked to another student.",
                                    field="nfc_uid")
            new_dept_name = clean(data.get("new_department"))[:120]
            new_sec_name = clean(data.get("new_section"))[:64]
            section = s.get(Section, section_id) if (section_id and not new_sec_name) else None
            if section_id and not new_sec_name and section is None:
                raise ValidationError("Selected section does not exist.", field="section_id")
            if section is not None:
                allowed_secs = scope.section_ids(s, p)
                if allowed_secs is not None and section.id not in allowed_secs:
                    raise PermissionDeniedError("You can only assign students to your own sections.")
            if new_dept_name:
                dept = SectionService.resolve_department(s, new_dept_name, college_id=p.college_id)
                if section is not None and dept is not None and section.department_id != dept.id:
                    section = None
            else:
                dept = section.department if section else SectionService.resolve_department(s, data.get("department"), college_id=p.college_id)
            if new_sec_name:
                if dept is None:
                    raise ValidationError("اختر قسماً أو أضف قسماً جديداً لربط الشعبة الجديدة به.", field="department")
                existing_sec = s.scalar(
                    select(Section).where(
                        Section.department_id == dept.id,
                        func.lower(Section.name) == new_sec_name.lower(),
                    )
                )
                if existing_sec is None:
                    stage_val = clean(data.get("stage"))[:32]
                    existing_sec = Section(name=new_sec_name, department_id=dept.id, stage=stage_val)
                    s.add(existing_sec)
                    s.flush()
                    self.audit(s, "section.created", principal=p, entity_type="section", entity_id=existing_sec.id,
                               details={"name": new_sec_name, "department": dept.name, "inline_student": True})
                section = existing_sec
            if p.college_id is not None and dept is None and section is None:
                raise ValidationError("Select a section or department for this student.", field="section_id")

            if student_id:
                st = s.get(Student, student_id)
                if st is None:
                    raise NotFoundError("Student not found.")
                pred = scope.student_filter(s, p)
                if pred is not None and s.scalar(select(Student.id).where(Student.id == st.id, pred)) is None:
                    raise PermissionDeniedError("You can only edit your own students.")
            else:
                st = Student()
                s.add(st)
            old_number = st.student_number if student_id else None
            st.student_number, st.full_name, st.email, st.phone = number, name, email, phone
            st.fingerprint_id, st.nfc_uid, st.status = fingerprint, nfc_uid, status
            st.section_id = section.id if section else None
            st.department_id = dept.id if dept else None
            st.gender = self._normalise_gender(data.get("gender"))
            st.stage = clean(data.get("stage"))[:32] or (section.stage if section and section.stage else "")
            if old_number and old_number.strip().lower() != number.strip().lower():
                stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
                if stu_role_id is not None:
                    old_u = s.scalar(select(User).where(
                        func.lower(User.username) == old_number.strip().lower(),
                        User.role_id == stu_role_id,
                    ))
                    new_u_exists = s.scalar(select(User.id).where(
                        func.lower(User.username) == number.strip().lower()
                    )) is not None
                    if old_u is not None and not new_u_exists:
                        old_u.username = number.strip().lower()
            s.flush()
            self.ensure_student_account(s, st)
            self.audit(s, "student.edited" if student_id else "student.created", principal=p,
                       entity_type="student", entity_id=st.id, details={"student_number": number})
            return st.id

    def delete_student(self, student_id: int) -> str:
        p = self.authorize(P.MANAGE_STUDENTS)
        from app.models import Attendance, Notification, NotificationRead, PushSubscription, TelegramLink, UserSession
        from sqlalchemy import delete as sa_delete
        with self.db.session() as s:
            st = s.get(Student, student_id)
            if st is None:
                raise NotFoundError("Student not found.")
            pred = scope.student_filter(s, p)
            if pred is not None and s.scalar(select(Student.id).where(Student.id == st.id, pred)) is None:
                raise PermissionDeniedError("You can only delete your own students.")
            number = st.student_number
            s.execute(sa_delete(Attendance).where(Attendance.student_id == st.id))
            s.execute(sa_delete(PushSubscription).where(PushSubscription.student_id == st.id))
            s.execute(sa_delete(Notification).where(Notification.target_student_id == st.id))
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            if stu_role_id is not None:
                stu_user = s.scalar(select(User).where(
                    func.lower(User.username) == number.strip().lower(), User.role_id == stu_role_id
                ))
                if stu_user is not None:
                    s.execute(sa_delete(UserSession).where(UserSession.user_id == stu_user.id))
                    s.execute(sa_delete(TelegramLink).where(TelegramLink.user_id == stu_user.id))
                    s.execute(sa_delete(NotificationRead).where(NotificationRead.user_id == stu_user.id))
                    s.execute(sa_delete(PushSubscription).where(PushSubscription.user_id == stu_user.id))
                    s.delete(stu_user)
            s.delete(st)
            self.audit(s, "student.deleted", principal=p, entity_type="student", entity_id=student_id,
                       details={"student_number": number})
        self.ctx.auth.invalidate_cache()
        return number

    def delete_students_bulk(self, student_ids: list[int]) -> dict:
        """Delete multiple students (and ALL their related data/accounts) in one scoped transaction."""
        p = self.authorize(P.MANAGE_STUDENTS)
        clean_ids = sorted({int(x) for x in student_ids if isinstance(x, (int, str)) and str(x).isdigit()})
        if not clean_ids:
            raise ValidationError("No students selected for deletion.")
        from app.models import Attendance, Notification, NotificationRead, PushSubscription, TelegramLink, UserSession
        from sqlalchemy import delete as sa_delete
        deleted = 0
        deleted_numbers: list[str] = []
        with self.db.session() as s:
            q = select(Student).where(Student.id.in_(clean_ids))
            pred = scope.student_filter(s, p)
            if pred is not None:
                q = q.where(pred)
            targets = list(s.scalars(q))
            if not targets:
                return {"deleted": 0, "student_numbers": []}
            target_ids = [st.id for st in targets]
            deleted_numbers = [st.student_number for st in targets if st.student_number]
            s.execute(sa_delete(Attendance).where(Attendance.student_id.in_(target_ids)))
            s.execute(sa_delete(PushSubscription).where(PushSubscription.student_id.in_(target_ids)))
            s.execute(sa_delete(Notification).where(Notification.target_student_id.in_(target_ids)))
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            usernames = [n.strip().lower() for n in deleted_numbers]
            if stu_role_id is not None and usernames:
                stu_users = list(s.scalars(select(User).where(
                    func.lower(User.username).in_(usernames), User.role_id == stu_role_id
                )))
                if stu_users:
                    uids = [u.id for u in stu_users]
                    s.execute(sa_delete(UserSession).where(UserSession.user_id.in_(uids)))
                    s.execute(sa_delete(TelegramLink).where(TelegramLink.user_id.in_(uids)))
                    s.execute(sa_delete(NotificationRead).where(NotificationRead.user_id.in_(uids)))
                    s.execute(sa_delete(PushSubscription).where(PushSubscription.user_id.in_(uids)))
                    for u in stu_users:
                        s.delete(u)
            for st in targets:
                s.delete(st)
                deleted += 1
            self.audit(s, "student.bulk_deleted", principal=p, entity_type="student",
                       details={"deleted": deleted})
        self.ctx.auth.invalidate_cache()
        return {"deleted": deleted, "student_numbers": deleted_numbers}

    def save_face_descriptor(
        self,
        student_id: int,
        descriptor: list[float] | None = None,
        *,
        descriptors: list[list[float]] | None = None,
    ) -> dict:
        """Enroll, update, or clear a student's 128-D face template(s) (zero images stored)."""
        p = self.authorize(P.MANAGE_STUDENTS)
        clean_list: list[list[float]] | None = None
        if descriptors is not None:
            if not isinstance(descriptors, list) or not (1 <= len(descriptors) <= 5):
                raise ValidationError("Face descriptors must contain between 1 and 5 templates.")
            clean_list = [_validate_face_descriptor(item) for item in descriptors]
            payload_str: str | None = json.dumps(clean_list)
            tpl_count = len(clean_list)
        elif descriptor is not None:
            vec = _validate_face_descriptor(descriptor)
            payload_str = json.dumps(vec)
            tpl_count = 1
        else:
            payload_str = None
            tpl_count = 0
        with self.db.session() as s:
            st = s.get(Student, student_id)
            if st is None:
                raise NotFoundError("Student not found.")
            pred = scope.student_filter(s, p)
            if pred is not None and s.scalar(select(Student.id).where(Student.id == st.id, pred)) is None:
                raise PermissionDeniedError("You can only manage your own students.")
            if payload_str is None:
                st.face_descriptor = None
                self.audit(s, "student.face_cleared", principal=p, entity_type="student", entity_id=st.id)
            else:
                st.face_descriptor = payload_str
                self.audit(s, "student.face_enrolled", principal=p, entity_type="student", entity_id=st.id,
                           details={"templates": tpl_count})
            return {"ok": True, "student_id": st.id, "has_face": bool(st.face_descriptor), "templates": tpl_count}

    def profile(self, student_id: int | None = None) -> dict:
        """Full profile. ``None`` resolves the signed-in student's own record."""
        p = self.principal()
        with self.db.session() as s:
            if student_id is None:
                p.require_any(P.VIEW_OWN_PROFILE, *self.VIEW)
                st = scope.own_student(s, p)
                if st is None:
                    raise NotFoundError("No student record is linked to this account. "
                                        "A student account's username must match the Student ID.")
            else:
                p.require_any(*self.VIEW, P.VIEW_OWN_PROFILE)
                st = s.get(Student, student_id)
                if st is None:
                    raise NotFoundError("Student not found.")
                pred = scope.student_filter(s, p)
                if pred is not None and not s.scalar(select(Student.id).where(Student.id == st.id, pred)):
                    raise PermissionDeniedError(P.VIEW_STUDENTS)

            stats = analytics.student_stats(s, st)
            # Monthly series for the last 6 months.
            today = date.today()
            months = []
            for i in range(5, -1, -1):
                y, m = today.year, today.month - i
                while m <= 0:
                    m += 12
                    y -= 1
                start = date(y, m, 1)
                end = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1))
                ms = analytics.student_stats(s, st, start, end)
                months.append({"label": start.strftime("%b"), "value": ms["rate"] or 0.0,
                               "attended": ms["attended"], "expected": ms["expected"]})
            recent = s.scalars(select(Attendance).where(Attendance.student_id == st.id)
                               .order_by(Attendance.recorded_at.desc()).limit(25)).unique()
            def _lec_instructor_name(lec) -> str:
                if lec is None:
                    return "—"
                if lec.instructor_user_id:
                    u = s.get(User, lec.instructor_user_id)
                    if u and u.name:
                        return u.name
                if lec.subject and lec.subject.instructor_name:
                    return lec.subject.instructor_name
                return "—"

            records = [{
                "date": r.date, "time": r.recorded_at, "status": r.status,
                "subject": r.lecture.subject.name, "subject_code": r.lecture.subject.code,
                "room": r.lecture.room,
                "instructor": _lec_instructor_name(r.lecture),
            } for r in recent]
            cutoff = today - timedelta(days=14)
            from app.utils.formatting import fmt_time
            recent_absences = [
                {
                    "date": r.date,
                    "start_time": fmt_time(r.lecture.start_time) if r.lecture and r.lecture.start_time else "",
                    "subject": r.lecture.subject.name if r.lecture and r.lecture.subject else "—",
                    "subject_code": r.lecture.subject.code if r.lecture and r.lecture.subject else "",
                    "instructor": _lec_instructor_name(r.lecture),
                    "room": r.lecture.room if r.lecture else "",
                }
                for r in s.scalars(
                    select(Attendance).where(
                        Attendance.student_id == st.id,
                        Attendance.status == "absent",
                        Attendance.date >= cutoff,
                    ).order_by(Attendance.date.desc(), Attendance.recorded_at.desc()).limit(10)
                ).unique()
            ]
            # Per-subject attendance breakdown for the Student Portal
            all_stu_recs = list(s.scalars(select(Attendance).where(Attendance.student_id == st.id)).unique())
            subj_agg: dict[int, dict] = {}
            for r in all_stu_recs:
                subj = r.lecture.subject if r.lecture else None
                if subj is None:
                    continue
                bucket = subj_agg.setdefault(subj.id, {
                    "subject_id": subj.id, "subject_code": subj.code, "subject": subj.name,
                    "present": 0, "late": 0, "excused": 0, "absent": 0, "expected": 0,
                })
                bucket["expected"] += 1
                if r.status == "present":
                    bucket["present"] += 1
                elif r.status == "late":
                    bucket["late"] += 1
                elif r.status == "excused":
                    bucket["excused"] += 1
                elif r.status == "absent":
                    bucket["absent"] += 1
            by_subject = []
            for b in subj_agg.values():
                eff_exp = max(0, b["expected"] - b["excused"])
                attended = b["present"] + b["late"]
                b["rate"] = round(100.0 * attended / eff_exp, 1) if eff_exp else None
                b["absence_pct"] = round(100.0 * b["absent"] / eff_exp, 1) if eff_exp else 0.0
                by_subject.append(b)
            by_subject.sort(key=lambda x: (-x["absence_pct"], x["subject_code"]))
            return {
                "student": student_dict(st), "stats": stats, "monthly": months,
                "records": records, "by_subject": by_subject, "recent_absences": recent_absences,
            }

    def find_by_fingerprint(self, s, fingerprint_id: str) -> Student | None:
        return s.scalar(select(Student).where(Student.fingerprint_id == fingerprint_id))

    def id_card(self, student_id: int) -> dict:
        """Generate printable Lecture Attendance Card data + scannable QR SVG."""
        p = self.principal()
        p.require_any(*self.VIEW, P.VIEW_OWN_PROFILE)
        with self.db.session() as s:
            st = s.get(Student, student_id)
            if st is None:
                raise NotFoundError("Student not found.")
            pred = scope.student_filter(s, p)
            if pred is not None and not s.scalar(select(Student.id).where(Student.id == st.id, pred)):
                raise PermissionDeniedError(P.VIEW_STUDENTS)
            secret = self.ctx.config.auth_secret or "VAI-QR-KEY"
            payload = (st.qr_payload or "").strip() or student_qr_payload(st.student_number, secret=secret)
            uni_name, col_name = scope.tenant_institution_names(s, p, self.ctx.settings)
            return {
                "student": student_dict(st),
                "university_name": uni_name or "",
                "college_name": col_name,
                "qr_payload": payload,
                "qr_svg": qr_svg(payload),
            }

    def section_id_cards(self, section_id: int) -> dict:
        """Bulk printable Lecture Attendance Cards for every active student in a section."""
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            sec = s.get(Section, section_id)
            if sec is None:
                raise NotFoundError("Section not found.")
            allowed = scope.section_ids(s, p)
            if allowed is not None and sec.id not in allowed:
                raise PermissionDeniedError(P.VIEW_STUDENTS)
            students = list(s.scalars(
                select(Student).where(Student.section_id == sec.id, Student.status == StudentStatus.ACTIVE)
                .order_by(Student.full_name)
            ).unique())
            secret = self.ctx.config.auth_secret or "VAI-QR-KEY"
            cards = []
            for st in students:
                payload = (st.qr_payload or "").strip() or student_qr_payload(st.student_number, secret=secret)
                cards.append({"student": student_dict(st), "qr_payload": payload, "qr_svg": qr_svg(payload)})
            uni_name, col_name = scope.tenant_institution_names(s, p, self.ctx.settings)
            return {
                "section": sec.name,
                "department": sec.department.name if sec.department else "",
                "university_name": uni_name or "",
                "college_name": col_name,
                "cards": cards,
            }

    @staticmethod
    def _normalise_arabic_header(text: object) -> str:
        """Normalise Arabic/English Excel column headers for reliable matching."""
        import re
        s = clean(str(text or "")).lower()
        s = s.replace("ـ", "")  # tatweel
        s = re.sub(r"[\u064b-\u065f\u0670]", "", s)  # tashkeel
        s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
        s = re.sub(r"[^\w\u0600-\u06ff/#]+", " ", s).strip()
        return s

    @staticmethod
    def _normalise_gender(val: object) -> str:
        s = StudentService._normalise_arabic_header(val)
        if not s:
            return ""
        if s in ("ذكر", "ذ", "m", "male", "boy", "ولد", "طالب"):
            return "ذكر"
        if s in ("انثي", "انثى", "ا", "f", "female", "girl", "بنت", "طالبه"):
            return "أنثى"
        if "ذكر" in s and "انث" not in s:
            return "ذكر"
        if "انث" in s and "ذكر" not in s:
            return "أنثى"
        return ""

    @staticmethod
    def _normalise_digits(text: str) -> str:
        trans = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
        return text.translate(trans)

    @staticmethod
    def _normalise_section_key(val: object) -> str:
        """Canonicalize section labels so ``1``, ``١``, ``شعبة 1``, and ``الشعبة الأولى`` match cleanly."""
        import re
        s = StudentService._normalise_arabic_header(val)
        s = StudentService._normalise_digits(s)
        if not s:
            return ""
        # Strip common Arabic/English section prefixes
        s = re.sub(r"^(الشعبه|الشعب|شعبه|شعب|رقم الشعبه|رقم الشعب|اسم الشعبه|section|sec|class|group)\s*", "", s).strip()
        ordinals = {
            "الاولي": "1", "اولي": "1", "الاول": "1", "اول": "1", "واحد": "1",
            "الثانيه": "2", "ثانيه": "2", "الثاني": "2", "ثاني": "2", "اثنين": "2", "اثنان": "2",
            "الثالثه": "3", "ثالثه": "3", "الثالث": "3", "ثالث": "3", "ثلاثه": "3",
            "الرابعه": "4", "رابعه": "4", "الرابع": "4", "رابع": "4", "اربعه": "4",
            "الخامسه": "5", "خامسه": "5", "الخامس": "5", "خامس": "5", "خمسه": "5",
            "السادسه": "6", "سادسه": "6", "السادس": "6", "سادس": "6", "سته": "6",
            "السابعه": "7", "سابعه": "7", "السابع": "7", "سابع": "7", "سبعه": "7",
            "الثامنه": "8", "ثامنه": "8", "الثامن": "8", "ثامن": "8", "ثمانيه": "8",
            "التاسعه": "9", "تاسعه": "9", "التاسع": "9", "تاسع": "9", "تسعه": "9",
            "العاشره": "10", "عاشره": "10", "العاشر": "10", "عاشر": "10", "عشره": "10",
        }
        return ordinals.get(s, s)

    @staticmethod
    def _cell_text(val: object) -> str:
        if val is None:
            return ""
        if isinstance(val, float) and val.is_integer():
            return str(int(val))
        return clean(str(val))

    def import_from_excel(self, xlsx_bytes: bytes, *, default_department: str = "",
                          default_section_id: int | None = None) -> dict:
        """Bulk-import students from an Excel (.xlsx) workbook with flexible Arabic/English layouts.

        Supports title rows above headers, serial numbers (``التسلسل`` / ``ت``), student names
        (``اسم الطالب`` / ``الاسم الرباعي`` / etc.), gender (``ذكر`` / ``أنثى``), and section numbers
        (``الشعبة`` / ``رقم الشعبة`` / ``الشعب``).
        """
        from io import BytesIO
        from openpyxl import load_workbook

        p = self.authorize(P.MANAGE_STUDENTS)
        try:
            wb = load_workbook(BytesIO(xlsx_bytes), read_only=True, data_only=True)
            ws = wb.active
            rows = list(ws.iter_rows(values_only=True))
            wb.close()
        except Exception:
            raise ValidationError("Invalid Excel (.xlsx) file.") from None
        if len(rows) < 2:
            raise ValidationError("Excel file must contain a header row and at least one student row.")

        aliases = {
            "student_number": {
                "student id", "student_id", "student number", "id", "code", "student code",
                "الرقم الجامعي", "رقم الطالب", "كود الطالب", "الرقم", "رقم القيد",
            },
            "serial": {
                "ت", "تسلسل", "التسلسل", "رقم التسلسل", "الرقم التسلسلي", "الترقيم",
                "no", "no.", "#", "seq", "serial", "serial no", "sn", "s/n", "index",
            },
            "full_name": {
                "full name", "full_name", "name", "student name", "student",
                "الاسم الكامل", "اسم الطالب", "الاسم", "الاسم الرباعي", "الاسم الثلاثي",
                "اسم الطالب الكامل", "اسم الطالب الرباعي", "اسم الطالب الثلاثي",
                "اسم الطالب الرباعي واللقب", "اسم الطالب الثلاثي واللقب", "الاسم الرباعي واللقب",
                "الاسم الثلاثي واللقب",
            },
            "gender": {
                "gender", "sex", "الجنس", "النوع", "ذكر ام انثى", "ذكر/انثى", "ذكر او انثى",
                "جنس الطالب", "ذكر / انثى", "ذكر و انثى", "الجنس ذكر/انثى",
            },
            "department": {"department", "dept", "القسم", "اسم القسم", "الفرع"},
            "section": {
                "section", "class", "group", "sec", "section no", "section number",
                "الشعبة", "الشعب", "رقم الشعبة", "اسم الشعبة", "شعبة", "شعبه", "رقم الشعبه",
            },
            "stage": {"stage", "level", "year", "grade", "المرحلة", "المرحلة الدراسية", "الصف", "المرحله"},
            "phone": {"phone", "mobile", "tel", "الهاتف", "رقم الهاتف", "الموبايل", "رقم الموبايل"},
            "email": {"email", "e mail", "mail", "البريد", "البريد الإلكتروني", "الايميل"},
        }
        norm_aliases = {
            field: {self._normalise_arabic_header(n) for n in names}
            for field, names in aliases.items()
        }

        def _detect_headers(row_vals) -> dict[str, int]:
            cmap: dict[str, int] = {}
            for idx, cell in enumerate(row_vals):
                key = self._normalise_arabic_header(cell)
                if not key:
                    continue
                for field, names in norm_aliases.items():
                    if key in names and field not in cmap:
                        cmap[field] = idx
                        break
            # Flexible substring pass for multi-word Arabic headers like "اسم الطالب (رباعي)" or "الجنس (ذكر/أنثى)"
            for idx, cell in enumerate(row_vals):
                key = self._normalise_arabic_header(cell)
                if not key or idx in cmap.values():
                    continue
                if "full_name" not in cmap and ("اسم الطالب" in key or "الاسم الرباعي" in key or "الاسم الثلاثي" in key or "الاسم الكامل" in key or key == "الاسم"):
                    cmap["full_name"] = idx
                elif "gender" not in cmap and ("جنس" in key or ("ذكر" in key and "انث" in key)):
                    cmap["gender"] = idx
                elif "section" not in cmap and ("شعب" in key):
                    cmap["section"] = idx
                elif "department" not in cmap and ("قسم" in key):
                    cmap["department"] = idx
                elif "stage" not in cmap and ("مرحل" in key):
                    cmap["stage"] = idx
                elif "student_number" not in cmap and ("الرقم الجامعي" in key or "رقم الطالب" in key or "كود الطالب" in key):
                    cmap["student_number"] = idx
                elif "serial" not in cmap and ("تسلسل" in key or key in ("ت", "seq", "no")):
                    cmap["serial"] = idx
            return cmap

        header_idx = -1
        col_map: dict[str, int] = {}
        best_score = 0
        for r_idx, r_vals in enumerate(rows[:15]):
            cmap = _detect_headers(r_vals)
            score = len(cmap) + (3 if "full_name" in cmap else 0) + (2 if "student_number" in cmap or "serial" in cmap else 0)
            if "full_name" in cmap and score > best_score:
                best_score = score
                header_idx = r_idx
                col_map = cmap

        if "full_name" not in col_map:
            raise ValidationError("لم يتم العثور على عمود اسم الطالب في الملف. تأكد من وجود عمود (اسم الطالب / الاسم الكامل / Full Name).")

        added = skipped = 0
        by_section: dict[str, int] = {}
        skipped_rows: list[dict] = []
        with self.db.session() as s:
            def_sec = s.get(Section, default_section_id) if default_section_id else None
            if default_section_id and def_sec is None:
                raise ValidationError("Selected section does not exist.", field="section_id")
            if def_sec is not None:
                allowed_secs = scope.section_ids(s, p)
                if allowed_secs is not None and def_sec.id not in allowed_secs:
                    raise PermissionDeniedError("You can only import students into your own sections.")
            def_dept = def_sec.department if def_sec else (
                SectionService.resolve_department(s, default_department, college_id=p.college_id) if clean(default_department) else None
            )

            # Cache normalized section lookup per department so "1", "١", "شعبة 1", "الشعبة الأولى" map strictly
            # to the existing section without creating duplicates or placing students in the wrong section.
            sec_cache: dict[int, dict[str, Section]] = {}

            def _dept_sec_map(dept_id: int) -> dict[str, Section]:
                if dept_id not in sec_cache:
                    existing_secs = list(s.scalars(select(Section).where(Section.department_id == dept_id)))
                    m: dict[str, Section] = {}
                    for sc in existing_secs:
                        m[sc.name.strip().lower()] = sc
                        k = self._normalise_section_key(sc.name)
                        if k:
                            m[k] = sc
                    sec_cache[dept_id] = m
                return sec_cache[dept_id]

            auto_seq = 0
            for excel_row_num, row in enumerate(rows[header_idx + 1:header_idx + 5001], start=header_idx + 2):
                if not row:
                    continue
                name = self._cell_text(row[col_map["full_name"]]) if col_map["full_name"] < len(row) else ""
                if not name or self._normalise_arabic_header(name) in norm_aliases["full_name"]:
                    continue
                raw_num = self._normalise_digits(self._cell_text(row[col_map["student_number"]])).replace(":", "").strip() if "student_number" in col_map and col_map["student_number"] < len(row) else ""
                raw_serial = self._normalise_digits(self._cell_text(row[col_map["serial"]])) if "serial" in col_map and col_map["serial"] < len(row) else ""
                dept_name = self._cell_text(row[col_map["department"]]) if "department" in col_map and col_map["department"] < len(row) else ""
                sec_name = self._cell_text(row[col_map["section"]]) if "section" in col_map and col_map["section"] < len(row) else ""
                stage_val = self._cell_text(row[col_map["stage"]]) if "stage" in col_map and col_map["stage"] < len(row) else ""
                gender_val = self._normalise_gender(row[col_map["gender"]]) if "gender" in col_map and col_map["gender"] < len(row) else ""
                phone_val = optional(self._cell_text(row[col_map["phone"]])) if "phone" in col_map and col_map["phone"] < len(row) else None
                if phone_val:
                    phone_val = phone_val[:32]
                email_val = optional(self._cell_text(row[col_map["email"]])) if "email" in col_map and col_map["email"] < len(row) else None
                if email_val:
                    email_val = email_val[:160]

                # Resolve Department & Section strictly from each row's section value
                dept = SectionService.resolve_department(s, dept_name, college_id=p.college_id) if dept_name else def_dept
                sec = None
                if sec_name and dept is not None:
                    smap = _dept_sec_map(dept.id)
                    sec_key = self._normalise_section_key(sec_name)
                    sec = smap.get(sec_name.strip().lower()) or (smap.get(sec_key) if sec_key else None)
                    if sec is None:
                        clean_sec_label = self._normalise_digits(sec_name.strip())[:64]
                        sec = Section(name=clean_sec_label, department_id=dept.id, stage=stage_val[:32])
                        s.add(sec)
                        s.flush()
                        smap[sec.name.strip().lower()] = sec
                        if sec_key:
                            smap[sec_key] = sec
                        if p.is_instructor_scoped:
                            self.audit(s, "section.created", principal=p, entity_type="section",
                                       entity_id=sec.id, details={"name": sec.name, "department": dept.name})
                elif def_sec is not None and not dept_name:
                    sec = def_sec
                    dept = def_sec.department

                # Determine unique Student ID (uses Student ID if present, otherwise builds a clean code from Serial + Section)
                num = raw_num
                if not num:
                    auto_seq += 1
                    seq_token = "".join(ch for ch in (raw_serial or str(auto_seq)) if ch.isalnum()) or str(auto_seq)
                    sec_tag = f"S{sec.id}" if sec is not None else (f"D{dept.id}" if dept is not None else "ST")
                    # Skip if same student name already exists in the same section
                    dup_q = select(Student.id).where(func.lower(Student.full_name) == name.lower())
                    if sec is not None:
                        dup_q = dup_q.where(Student.section_id == sec.id)
                    elif dept is not None:
                        dup_q = dup_q.where(Student.department_id == dept.id)
                    if s.scalar(dup_q) is not None:
                        skipped += 1
                        if len(skipped_rows) < 100:
                            skipped_rows.append({"row": excel_row_num, "name": name[:80], "reason": "الاسم مكرر في نفس الشعبة"})
                        continue
                    candidate = f"{sec_tag}-{seq_token}"
                    suffix = 1
                    while s.scalar(select(Student.id).where(func.lower(Student.student_number) == candidate.lower())) is not None:
                        suffix += 1
                        candidate = f"{sec_tag}-{seq_token}-{suffix}"
                    num = candidate
                elif s.scalar(select(Student.id).where(func.lower(Student.student_number) == num.lower())) is not None:
                    skipped += 1
                    if len(skipped_rows) < 100:
                        skipped_rows.append({"row": excel_row_num, "name": name[:80], "reason": f"الرقم الجامعي مسجل مسبقاً ({num})"})
                    continue

                st_new = Student(
                    student_number=num[:32],
                    full_name=name[:160],
                    department_id=dept.id if dept else None,
                    section_id=sec.id if sec else None,
                    stage=(stage_val[:32] or (sec.stage if sec and sec.stage else "")),
                    gender=gender_val,
                    phone=phone_val,
                    email=email_val,
                    status=StudentStatus.ACTIVE,
                )
                s.add(st_new)
                s.flush()
                self.ensure_student_account(s, st_new)
                if p.is_instructor_scoped:
                    self.audit(s, "student.created", principal=p, entity_type="student",
                               entity_id=st_new.id, details={"student_number": st_new.student_number})
                added += 1
                sec_lbl = sec.name if sec is not None else "غير محدد"
                by_section[sec_lbl] = by_section.get(sec_lbl, 0) + 1
            self.audit(s, "student.imported_excel", principal=p, entity_type="student",
                       details={"added": added, "skipped": skipped, "columns": sorted(col_map.keys()), "by_section": by_section})
        return {
            "added": added,
            "skipped": skipped,
            "detected_columns": sorted(col_map.keys()),
            "by_section": by_section,
            "skipped_rows": skipped_rows,
        }
