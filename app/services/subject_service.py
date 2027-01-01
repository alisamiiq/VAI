"""Subjects (courses)."""
from __future__ import annotations

from sqlalchemy import func, or_, select

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.models import Exam, Lecture, Section, Subject, User
from app.services import scope
from app.services.base import BaseService, clean
from app.utils import validators as v


class SubjectService(BaseService):
    VIEW = (P.MANAGE_SUBJECTS, P.VIEW_ASSIGNED_SUBJECTS, P.VIEW_DEPARTMENT_DATA, P.MANAGE_LECTURES,
            P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE, P.VIEW_REPORTS, P.MANAGE_SECTIONS, P.VIEW_OWN_ATTENDANCE)

    def list_subjects(self, search: str = "") -> list[dict]:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            q = select(Subject).order_by(Subject.code)
            allowed = scope.subject_ids(s, p)
            if allowed is not None:
                q = q.where(Subject.id.in_(allowed or {-1}))
            if search := clean(search):
                like = f"%{search}%"
                q = q.where(or_(Subject.code.ilike(like), Subject.name.ilike(like), Subject.instructor_name.ilike(like)))
            lec_counts = dict(s.execute(select(Lecture.subject_id, func.count(Lecture.id))
                                        .group_by(Lecture.subject_id)).all())
            return [{
                "id": x.id, "code": x.code, "name": x.name, "label": f"{x.code} — {x.name}",
                "instructor": x.instructor_name or "—", "instructor_name": x.instructor_name,
                "instructor_user_id": x.instructor_user_id,
                "section_ids": [sec.id for sec in x.sections],
                "sections": ", ".join(sorted(sec.name for sec in x.sections)) or "—",
                "lectures": lec_counts.get(x.id, 0),
            } for x in s.scalars(q).unique()]

    def save_subject(self, subject_id: int | None, code: str, name: str, instructor_name: str,
                     instructor_user_id: int | None = None, section_ids: list[int] | None = None) -> int:
        p = self.authorize(P.MANAGE_SUBJECTS)
        code = v.required(code, "Subject code", "code", 24).upper()
        name = v.required(name, "Subject name", "name", 160)
        with self.db.session() as s:
            dup = select(Subject.id).where(scope.subject_tenant_filter(s, p), func.upper(Subject.code) == code)
            if subject_id:
                dup = dup.where(Subject.id != subject_id)
            if s.scalar(dup) is not None:
                raise ConflictError(f"Subject code {code} already exists.", field="code")
            instructor = None
            if instructor_user_id:
                instructor = s.scalar(select(User).where(User.id == instructor_user_id, scope.user_tenant_filter(s, p)))
                if instructor is None:
                    raise ValidationError("Selected instructor account does not exist.", field="instructor_user_id")
            if subject_id:
                subj = s.scalar(select(Subject).where(Subject.id == subject_id, scope.subject_tenant_filter(s, p)))
                if subj is None:
                    raise NotFoundError("Subject not found.")
                if p.is_instructor_scoped and subj.instructor_user_id != p.user_id:
                    raise PermissionDeniedError("You can only edit your own subjects.")
            else:
                subj = Subject(college_id=p.college_id)
                s.add(subj)
            subj.code, subj.name = code, name
            allowed_secs = scope.section_ids(s, p)
            if p.is_instructor_scoped:
                subj.instructor_user_id = p.user_id
                subj.instructor_name = clean(instructor_name) or p.name
            else:
                subj.instructor_user_id = instructor.id if instructor else None
                subj.instructor_name = clean(instructor_name) or (instructor.name if instructor else "")
            if allowed_secs is not None:
                safe_sec_ids = [sid for sid in (section_ids or []) if sid in allowed_secs]
            else:
                safe_sec_ids = section_ids or []
            subj.sections = list(s.scalars(select(Section).where(Section.id.in_(safe_sec_ids)))) if safe_sec_ids else []
            s.flush()
            self.audit(s, "subject.edited" if subject_id else "subject.created", principal=p,
                       entity_type="subject", entity_id=subj.id, details={"code": code})
            return subj.id

    def delete_subject(self, subject_id: int) -> None:
        p = self.authorize(P.MANAGE_SUBJECTS)
        with self.db.session() as s:
            subj = s.scalar(select(Subject).where(Subject.id == subject_id, scope.subject_tenant_filter(s, p)))
            if subj is None:
                raise NotFoundError("Subject not found.")
            if p.is_instructor_scoped and subj.instructor_user_id != p.user_id:
                raise PermissionDeniedError("You can only delete your own subjects.")
            if s.scalar(select(func.count(Lecture.id)).where(Lecture.subject_id == subject_id)):
                raise ConflictError("This subject has lectures. Delete its lectures first.")
            if s.scalar(select(func.count(Exam.id)).where(Exam.subject_id == subject_id)):
                raise ConflictError("هذه المادة مرتبطة بامتحانات. احذف امتحاناتها أولاً.")
            code = subj.code
            s.delete(subj)
            self.audit(s, "subject.deleted", principal=p, entity_type="subject", entity_id=subject_id,
                       details={"code": code})
