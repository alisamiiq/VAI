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
from app.models import College, Department, Lecture, Section, Student, Subject, University, User, section_subjects


def tenant_institution_names(s: Session, p: Principal, settings) -> tuple[str, str]:
    """Return authoritative (university_name, college_name) for the caller's tenant."""
    if p.college_id is not None:
        col = s.get(College, p.college_id)
        if col is not None:
            custom_uni = settings.raw_college_value(p.college_id, "university_name")
            if custom_uni is not None:
                uni_name = str(custom_uni)
            elif col.university and col.university.invite_code != "VAI-SYSTEM-DEFAULT":
                uni_name = col.university.name
            else:
                uni_name = ""
            return uni_name, col.name
    if p.university_id is not None:
        uni = s.get(University, p.university_id)
        if uni is not None:
            return uni.name, ""
    return str(settings.value("university_name") or ""), str(settings.value("college_name") or "")


def department_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Department`` rows to the caller's tenant."""
    if p.college_id is not None:
        return Department.college_id == p.college_id
    if p.university_id is not None:
        col_ids = select(College.id).where(College.university_id == p.university_id)
        return Department.college_id.in_(col_ids)
    return Department.college_id.is_(None)


def subject_tenant_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Subject`` rows to the caller's tenant."""
    if p.college_id is not None:
        return Subject.college_id == p.college_id
    if p.university_id is not None:
        col_ids = select(College.id).where(College.university_id == p.university_id)
        return Subject.college_id.in_(col_ids)
    return Subject.college_id.is_(None)


def user_tenant_filter(s: Session, p: Principal):
    """SQL predicate restricting ``User`` rows to the caller's tenant."""
    if p.college_id is not None:
        return User.college_id == p.college_id
    if p.university_id is not None:
        return User.university_id == p.university_id
    return User.university_id.is_(None)


def own_student(s: Session, p: Principal) -> Student | None:
    return s.scalar(select(Student).where(func.lower(Student.student_number) == p.username.lower()))


def subject_ids(s: Session, p: Principal) -> set[int] | None:
    if p.has_global_scope:
        if p.college_id is not None or p.university_id is not None:
            return set(s.scalars(select(Subject.id).where(subject_tenant_filter(s, p))))
        return set(s.scalars(select(Subject.id).where(Subject.college_id.is_(None))))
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
    if p.has_global_scope or p.is_instructor_scoped:
        return set(s.scalars(
            select(Section.id).join(Department).where(department_filter(s, p))
        ))
    if p.is_student_scoped:
        st = own_student(s, p)
        return {st.section_id} if st and st.section_id else set()
    return set()


def lecture_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Lecture`` rows, or ``None``."""
    if p.has_global_scope:
        subs = subject_ids(s, p) or {-1}
        return Lecture.subject_id.in_(subs)
    if p.is_instructor_scoped:
        subs = subject_ids(s, p) or {-1}
        return or_(Lecture.subject_id.in_(subs), Lecture.instructor_user_id == p.user_id)
    secs = section_ids(s, p) or {-1}
    return Lecture.section_id.in_(secs)


def student_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Student`` rows, or ``None``."""
    if p.has_global_scope or p.is_instructor_scoped:
        depts = select(Department.id).where(department_filter(s, p))
        secs = select(Section.id).where(Section.department_id.in_(depts))
        return or_(Student.department_id.in_(depts), Student.section_id.in_(secs))
    if p.is_student_scoped:
        st = own_student(s, p)
        return Student.id == (st.id if st else -1)
    secs = section_ids(s, p) or {-1}
    return Student.section_id.in_(secs)


def can_access_lecture(s: Session, p: Principal, lecture: Lecture) -> bool:
    if p.has_global_scope:
        return lecture.subject_id in (subject_ids(s, p) or set())
    if p.is_instructor_scoped:
        return lecture.instructor_user_id == p.user_id or lecture.subject_id in (subject_ids(s, p) or set())
    return lecture.section_id in (section_ids(s, p) or set())
