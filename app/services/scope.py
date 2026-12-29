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

from app.core.permissions import P, Principal
from app.models import College, Department, Lecture, Section, Student, Subject, User, section_subjects

# Staff permissions that need read/assign visibility over their own college's
# departments, sections, and students (still strictly isolated by college_id).
_COLLEGE_DIRECTORY_PERMS = (
    P.MANAGE_STUDENTS, P.VIEW_STUDENTS, P.MANAGE_SECTIONS, P.MANAGE_SUBJECTS,
    P.VIEW_ATTENDANCE, P.VIEW_REPORTS, P.EXPORT_EXCEL,
)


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
    return str(settings.value("university_name") or ""), str(settings.value("college_name") or "")


def department_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Department`` rows to the caller's tenant."""
    if p.college_id is not None:
        return Department.college_id == p.college_id
    return Department.college_id.is_(None)


def subject_tenant_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Subject`` rows to the caller's tenant."""
    if p.college_id is not None:
        return Subject.college_id == p.college_id
    return Subject.college_id.is_(None)


def user_tenant_filter(s: Session, p: Principal):
    """SQL predicate restricting ``User`` rows to the caller's exact tenant."""
    if p.college_id is not None:
        return User.college_id == p.college_id
    return (User.college_id.is_(None)) & (User.university_id.is_(None))


def own_student(s: Session, p: Principal) -> Student | None:
    return s.scalar(select(Student).where(func.lower(Student.student_number) == p.username.lower()))


def is_subject_locked_instructor(s: Session, p: Principal) -> bool:
    """Return True if the caller must only access/teach their own assigned subjects."""
    if p.has(P.MANAGE_USERS):
        return False
    if p.is_instructor_scoped:
        return True
    if p.is_student_scoped:
        return False
    # Even if a custom teacher role was granted manage_lectures without manage_users,
    # lock them to their assigned subjects as soon as any subject is linked to them.
    has_assigned = s.scalar(
        select(Subject.id).where(Subject.instructor_user_id == p.user_id, subject_tenant_filter(s, p)).limit(1)
    )
    return has_assigned is not None


def subject_ids(s: Session, p: Principal) -> set[int] | None:
    if is_subject_locked_instructor(s, p):
        return set(s.scalars(
            select(Subject.id).where(Subject.instructor_user_id == p.user_id, subject_tenant_filter(s, p))
        ))
    if p.has_global_scope or p.has_any(*_COLLEGE_DIRECTORY_PERMS):
        return set(s.scalars(select(Subject.id).where(subject_tenant_filter(s, p))))
    if p.is_student_scoped:
        st = own_student(s, p)
        if st is None or st.section_id is None:
            return set()
        return set(s.scalars(select(section_subjects.c.subject_id)
                             .where(section_subjects.c.section_id == st.section_id)))
    return set()


def section_ids(s: Session, p: Principal) -> set[int] | None:
    if p.has_global_scope or p.is_instructor_scoped or p.has_any(*_COLLEGE_DIRECTORY_PERMS):
        return set(s.scalars(
            select(Section.id).join(Department).where(department_filter(s, p))
        ))
    if p.is_student_scoped:
        st = own_student(s, p)
        return {st.section_id} if st and st.section_id else set()
    return set()


def lecture_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Lecture`` rows, or ``None``."""
    if is_subject_locked_instructor(s, p):
        subs = subject_ids(s, p) or {-1}
        return Lecture.subject_id.in_(subs)
    if p.has_global_scope:
        subs = subject_ids(s, p) or {-1}
        return Lecture.subject_id.in_(subs)
    secs = section_ids(s, p) or {-1}
    return Lecture.section_id.in_(secs)


def student_filter(s: Session, p: Principal):
    """SQL predicate restricting ``Student`` rows, or ``None``."""
    if p.has_global_scope or p.is_instructor_scoped or p.has_any(*_COLLEGE_DIRECTORY_PERMS):
        depts = select(Department.id).where(department_filter(s, p))
        secs = select(Section.id).where(Section.department_id.in_(depts))
        return or_(Student.department_id.in_(depts), Student.section_id.in_(secs))
    if p.is_student_scoped:
        st = own_student(s, p)
        return Student.id == (st.id if st else -1)
    secs = section_ids(s, p) or {-1}
    return Student.section_id.in_(secs)


def can_access_lecture(s: Session, p: Principal, lecture: Lecture) -> bool:
    if is_subject_locked_instructor(s, p):
        return lecture.subject_id in (subject_ids(s, p) or set())
    if p.has_global_scope:
        return lecture.subject_id in (subject_ids(s, p) or set())
    return lecture.section_id in (section_ids(s, p) or set())
