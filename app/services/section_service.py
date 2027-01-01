"""Departments and sections."""
from __future__ import annotations

from sqlalchemy import delete, func, or_, select, update

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError
from app.core.permissions import P
from app.models import (
    Attendance, Department, DepartmentMaterial, Exam, Lecture, Role, Section, Student, Subject,
    TelegramLink, User, UserSession, section_subjects,
)
from app.services import scope
from app.services.base import BaseService, clean
from app.utils import validators as v


def section_label(sec: Section) -> str:
    return f"{sec.name} — {sec.department.name}" if sec.department else sec.name


class SectionService(BaseService):
    VIEW = (P.MANAGE_SECTIONS, P.VIEW_DEPARTMENT_DATA, P.MANAGE_STUDENTS, P.VIEW_STUDENTS, P.MANAGE_SUBJECTS,
            P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES, P.VIEW_ASSIGNED_SUBJECTS, P.RECORD_ATTENDANCE,
            P.VIEW_ATTENDANCE, P.VIEW_REPORTS)

    # ---- departments ----------------------------------------------------
    def list_departments(self) -> list[dict]:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            sec_counts = dict(s.execute(select(Section.department_id, func.count(Section.id))
                                        .group_by(Section.department_id)).all())
            st_counts = dict(s.execute(select(Student.department_id, func.count(Student.id))
                                       .group_by(Student.department_id)).all())
            q = select(Department).where(scope.department_filter(s, p)).order_by(Department.name)
            return [{
                "id": d.id, "name": d.name, "code": d.code,
                "sections": int(sec_counts.get(d.id, 0)),
                "students": int(st_counts.get(d.id, 0)),
            } for d in s.scalars(q)]

    def create_department(self, name: str) -> dict:
        p = self.authorize(P.MANAGE_SECTIONS)
        name = v.required(name, "Department name", "name", 120)
        with self.db.session() as s:
            if s.scalar(select(Department.id).where(scope.department_filter(s, p), func.lower(Department.name) == name.lower())) is not None:
                raise ConflictError("This department already exists.", field="name")
            dept = Department(name=name, college_id=p.college_id)
            s.add(dept)
            s.flush()
            self.audit(s, "department.created", principal=p, entity_type="department", entity_id=dept.id,
                       details={"name": name})
            return {"id": dept.id, "name": dept.name, "code": dept.code, "sections": 0, "students": 0}

    def delete_department(self, department_id: int, *, force: bool = False) -> None:
        p = self.authorize(P.MANAGE_SECTIONS)
        with self.db.session() as s:
            dept = s.scalar(select(Department).where(Department.id == department_id, scope.department_filter(s, p)))
            if dept is None:
                raise NotFoundError("Department not found.")
            sec_ids = list(s.scalars(select(Section.id).where(Section.department_id == department_id)))
            if sec_ids and not force:
                raise ConflictError("This department has sections. Delete its sections first.")
            name = dept.name
            if force:
                lec_ids = list(s.scalars(select(Lecture.id).where(Lecture.section_id.in_(sec_ids)))) if sec_ids else []
                stu_conds = [Student.department_id == department_id]
                if sec_ids:
                    stu_conds.append(Student.section_id.in_(sec_ids))
                stu_ids = list(s.scalars(select(Student.id).where(or_(*stu_conds))))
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
                s.execute(delete(DepartmentMaterial).where(DepartmentMaterial.department_id == department_id))
                exam_conds = [Exam.department_id == department_id]
                if sec_ids:
                    exam_conds.append(Exam.section_id.in_(sec_ids))
                s.execute(delete(Exam).where(or_(*exam_conds)))
                stu_unames = [
                    n.strip().lower()
                    for n in (s.scalars(select(Student.student_number).where(Student.id.in_(stu_ids))) if stu_ids else [])
                    if n
                ]
                if stu_ids:
                    from app.models import Notification, NotificationRead, PushSubscription, Setting
                    s.execute(delete(PushSubscription).where(PushSubscription.student_id.in_(stu_ids)))
                    s.execute(delete(Notification).where(Notification.target_student_id.in_(stu_ids)))
                    s.execute(delete(Student).where(Student.id.in_(stu_ids)))
                if sec_ids:
                    from app.models import Notification, PushSubscription
                    s.execute(delete(PushSubscription).where(PushSubscription.section_id.in_(sec_ids)))
                    s.execute(delete(Notification).where(Notification.target_section_id.in_(sec_ids)))
                    s.execute(delete(Section).where(Section.id.in_(sec_ids)))
                from app.models import Notification, PushSubscription, Setting
                s.execute(delete(PushSubscription).where(PushSubscription.department_id == department_id))
                s.execute(delete(Notification).where(Notification.target_department_id == department_id))
                for _pref in (f"sched:d:{department_id}:%", f"sched_img:d:{department_id}:%", f"sched_imgm:d:{department_id}:%"):
                    s.execute(delete(Setting).where(Setting.key.like(_pref)))
                stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
                if stu_unames and stu_role_id is not None:
                    u_q = select(User.id).where(User.role_id == stu_role_id, func.lower(User.username).in_(stu_unames))
                    if p.college_id is not None:
                        u_q = u_q.where(User.college_id == p.college_id)
                    u_ids = list(s.scalars(u_q))
                    if u_ids:
                        from app.models import NotificationRead, PushSubscription
                        s.execute(delete(UserSession).where(UserSession.user_id.in_(u_ids)))
                        s.execute(delete(TelegramLink).where(TelegramLink.user_id.in_(u_ids)))
                        s.execute(delete(NotificationRead).where(NotificationRead.user_id.in_(u_ids)))
                        s.execute(delete(PushSubscription).where(PushSubscription.user_id.in_(u_ids)))
                        s.execute(delete(User).where(User.id.in_(u_ids)))
            s.delete(dept)
            self.audit(s, "department.deleted", principal=p, entity_type="department", entity_id=department_id,
                       details={"name": name, "force": force})
        if force:
            self.ctx.auth.invalidate_cache()

    @staticmethod
    def resolve_department(s, name: str | None, *, college_id: int | None = None) -> Department | None:
        """Find a department by name (case-insensitive) within the college or create it."""
        name = clean(name)
        if not name:
            return None
        col_pred = Department.college_id == college_id if college_id is not None else Department.college_id.is_(None)
        dept = s.scalar(select(Department).where(col_pred, func.lower(Department.name) == name.lower()))
        if dept is None:
            dept = Department(name=name[:120], college_id=college_id)
            s.add(dept)
            s.flush()
        return dept

    # ---- sections ---------------------------------------------------------
    def list_sections(self, search: str = "", department_id: int | None = None) -> list[dict]:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            q = select(Section).join(Department).order_by(Department.name, Section.name)
            allowed = scope.section_ids(s, p)
            if allowed is not None:
                q = q.where(Section.id.in_(allowed or {-1}))
            if search := clean(search):
                q = q.where(Section.name.ilike(f"%{search}%") | Department.name.ilike(f"%{search}%"))
            if department_id:
                q = q.where(Section.department_id == department_id)
            counts = dict(s.execute(select(Student.section_id, func.count(Student.id))
                                    .group_by(Student.section_id)).all())
            return [{
                "id": sec.id, "name": sec.name, "stage": sec.stage or "", "label": section_label(sec),
                "department_id": sec.department_id, "department": sec.department.name,
                "students": counts.get(sec.id, 0),
                "subject_ids": [x.id for x in sec.subjects],
                "subjects": ", ".join(sorted(x.code for x in sec.subjects)) or "—",
            } for sec in s.scalars(q).unique()]

    def save_section(self, section_id: int | None, name: str, department: str, subject_ids: list[int],
                     stage: str = "") -> int:
        p = self.authorize(P.MANAGE_SECTIONS)
        name = v.required(name, "Section name", "name", 64)
        dept_name = v.required(department, "Department", "department", 120)
        stage_val = clean(stage)[:32]
        with self.db.session() as s:
            dept = self.resolve_department(s, dept_name, college_id=p.college_id)
            dup = select(Section.id).where(Section.department_id == dept.id, func.lower(Section.name) == name.lower())
            if section_id:
                dup = dup.where(Section.id != section_id)
            if s.scalar(dup) is not None:
                raise ConflictError("This section already exists in the department.", field="name")
            if section_id:
                sec = s.get(Section, section_id)
                if sec is None:
                    raise NotFoundError("Section not found.")
                if sec.id not in (scope.section_ids(s, p) or set()):
                    raise PermissionDeniedError("You can only edit sections in your own college.")
            else:
                sec = Section()
                s.add(sec)
            sec.name, sec.department_id, sec.stage = name, dept.id, stage_val
            allowed_subs = scope.subject_ids(s, p)
            if allowed_subs is not None:
                safe_sub_ids = [sid for sid in (subject_ids or []) if sid in allowed_subs]
            else:
                safe_sub_ids = subject_ids or []
            sec.subjects = list(s.scalars(select(Subject).where(Subject.id.in_(safe_sub_ids)))) if safe_sub_ids else []
            s.flush()
            # Students follow their section's department (and stage when set).
            vals: dict = {"department_id": dept.id}
            if stage_val:
                vals["stage"] = stage_val
            s.execute(update(Student).where(Student.section_id == sec.id).values(**vals))
            self.audit(s, "section.edited" if section_id else "section.created", principal=p,
                       entity_type="section", entity_id=sec.id, details={"name": name, "department": dept.name, "stage": stage_val})
            return sec.id

    def assign_students(self, section_id: int, student_ids: list[int]) -> int:
        p = self.authorize_any(P.MANAGE_SECTIONS, P.MANAGE_STUDENTS)
        with self.db.session() as s:
            sec = s.get(Section, section_id)
            if sec is None:
                raise NotFoundError("Section not found.")
            if sec.id not in (scope.section_ids(s, p) or set()):
                raise PermissionDeniedError("You can only manage sections in your own college.")
            q = update(Student).where(Student.id.in_(student_ids or [-1]))
            pred = scope.student_filter(s, p)
            if pred is not None:
                q = q.where(pred)
            vals: dict = {"section_id": sec.id, "department_id": sec.department_id}
            if sec.stage:
                vals["stage"] = sec.stage
            result = s.execute(q.values(**vals))
            self.audit(s, "section.students_assigned", principal=p, entity_type="section", entity_id=sec.id,
                       details={"count": result.rowcount})
            return result.rowcount

    def transfer_students(self, to_section_id: int, *, from_section_id: int | None = None,
                          student_ids: list[int] | None = None) -> int:
        """Transfer selected students (or an entire section) to another section with all data preserved."""
        p = self.authorize_any(P.MANAGE_SECTIONS, P.MANAGE_STUDENTS)
        with self.db.session() as s:
            target = s.get(Section, to_section_id)
            if target is None:
                raise NotFoundError("Target section not found.")
            if target.id not in (scope.section_ids(s, p) or set()):
                raise PermissionDeniedError("Target section belongs to another college.")
            q = update(Student)
            pred = scope.student_filter(s, p)
            if pred is not None:
                q = q.where(pred)
            if student_ids:
                q = q.where(Student.id.in_(student_ids))
            elif from_section_id:
                q = q.where(Student.section_id == from_section_id)
            else:
                return 0
            vals: dict = {"section_id": target.id, "department_id": target.department_id}
            if target.stage:
                vals["stage"] = target.stage
            result = s.execute(q.values(**vals))
            self.audit(s, "students.transferred", principal=p, entity_type="section", entity_id=target.id,
                       details={"from_section": from_section_id, "to_section": target.id, "count": result.rowcount})
            return result.rowcount

    def delete_section(self, section_id: int) -> None:
        p = self.authorize(P.MANAGE_SECTIONS)
        with self.db.session() as s:
            sec = s.get(Section, section_id)
            if sec is None:
                raise NotFoundError("Section not found.")
            if sec.id not in (scope.section_ids(s, p) or set()):
                raise PermissionDeniedError("You can only delete sections in your own college.")
            if s.scalar(select(func.count(Lecture.id)).where(Lecture.section_id == section_id)):
                raise ConflictError("This section has lectures. Delete its lectures first.")
            name = section_label(sec)
            from app.models import Notification, PushSubscription, Setting
            s.execute(delete(PushSubscription).where(PushSubscription.section_id == section_id))
            s.execute(delete(Notification).where(Notification.target_section_id == section_id))
            for _k in (f"sched:d:{sec.department_id}:s:{section_id}", f"sched_img:d:{sec.department_id}:s:{section_id}", f"sched_imgm:d:{sec.department_id}:s:{section_id}"):
                _row = s.get(Setting, _k)
                if _row is not None:
                    s.delete(_row)
            s.delete(sec)
            self.audit(s, "section.deleted", principal=p, entity_type="section", entity_id=section_id,
                       details={"name": name})
