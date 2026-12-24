"""Multi-University & Multi-College SaaS management (Developer -> University -> College)."""
from __future__ import annotations

import json
import secrets
from datetime import datetime

from sqlalchemy import and_, delete, func, or_, select

from app.core import security
from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import ADMIN_ROLE
from app.models import (
    Attendance, AttendanceStatus, College, Department, DepartmentMaterial, Lecture, Role, Section,
    Setting, Student, Subject, TelegramLink, University, User, UserSession, section_subjects,
)
from app.services.auth_service import normalise_username, validate_name
from app.services.base import BaseService, clean
from app.utils import validators as v


DEFAULT_UNI_CODE = "VAI-SYSTEM-DEFAULT"


def _gen_code(prefix: str) -> str:
    return f"VAI-{prefix}-{secrets.token_hex(4).upper()}"


class PlatformService(BaseService):
    """Manages isolated College Accounts directly from the Developer console (+ legacy University support)."""

    @staticmethod
    def _default_university(s) -> University:
        uni = s.scalar(select(University).where(University.invite_code == DEFAULT_UNI_CODE))
        if uni is None:
            uni = University(name="", invite_code=DEFAULT_UNI_CODE, is_active=True)
            s.add(uni)
            s.flush()
        return uni

    def _effective_uni_name(self, col: College) -> str:
        custom = self.ctx.settings.raw_college_value(col.id, "university_name")
        if custom is not None:
            return str(custom)
        if col.university and col.university.invite_code != DEFAULT_UNI_CODE:
            return col.university.name
        return ""

    # ---- Developer: Universities ---------------------------------------
    def _require_developer(self):
        p = self.principal()
        if not p.is_platform_developer:
            raise PermissionDeniedError("platform_developer_only")
        return p

    def developer_overview(self) -> dict:
        self._require_developer()
        with self.db.session() as s:
            from app.models import Attendance
            col_depts = select(Department.id).where(Department.college_id.is_not(None))
            col_secs = select(Section.id).where(Section.department_id.in_(col_depts))
            col_subjs = select(Subject.id).where(Subject.college_id.is_not(None))
            col_lecs = select(Lecture.id).where(
                or_(Lecture.subject_id.in_(col_subjs), Lecture.section_id.in_(col_secs))
            )
            totals = {
                "universities": int(s.scalar(select(func.count(University.id)).where(University.invite_code != DEFAULT_UNI_CODE)) or 0),
                "active_universities": int(s.scalar(select(func.count(University.id)).where(University.is_active.is_(True), University.invite_code != DEFAULT_UNI_CODE)) or 0),
                "colleges": int(s.scalar(select(func.count(College.id))) or 0),
                "departments": int(s.scalar(select(func.count(Department.id)).where(Department.college_id.is_not(None))) or 0),
                "sections": int(s.scalar(select(func.count(Section.id)).where(Section.department_id.in_(col_depts))) or 0),
                "subjects": int(s.scalar(select(func.count(Subject.id)).where(Subject.college_id.is_not(None))) or 0),
                "students": int(s.scalar(select(func.count(Student.id)).where(
                    or_(Student.department_id.in_(col_depts), Student.section_id.in_(col_secs))
                )) or 0),
                "users": int(s.scalar(select(func.count(User.id)).where(User.university_id.is_not(None))) or 0),
                "lectures": int(s.scalar(select(func.count(Lecture.id)).where(Lecture.id.in_(col_lecs))) or 0),
                "attendance": int(s.scalar(select(func.count(Attendance.id)).where(Attendance.lecture_id.in_(col_lecs))) or 0),
                "materials": int(s.scalar(select(func.count(DepartmentMaterial.id)).where(DepartmentMaterial.department_id.in_(col_depts))) or 0),
            }
            unis = self.list_universities()
            colleges_out = self.list_colleges()
            return {"totals": totals, "universities": unis, "colleges": colleges_out}

    def list_universities(self) -> list[dict]:
        self._require_developer()
        with self.db.session() as s:
            unis = list(s.scalars(select(University).where(University.invite_code != DEFAULT_UNI_CODE).order_by(University.id.desc())))
            col_counts = dict(s.execute(select(College.university_id, func.count(College.id))
                                        .group_by(College.university_id)).all())
            usr_counts = dict(s.execute(select(User.university_id, func.count(User.id))
                                        .where(User.university_id.is_not(None))
                                        .group_by(User.university_id)).all())
            admins: dict[int, tuple[str, str]] = {}
            for u in s.scalars(
                select(User).join(Role)
                .where(User.university_id.is_not(None), User.college_id.is_(None), Role.name == ADMIN_ROLE)
                .order_by(User.id.asc())
            ):
                if u.university_id and u.university_id not in admins:
                    admins[u.university_id] = (u.username, u.name)
            return [{
                "id": uni.id,
                "name": uni.name,
                "invite_code": uni.invite_code,
                "is_active": uni.is_active,
                "activated_at": uni.activated_at,
                "colleges": int(col_counts.get(uni.id, 0)),
                "users": int(usr_counts.get(uni.id, 0)),
                "admin_username": admins.get(uni.id, ("", ""))[0],
                "admin_name": admins.get(uni.id, ("", ""))[1],
                "created_at": uni.created_at,
            } for uni in unis]

    def create_university(self, name: str, *, admin_name: str = "", admin_username: str = "",
                          admin_password: str = "") -> dict:
        p = self._require_developer()
        uni_name = v.required(name, "University name", "name", 160)
        aname = clean(admin_name)
        auser = clean(admin_username)
        apass = clean(admin_password)
        if any((aname, auser, apass)) and not all((aname, auser, apass)):
            raise ValidationError("أكمل الاسم واسم المستخدم وكلمة المرور لمدير الجامعة، أو اتركها فارغة لتوليد رابط تفعيل.")

        with self.db.session() as s:
            code = _gen_code("UNI")
            uni = University(name=uni_name, invite_code=code, is_active=True)
            s.add(uni)
            s.flush()
            created_uname = ""
            if aname and auser and apass:
                uname = normalise_username(auser)
                security.validate_password_strength(apass)
                if s.scalar(select(User.id).where(User.username == uname)) is not None:
                    raise ConflictError(f"اسم المستخدم ({uname}) مستخدم مسبقاً.", field="admin_username")
                admin_role = s.scalar(select(Role).where(Role.name == ADMIN_ROLE))
                if admin_role is None:
                    raise ConflictError("Administrator role missing.")
                u = User(
                    name=validate_name(aname),
                    username=uname,
                    password_hash=security.hash_password(apass),
                    role_id=admin_role.id,
                    university_id=uni.id,
                    college_id=None,
                    is_active=True,
                )
                s.add(u)
                uni.activated_at = datetime.now()
                created_uname = uname
            s.flush()
            self.audit(s, "platform.university_created", principal=p, entity_type="university", entity_id=uni.id,
                       details={"name": uni_name})
            return {
                "id": uni.id, "name": uni.name, "invite_code": uni.invite_code,
                "is_active": uni.is_active, "activated_at": uni.activated_at,
                "admin_username": created_uname,
            }

    def set_university_active(self, university_id: int, active: bool) -> dict:
        p = self._require_developer()
        with self.db.session() as s:
            uni = s.get(University, university_id)
            if uni is None:
                raise NotFoundError("University not found.")
            uni.is_active = bool(active)
            if not uni.is_active:
                u_ids = list(s.scalars(select(User.id).where(User.university_id == university_id)))
                if u_ids:
                    s.execute(delete(UserSession).where(UserSession.user_id.in_(u_ids)))
            self.audit(s, "platform.university_status", principal=p, entity_type="university", entity_id=uni.id,
                       details={"is_active": uni.is_active})
            res = {"id": uni.id, "is_active": uni.is_active}
        self.ctx.auth.invalidate_cache()
        return res

    def update_university(self, university_id: int, *, name: str = "", admin_name: str = "",
                          admin_username: str = "", new_password: str = "") -> dict:
        p = self._require_developer()
        uni_name = clean(name)
        aname = clean(admin_name)
        auser = clean(admin_username)
        apass = clean(new_password)
        if apass:
            security.validate_password_strength(apass)
        with self.db.session() as s:
            uni = s.get(University, university_id)
            if uni is None:
                raise NotFoundError("University not found.")
            if uni_name:
                uni.name = v.required(uni_name, "University name", "name", 160)
            admin_user = s.scalar(
                select(User).join(Role)
                .where(User.university_id == university_id, User.college_id.is_(None), Role.name == ADMIN_ROLE)
                .order_by(User.id.asc()).limit(1)
            )
            if admin_user is not None:
                if aname:
                    admin_user.name = validate_name(aname)
                if auser:
                    uname = normalise_username(auser)
                    if s.scalar(select(User.id).where(User.username == uname, User.id != admin_user.id)) is not None:
                        raise ConflictError(f"اسم المستخدم ({uname}) مستخدم مسبقاً.", field="admin_username")
                    admin_user.username = uname
                if apass:
                    admin_user.password_hash = security.hash_password(apass)
                    admin_user.password_changed_at = datetime.now()
                    admin_user.failed_attempts = 0
                    admin_user.locked_until = None
                    s.execute(delete(UserSession).where(UserSession.user_id == admin_user.id))
            self.audit(s, "platform.university_updated", principal=p, entity_type="university", entity_id=uni.id,
                       details={"name": uni.name, "password_reset": bool(apass)})
            res = {"id": uni.id, "name": uni.name, "admin_username": admin_user.username if admin_user else ""}
        self.ctx.auth.invalidate_cache()
        return res

    def regenerate_university_code(self, university_id: int) -> dict:
        p = self._require_developer()
        with self.db.session() as s:
            uni = s.get(University, university_id)
            if uni is None:
                raise NotFoundError("University not found.")
            uni.invite_code = _gen_code("UNI")
            self.audit(s, "platform.university_code_reset", principal=p, entity_type="university", entity_id=uni.id)
            return {"id": uni.id, "invite_code": uni.invite_code}

    @staticmethod
    def _cascade_delete_colleges(s, college_ids: list[int]) -> None:
        if not college_ids:
            return
        dept_ids = list(s.scalars(select(Department.id).where(Department.college_id.in_(college_ids))))
        subj_ids = list(s.scalars(select(Subject.id).where(Subject.college_id.in_(college_ids))))
        sec_ids = list(s.scalars(select(Section.id).where(Section.department_id.in_(dept_ids)))) if dept_ids else []

        lec_conds = []
        if sec_ids:
            lec_conds.append(Lecture.section_id.in_(sec_ids))
        if subj_ids:
            lec_conds.append(Lecture.subject_id.in_(subj_ids))
        lec_ids = list(s.scalars(select(Lecture.id).where(or_(*lec_conds)))) if lec_conds else []

        stu_conds = []
        if dept_ids:
            stu_conds.append(Student.department_id.in_(dept_ids))
        if sec_ids:
            stu_conds.append(Student.section_id.in_(sec_ids))
        stu_ids = list(s.scalars(select(Student.id).where(or_(*stu_conds)))) if stu_conds else []

        att_conds = []
        if lec_ids:
            att_conds.append(Attendance.lecture_id.in_(lec_ids))
        if stu_ids:
            att_conds.append(Attendance.student_id.in_(stu_ids))
        if att_conds:
            s.execute(delete(Attendance).where(or_(*att_conds)))
        if lec_ids:
            s.execute(delete(Lecture).where(Lecture.id.in_(lec_ids)))
        if sec_ids:
            s.execute(delete(section_subjects).where(section_subjects.c.section_id.in_(sec_ids)))
        if subj_ids:
            s.execute(delete(section_subjects).where(section_subjects.c.subject_id.in_(subj_ids)))
        if dept_ids:
            s.execute(delete(DepartmentMaterial).where(DepartmentMaterial.department_id.in_(dept_ids)))
        stu_unames = [
            n.strip().lower()
            for n in (s.scalars(select(Student.student_number).where(Student.id.in_(stu_ids))) if stu_ids else [])
            if n
        ]
        if stu_ids:
            s.execute(delete(Student).where(Student.id.in_(stu_ids)))
        if sec_ids:
            s.execute(delete(Section).where(Section.id.in_(sec_ids)))
        if subj_ids:
            s.execute(delete(Subject).where(Subject.id.in_(subj_ids)))
        if dept_ids:
            s.execute(delete(Department).where(Department.id.in_(dept_ids)))

        stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
        user_conds = [User.college_id.in_(college_ids)]
        if stu_unames and stu_role_id is not None:
            user_conds.append(and_(
                User.role_id == stu_role_id,
                func.lower(User.username).in_(stu_unames),
                or_(User.college_id.in_(college_ids), User.college_id.is_(None)),
            ))
        user_ids = list(s.scalars(select(User.id).where(or_(*user_conds))))
        if user_ids:
            s.execute(delete(UserSession).where(UserSession.user_id.in_(user_ids)))
            s.execute(delete(TelegramLink).where(TelegramLink.user_id.in_(user_ids)))
            s.execute(delete(User).where(User.id.in_(user_ids)))
        for cid in college_ids:
            s.execute(delete(Setting).where(Setting.key.like(f"col:{cid}:%")))
        s.execute(delete(College).where(College.id.in_(college_ids)))

    def delete_university(self, university_id: int) -> None:
        p = self._require_developer()
        with self.db.session() as s:
            uni = s.get(University, university_id)
            if uni is None:
                raise NotFoundError("University not found.")
            name = uni.name
            col_ids = list(s.scalars(select(College.id).where(College.university_id == university_id)))
            self._cascade_delete_colleges(s, col_ids)
            uni_user_ids = list(s.scalars(select(User.id).where(User.university_id == university_id)))
            if uni_user_ids:
                s.execute(delete(UserSession).where(UserSession.user_id.in_(uni_user_ids)))
                s.execute(delete(TelegramLink).where(TelegramLink.user_id.in_(uni_user_ids)))
                s.execute(delete(User).where(User.id.in_(uni_user_ids)))
            s.execute(delete(Setting).where(Setting.key.like(f"uni:{university_id}:%")))
            s.execute(delete(University).where(University.id == university_id))
            self.audit(s, "platform.university_deleted", principal=p, entity_type="university", entity_id=university_id,
                       details={"name": name})
        self.ctx.settings.invalidate()
        self.ctx.auth.invalidate_cache()

    # ---- University Admin: Colleges ------------------------------------
    def _resolve_university_id(self, p, university_id: int | None = None) -> int:
        if p.is_university_admin and p.university_id is not None:
            return p.university_id
        if p.is_platform_developer and university_id:
            return university_id
        raise PermissionDeniedError("university_admin_only")

    def list_colleges(self, university_id: int | None = None) -> list[dict]:
        p = self.principal()
        if p.is_platform_developer:
            uid = university_id
        else:
            uid = self._resolve_university_id(p, university_id)
        with self.db.session() as s:
            stmt = select(College).order_by(College.id.desc())
            if uid is not None:
                stmt = stmt.where(College.university_id == uid)
            cols = list(s.scalars(stmt))
            dept_counts = dict(s.execute(select(Department.college_id, func.count(Department.id))
                                         .where(Department.college_id.is_not(None))
                                         .group_by(Department.college_id)).all())
            st_counts = dict(s.execute(
                select(Department.college_id, func.count(Student.id))
                .join(Student, Student.department_id == Department.id)
                .where(Department.college_id.is_not(None))
                .group_by(Department.college_id)
            ).all())
            usr_counts = dict(s.execute(
                select(User.college_id, func.count(User.id))
                .where(User.college_id.is_not(None))
                .group_by(User.college_id)
            ).all())
            admins: dict[int, tuple[str, str]] = {}
            for u in s.scalars(
                select(User).join(Role)
                .where(User.college_id.is_not(None), Role.name == ADMIN_ROLE)
                .order_by(User.id.asc())
            ):
                if u.college_id and u.college_id not in admins:
                    admins[u.college_id] = (u.username, u.name)
            return [{
                "id": c.id,
                "university_id": c.university_id,
                "university_name": self._effective_uni_name(c),
                "name": c.name,
                "invite_code": c.invite_code,
                "is_active": c.is_active,
                "activated_at": c.activated_at,
                "departments": int(dept_counts.get(c.id, 0)),
                "students": int(st_counts.get(c.id, 0)),
                "users": int(usr_counts.get(c.id, 0)),
                "admin_username": admins.get(c.id, ("", ""))[0],
                "admin_name": admins.get(c.id, ("", ""))[1],
                "created_at": c.created_at,
            } for c in cols]

    def university_details(self, university_id: int) -> dict:
        self._require_developer()
        with self.db.session() as s:
            uni = s.get(University, university_id)
            if uni is None:
                raise NotFoundError("University not found.")
            admin_user = s.scalar(
                select(User).join(Role)
                .where(User.university_id == university_id, User.college_id.is_(None), Role.name == ADMIN_ROLE)
                .order_by(User.id.asc()).limit(1)
            )
            cols = self.list_colleges(university_id)
            uni_users = int(s.scalar(
                select(func.count(User.id)).where(User.university_id == university_id)
            ) or 0)
            return {
                "university": {
                    "id": uni.id,
                    "name": uni.name,
                    "is_active": uni.is_active,
                    "admin_name": admin_user.name if admin_user else "",
                    "admin_username": admin_user.username if admin_user else "",
                    "users": uni_users,
                    "colleges": len(cols),
                    "created_at": uni.created_at,
                },
                "colleges": cols,
            }

    def college_details(self, college_id: int) -> dict:
        p = self.principal()
        with self.db.session() as s:
            col = s.get(College, college_id)
            if col is None:
                raise NotFoundError("College not found.")
            if not p.is_platform_developer:
                if not (p.is_university_admin and p.university_id == col.university_id):
                    raise PermissionDeniedError("college_details_forbidden")
            admin_user = s.scalar(
                select(User).join(Role)
                .where(User.college_id == college_id, Role.name == ADMIN_ROLE)
                .order_by(User.id.asc()).limit(1)
            )
            depts = list(s.scalars(
                select(Department).where(Department.college_id == college_id).order_by(Department.name.asc())
            ))
            dept_ids = [d.id for d in depts]
            secs = list(s.scalars(
                select(Section).where(Section.department_id.in_(dept_ids)).order_by(Section.name.asc())
            )) if dept_ids else []
            sec_ids = [sc.id for sc in secs]

            sec_stu_counts = dict(s.execute(
                select(Student.section_id, func.count(Student.id))
                .where(Student.section_id.in_(sec_ids))
                .group_by(Student.section_id)
            ).all()) if sec_ids else {}

            secs_by_dept: dict[int, list[dict]] = {}
            for sc in secs:
                secs_by_dept.setdefault(sc.department_id, []).append({
                    "id": sc.id,
                    "name": sc.name,
                    "stage": sc.stage or "",
                    "students": int(sec_stu_counts.get(sc.id, 0)),
                })

            depts_out = [{
                "id": d.id,
                "name": d.name,
                "section_count": len(secs_by_dept.get(d.id, [])),
                "student_count": sum(x["students"] for x in secs_by_dept.get(d.id, [])),
                "sections": secs_by_dept.get(d.id, []),
            } for d in depts]

            users_rows = list(s.scalars(
                select(User).join(Role)
                .where(User.college_id == college_id, Role.name != "Student")
                .order_by(User.id.asc())
            ))
            users_out = [{
                "id": u.id,
                "name": u.name,
                "username": u.username,
                "role": u.role.name if u.role else "",
                "is_active": u.is_active,
                "created_at": u.created_at,
            } for u in users_rows]

            stu_rows = list(s.scalars(
                select(Student)
                .where(or_(Student.department_id.in_(dept_ids), Student.section_id.in_(sec_ids)))
                .order_by(Student.id.desc())
            )) if (dept_ids or sec_ids) else []
            dept_map = {d.id: d.name for d in depts}
            sec_map = {sc.id: sc for sc in secs}
            students_out = [{
                "id": st.id,
                "student_number": st.student_number,
                "full_name": st.full_name,
                "department": dept_map.get(st.department_id, ""),
                "section": sec_map[st.section_id].name if st.section_id in sec_map else "",
                "stage": sec_map[st.section_id].stage if st.section_id in sec_map else "",
                "status": st.status,
            } for st in stu_rows]

            subj_ids = list(s.scalars(select(Subject.id).where(Subject.college_id == college_id)))
            lec_conds = []
            if sec_ids:
                lec_conds.append(Lecture.section_id.in_(sec_ids))
            if subj_ids:
                lec_conds.append(Lecture.subject_id.in_(subj_ids))
            total_lectures = int(s.scalar(
                select(func.count(Lecture.id)).where(or_(*lec_conds))
            ) or 0) if lec_conds else 0
            lec_rows = list(s.scalars(
                select(Lecture).where(or_(*lec_conds)).order_by(Lecture.date.desc(), Lecture.id.desc()).limit(25)
            )) if lec_conds else []
            lec_ids = [l.id for l in lec_rows]
            att_counts = dict(s.execute(
                select(Attendance.lecture_id, func.count(Attendance.id))
                .where(Attendance.lecture_id.in_(lec_ids), Attendance.status.in_(AttendanceStatus.ATTENDED))
                .group_by(Attendance.lecture_id)
            ).all()) if lec_ids else {}
            lectures_out = [{
                "id": l.id,
                "date": l.date.isoformat() if l.date else "",
                "start_time": l.start_time.strftime("%H:%M") if l.start_time else "",
                "subject": l.subject.name if l.subject else "",
                "subject_code": l.subject.code if l.subject else "",
                "section": sec_map[l.section_id].name if l.section_id in sec_map else "",
                "instructor": l.instructor_name or (l.subject.instructor_name if l.subject else ""),
                "status": l.status,
                "attended": int(att_counts.get(l.id, 0)),
            } for l in lec_rows]

            total_materials = int(s.scalar(
                select(func.count(DepartmentMaterial.id)).where(DepartmentMaterial.department_id.in_(dept_ids))
            ) or 0) if dept_ids else 0
            mat_rows = list(s.scalars(
                select(DepartmentMaterial).where(DepartmentMaterial.department_id.in_(dept_ids))
                .order_by(DepartmentMaterial.id.desc()).limit(25)
            )) if dept_ids else []
            materials_out = [{
                "id": m.id,
                "title": m.title,
                "filename": m.filename,
                "department": dept_map.get(m.department_id, ""),
                "created_at": m.created_at,
            } for m in mat_rows]

            return {
                "college": {
                    "id": col.id,
                    "name": col.name,
                    "university_id": col.university_id,
                    "university_name": self._effective_uni_name(col),
                    "is_active": col.is_active,
                    "admin_name": admin_user.name if admin_user else "",
                    "admin_username": admin_user.username if admin_user else "",
                    "created_at": col.created_at,
                },
                "counts": {
                    "departments": len(depts_out),
                    "sections": len(secs),
                    "subjects": len(subj_ids),
                    "users": len(users_out),
                    "students": len(students_out),
                    "lectures": total_lectures,
                    "materials": total_materials,
                },
                "departments": depts_out,
                "users": users_out,
                "students": students_out,
                "lectures": lectures_out,
                "materials": materials_out,
            }

    def create_college(self, name: str = "", *, university_id: int | None = None,
                       admin_name: str = "", admin_username: str = "", admin_password: str = "") -> dict:
        p = self.principal()
        uid: int | None
        if p.is_platform_developer:
            uid = university_id
        else:
            uid = self._resolve_university_id(p, university_id)
        aname = clean(admin_name)
        auser = clean(admin_username)
        apass = clean(admin_password)
        explicit_name = clean(name)
        col_name = v.required(explicit_name or aname, "College name", "name", 160)
        if any((aname, auser, apass)) and not all((aname, auser, apass)):
            raise ValidationError("أكمل الاسم واسم المستخدم وكلمة المرور للمسؤول، أو اتركها فارغة لتوليد رابط تفعيل.")

        with self.db.session() as s:
            if uid is None:
                uni = self._default_university(s)
                uid = uni.id
            else:
                uni = s.get(University, uid)
                if uni is None:
                    raise NotFoundError("University not found.")
            col = College(university_id=uid, name=col_name, invite_code=_gen_code("COL"), is_active=True)
            s.add(col)
            s.flush()
            if explicit_name:
                s.add(Setting(key=f"col:{col.id}:college_name", value=json.dumps(col_name)))
            created_uname = ""
            if aname and auser and apass:
                uname = normalise_username(auser)
                security.validate_password_strength(apass)
                if s.scalar(select(User.id).where(User.username == uname)) is not None:
                    raise ConflictError(f"اسم المستخدم ({uname}) مستخدم مسبقاً.", field="admin_username")
                admin_role = s.scalar(select(Role).where(Role.name == ADMIN_ROLE))
                if admin_role is None:
                    raise ConflictError("Administrator role missing.")
                u = User(
                    name=validate_name(aname),
                    username=uname,
                    password_hash=security.hash_password(apass),
                    role_id=admin_role.id,
                    university_id=uid,
                    college_id=col.id,
                    is_active=True,
                )
                s.add(u)
                col.activated_at = datetime.now()
                created_uname = uname
            s.flush()
            self.audit(s, "platform.college_created", principal=p, entity_type="college", entity_id=col.id,
                       details={"name": col_name, "university_id": uid})
            res = {
                "id": col.id, "university_id": uid, "name": col.name,
                "invite_code": col.invite_code, "is_active": col.is_active,
                "activated_at": col.activated_at, "admin_username": created_uname,
            }
        self.ctx.settings.invalidate()
        return res

    def _authorized_college(self, s, p, college_id: int) -> College:
        col = s.get(College, college_id)
        if col is None:
            raise NotFoundError("College not found.")
        if not p.is_platform_developer:
            if not (p.is_university_admin and p.university_id == col.university_id):
                raise PermissionDeniedError("university_admin_only")
        return col

    def set_college_active(self, college_id: int, active: bool) -> dict:
        p = self.principal()
        with self.db.session() as s:
            col = self._authorized_college(s, p, college_id)
            col.is_active = bool(active)
            if not col.is_active:
                u_ids = list(s.scalars(select(User.id).where(User.college_id == college_id)))
                if u_ids:
                    s.execute(delete(UserSession).where(UserSession.user_id.in_(u_ids)))
            self.audit(s, "platform.college_status", principal=p, entity_type="college", entity_id=col.id,
                       details={"is_active": col.is_active})
            res = {"id": col.id, "is_active": col.is_active}
        self.ctx.auth.invalidate_cache()
        return res

    def update_college(self, college_id: int, *, name: str = "", admin_name: str = "",
                       admin_username: str = "", new_password: str = "") -> dict:
        p = self.principal()
        col_name = clean(name)
        aname = clean(admin_name)
        auser = clean(admin_username)
        apass = clean(new_password)
        if apass:
            security.validate_password_strength(apass)
        with self.db.session() as s:
            col = self._authorized_college(s, p, college_id)
            if col_name:
                col.name = v.required(col_name, "College name", "name", 160)
                ck = f"col:{col.id}:college_name"
                srow = s.get(Setting, ck)
                if srow is None:
                    s.add(Setting(key=ck, value=json.dumps(col.name)))
                else:
                    srow.value = json.dumps(col.name)
            admin_user = s.scalar(
                select(User).join(Role)
                .where(User.college_id == college_id, Role.name == ADMIN_ROLE)
                .order_by(User.id.asc()).limit(1)
            )
            if admin_user is not None:
                if aname:
                    admin_user.name = validate_name(aname)
                if auser:
                    uname = normalise_username(auser)
                    if s.scalar(select(User.id).where(User.username == uname, User.id != admin_user.id)) is not None:
                        raise ConflictError(f"اسم المستخدم ({uname}) مستخدم مسبقاً.", field="admin_username")
                    admin_user.username = uname
                if apass:
                    admin_user.password_hash = security.hash_password(apass)
                    admin_user.password_changed_at = datetime.now()
                    admin_user.failed_attempts = 0
                    admin_user.locked_until = None
                    s.execute(delete(UserSession).where(UserSession.user_id == admin_user.id))
            self.audit(s, "platform.college_updated", principal=p, entity_type="college", entity_id=col.id,
                       details={"name": col.name, "password_reset": bool(apass)})
            res = {"id": col.id, "name": col.name, "admin_username": admin_user.username if admin_user else ""}
        self.ctx.settings.invalidate()
        self.ctx.auth.invalidate_cache()
        return res

    def delete_college(self, college_id: int) -> None:
        p = self.principal()
        with self.db.session() as s:
            col = self._authorized_college(s, p, college_id)
            name = col.name
            self._cascade_delete_colleges(s, [college_id])
            self.audit(s, "platform.college_deleted", principal=p, entity_type="college", entity_id=college_id,
                       details={"name": name})
        self.ctx.settings.invalidate()
        self.ctx.auth.invalidate_cache()

    # ---- Public Activation Link / Code ---------------------------------
    def inspect_invite(self, code: str) -> dict:
        raw = clean(code).upper()
        if not raw:
            raise ValidationError("أدخل كود التفعيل.", field="invite_code")
        with self.db.session() as s:
            uni = s.scalar(select(University).where(University.invite_code == raw))
            if uni is not None:
                has_admin = s.scalar(
                    select(func.count(User.id)).where(User.university_id == uni.id, User.college_id.is_(None))
                ) > 0
                return {
                    "type": "university", "name": uni.name, "university_name": uni.name,
                    "is_active": uni.is_active, "already_activated": has_admin,
                }
            col = s.scalar(select(College).where(College.invite_code == raw))
            if col is not None:
                has_admin = s.scalar(
                    select(func.count(User.id)).where(User.college_id == col.id)
                ) > 0
                return {
                    "type": "college", "name": col.name,
                    "university_name": col.university.name if col.university else "",
                    "is_active": col.is_active and (col.university.is_active if col.university else True),
                    "already_activated": has_admin,
                }
            raise NotFoundError("كود التفعيل غير صحيح أو منتهي.")

    def activate_invite(self, code: str, name: str, username: str, password: str, confirm: str) -> tuple[str, object]:
        raw = clean(code).upper()
        if not raw:
            raise ValidationError("أدخل كود التفعيل.", field="invite_code")
        full_name = validate_name(name)
        uname = normalise_username(username)
        if password != confirm:
            raise ValidationError("كلمتا المرور غير متطابقتين.", field="confirm")
        security.validate_password_strength(password)

        with self.db.session() as s:
            if s.scalar(select(User.id).where(User.username == uname)) is not None:
                raise ConflictError(f"اسم المستخدم ({uname}) مستخدم مسبقاً.", field="username")
            admin_role = s.scalar(select(Role).where(Role.name == ADMIN_ROLE))
            if admin_role is None:
                raise ConflictError("Administrator role missing.")

            uni = s.scalar(select(University).where(University.invite_code == raw))
            if uni is not None:
                if not uni.is_active:
                    raise PermissionDeniedError("تم إيقاف هذه الجامعة.")
                exists = s.scalar(select(func.count(User.id)).where(User.university_id == uni.id, User.college_id.is_(None)))
                if exists:
                    raise ConflictError("تم تفعيل حساب هذه الجامعة مسبقاً. سجّل الدخول بحسابك.")
                user = User(
                    name=full_name, username=uname, password_hash=security.hash_password(password),
                    role_id=admin_role.id, university_id=uni.id, college_id=None, is_active=True,
                )
                uni.activated_at = datetime.now()
                s.add(user)
                s.flush()
                self.audit(s, "platform.university_activated", actor=uname, entity_type="university", entity_id=uni.id)
            else:
                col = s.scalar(select(College).where(College.invite_code == raw))
                if col is None:
                    raise NotFoundError("كود التفعيل غير صحيح.")
                if not col.is_active or (col.university and not col.university.is_active):
                    raise PermissionDeniedError("تم إيقاف هذه الكلية أو الجامعة.")
                exists = s.scalar(select(func.count(User.id)).where(User.college_id == col.id))
                if exists:
                    raise ConflictError("تم تفعيل حساب هذه الكلية مسبقاً. سجّل الدخول بحسابك.")
                user = User(
                    name=full_name, username=uname, password_hash=security.hash_password(password),
                    role_id=admin_role.id, university_id=col.university_id, college_id=col.id, is_active=True,
                )
                col.activated_at = datetime.now()
                s.add(user)
                s.flush()
                self.audit(s, "platform.college_activated", actor=uname, entity_type="college", entity_id=col.id)

        return self.ctx.auth.issue_token_login(uname, password, client="web")
