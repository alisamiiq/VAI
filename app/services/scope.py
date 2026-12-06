"""Row-level data scoping derived from the principal's permissions.

* Global scope (admins, supervisors, heads of department): everything.
* Instructor scope: subjects assigned to the account, their sections, and
  lectures taught by the account.
* Student scope: the student record whose Student ID equals the username.

Each helper returns ``None`` for "no restriction" or a set of allowed ids.
"""
from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.core.permissions import Principal
from app.models import AuditLog, Lecture, Student, Subject, section_subjects


def own_student(s: Session, p: Principal) -> Student | None:
    return s.scalar(select(Student).where(func.lower(Student.student_number) == p.username.lower()))


def subject_ids(s: Session, p: Principal) -> set[int] | None:
    if p.has_global_scope:
        return None
    if p.is_instructor_scoped:
        ids = set(s.scalars(select(Subject.id).where(Subject.instructor_user_id == p.user_id)))
        ids |= set(s.scalars(select(Lecture.subject_id).where(Lecture.instructor_user_id == p.user_id)))
        return ids
    if p.is_student_scoped:
        st = own_student(s, p)
        if st is None or st.section_id is None:
            return set()
        return set(s.scalars(select(section_subjects.c.subject_id)
                             .where(section_subjects.c.section_id == st.section_id)))
    return set()


def section_ids(s: Session, p: Principal) -> set[int] | None:
    if p.has_global_scope:
        return None
    if p.is_instructor_scoped:
        subs = subject_ids(s, p) or set()
        ids = set(s.scalars(select(section_subjects.c.section_id).where(section_subjects.c.section_id.is_not(None),
                                                                       section_subjects.c.subject_id.in_(subs)))) if subs else set()
        ids |= set(s.scalars(select(Lecture.section_id).where(Lecture.instructor_user_id == p.user_id)))
        created = {
            int(x) for x in s.scalars(
                select(AuditLog.entity_id).where(
                    AuditLog.actor == p.username,
                    AuditLog.entity_type == "section",
                    AuditLog.action == "section.created",
                    AuditLog.entity_id.is_not(None),
                )
            ) if str(x).isdigit()
        }
        ids |= created
        return ids
    if p.is_student_scoped:
        st = own_student(s, p)
        return {st.section_id} if st and st.section_id else set()
    return set()


def lecture_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Lecture`` rows, or ``None``."""
    if p.has_global_scope:
        return None
    if p.is_instructor_scoped:
        subs = subject_ids(s, p) or {-1}
        return or_(Lecture.subject_id.in_(subs), Lecture.instructor_user_id == p.user_id)
    secs = section_ids(s, p) or {-1}
    return Lecture.section_id.in_(secs)


def student_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Student`` rows, or ``None``."""
    if p.has_global_scope:
        return None
    if p.is_student_scoped:
        st = own_student(s, p)
        return Student.id == (st.id if st else -1)
    secs = section_ids(s, p) or {-1}
    if p.is_instructor_scoped:
        created = {
            int(x) for x in s.scalars(
                select(AuditLog.entity_id).where(
                    AuditLog.actor == p.username,
                    AuditLog.entity_type == "student",
                    AuditLog.action == "student.created",
                    AuditLog.entity_id.is_not(None),
                )
            ) if str(x).isdigit()
        }
        if created:
            return or_(Student.section_id.in_(secs), Student.id.in_(created))
    return Student.section_id.in_(secs)


def can_access_lecture(s: Session, p: Principal, lecture: Lecture) -> bool:
    if p.has_global_scope:
        return True
    if p.is_instructor_scoped:
        return lecture.instructor_user_id == p.user_id or lecture.subject_id in (subject_ids(s, p) or set())
    return lecture.section_id in (section_ids(s, p) or set())
