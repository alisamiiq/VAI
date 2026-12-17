"""Student directory and profiles."""
from __future__ import annotations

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


def student_dict(st: Student) -> dict:
    return {
        "id": st.id, "student_number": st.student_number, "full_name": st.full_name,
        "department_id": st.department_id, "department": st.department.name if st.department else "—",
        "section_id": st.section_id, "section": st.section.name if st.section else "—",
        "stage": st.stage or (st.section.stage if st.section else "") or "",
        "phone": st.phone or "", "email": st.email or "",
        "fingerprint_id": st.fingerprint_id or "", "nfc_uid": st.nfc_uid or "",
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
        col_id = dept_obj.college_id if dept_obj else None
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
        if p.is_university_admin:
            raise PermissionDeniedError("college_admin_only")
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
            section = s.get(Section, section_id) if section_id else None
            if section_id and section is None:
                raise ValidationError("Selected section does not exist.", field="section_id")
            if section is not None:
                allowed_secs = scope.section_ids(s, p)
                if allowed_secs is not None and section.id not in allowed_secs:
                    raise PermissionDeniedError("You can only assign students to your own sections.")
            dept = section.department if section else SectionService.resolve_department(s, data.get("department"), college_id=p.college_id)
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
            st.student_number, st.full_name, st.email, st.phone = number, name, email, phone
            st.fingerprint_id, st.nfc_uid, st.status = fingerprint, nfc_uid, status
            st.section_id = section.id if section else None
            st.department_id = dept.id if dept else None
            st.stage = clean(data.get("stage"))[:32] or (section.stage if section and section.stage else "")
            s.flush()
            self.ensure_student_account(s, st)
            self.audit(s, "student.edited" if student_id else "student.created", principal=p,
                       entity_type="student", entity_id=st.id, details={"student_number": number})
            return st.id

    def delete_student(self, student_id: int) -> None:
        p = self.authorize(P.MANAGE_STUDENTS)
        with self.db.session() as s:
            st = s.get(Student, student_id)
            if st is None:
                raise NotFoundError("Student not found.")
            pred = scope.student_filter(s, p)
            if pred is not None and s.scalar(select(Student.id).where(Student.id == st.id, pred)) is None:
                raise PermissionDeniedError("You can only delete your own students.")
            number = st.student_number
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            if stu_role_id is not None:
                stu_user = s.scalar(select(User).where(
                    func.lower(User.username) == number.strip().lower(), User.role_id == stu_role_id
                ))
                if stu_user is not None:
                    from app.models import TelegramLink, UserSession
                    from sqlalchemy import delete as sa_delete
                    s.execute(sa_delete(UserSession).where(UserSession.user_id == stu_user.id))
                    s.execute(sa_delete(TelegramLink).where(TelegramLink.user_id == stu_user.id))
                    s.delete(stu_user)
            s.delete(st)
            self.audit(s, "student.deleted", principal=p, entity_type="student", entity_id=student_id,
                       details={"student_number": number})
        self.ctx.auth.invalidate_cache()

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
            records = [{
                "date": r.date, "time": r.recorded_at, "status": r.status,
                "subject": r.lecture.subject.name, "subject_code": r.lecture.subject.code,
                "room": r.lecture.room,
            } for r in recent]
            return {"student": student_dict(st), "stats": stats, "monthly": months, "records": records}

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
            payload = student_qr_payload(st.student_number, secret=secret)
            uni_name, col_name = scope.tenant_institution_names(s, p, self.ctx.settings)
            return {
                "student": student_dict(st),
                "university_name": uni_name or "University",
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
                payload = student_qr_payload(st.student_number, secret=secret)
                cards.append({"student": student_dict(st), "qr_payload": payload, "qr_svg": qr_svg(payload)})
            uni_name, col_name = scope.tenant_institution_names(s, p, self.ctx.settings)
            return {
                "section": sec.name,
                "department": sec.department.name if sec.department else "",
                "university_name": uni_name or "University",
                "college_name": col_name,
                "cards": cards,
            }

    def import_from_excel(self, xlsx_bytes: bytes) -> dict[str, int]:
        """Bulk-import students from an Excel (.xlsx) workbook (Arabic or English headers)."""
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
            "student_number": {"student id", "student_id", "student number", "id", "الرقم الجامعي", "رقم الطالب", "الرقم"},
            "full_name": {"full name", "full_name", "name", "student name", "الاسم الكامل", "اسم الطالب", "الاسم"},
            "department": {"department", "القسم"},
            "section": {"section", "الشعبة", "رقم الشعبة", "اسم الشعبة"},
            "phone": {"phone", "mobile", "الهاتف", "رقم الهاتف"},
            "email": {"email", "البريد", "البريد الإلكتروني"},
        }
        col_map: dict[str, int] = {}
        for idx, cell in enumerate(rows[0]):
            key = clean(str(cell or "")).lower()
            for field, names in aliases.items():
                if key in names and field not in col_map:
                    col_map[field] = idx
        if "student_number" not in col_map or "full_name" not in col_map:
            raise ValidationError("Excel header must include Student ID / الرقم الجامعي and Full Name / الاسم الكامل.")

        added = skipped = 0
        with self.db.session() as s:
            for row in rows[1:]:
                num = clean(str(row[col_map["student_number"]] or "")) if col_map["student_number"] < len(row) else ""
                name = clean(str(row[col_map["full_name"]] or "")) if col_map["full_name"] < len(row) else ""
                if not num or not name:
                    continue
                if s.scalar(select(Student.id).where(func.lower(Student.student_number) == num.lower())) is not None:
                    skipped += 1
                    continue
                dept_name = clean(str(row[col_map["department"]] or "")) if "department" in col_map and col_map["department"] < len(row) else ""
                sec_name = clean(str(row[col_map["section"]] or "")) if "section" in col_map and col_map["section"] < len(row) else ""
                phone_val = optional(str(row[col_map["phone"]] or "")) if "phone" in col_map and col_map["phone"] < len(row) else None
                email_val = optional(str(row[col_map["email"]] or "")) if "email" in col_map and col_map["email"] < len(row) else None

                dept = SectionService.resolve_department(s, dept_name, college_id=p.college_id) if dept_name else None
                sec = None
                if sec_name and dept is not None:
                    sec = s.scalar(select(Section).where(Section.department_id == dept.id,
                                                         func.lower(Section.name) == sec_name.lower()))
                    if sec is None:
                        sec = Section(name=sec_name[:64], department_id=dept.id)
                        s.add(sec)
                        s.flush()
                        if p.is_instructor_scoped:
                            self.audit(s, "section.created", principal=p, entity_type="section",
                                       entity_id=sec.id, details={"name": sec.name, "department": dept.name})
                st_new = Student(
                    student_number=num[:32], full_name=name[:160],
                    department_id=dept.id if dept else None, section_id=sec.id if sec else None,
                    phone=phone_val, email=email_val, status=StudentStatus.ACTIVE,
                )
                s.add(st_new)
                s.flush()
                self.ensure_student_account(s, st_new)
                if p.is_instructor_scoped:
                    self.audit(s, "student.created", principal=p, entity_type="student",
                               entity_id=st_new.id, details={"student_number": st_new.student_number})
                added += 1
            self.audit(s, "student.imported_excel", principal=p, entity_type="student",
                       details={"added": added, "skipped": skipped})
        return {"added": added, "skipped": skipped}
