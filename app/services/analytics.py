"""Attendance analytics shared by the dashboard, student profiles and reports.

Expected attendance for a lecture = active students currently in its section.
Only lectures that were actually held (active or closed) are counted.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Attendance, AttendanceStatus, Lecture, LectureStatus, Student, StudentStatus

HELD = (LectureStatus.ACTIVE, LectureStatus.CLOSED)


@dataclass
class Facts:
    lectures: list[Lecture] = field(default_factory=list)
    enrolled: dict[int, int] = field(default_factory=dict)            # section_id -> active students
    attended: dict[int, int] = field(default_factory=dict)            # lecture_id -> present+late
    late: dict[int, int] = field(default_factory=dict)                # lecture_id -> late

    def expected(self, lec: Lecture) -> int:
        return self.enrolled.get(lec.section_id, 0)

    def totals(self, lectures=None) -> tuple[int, int, int]:
        lectures = self.lectures if lectures is None else lectures
        exp = sum(self.expected(l) for l in lectures)
        att = sum(self.attended.get(l.id, 0) for l in lectures)
        late = sum(self.late.get(l.id, 0) for l in lectures)
        return exp, min(att, exp) if exp else att, late

    def group(self, key) -> dict:
        out: dict = defaultdict(list)
        for lec in self.lectures:
            out[key(lec)].append(lec)
        return out


def load_facts(s: Session, date_from: date | None, date_to: date | None, *, lecture_pred=None,
               section_id: int | None = None, subject_id: int | None = None) -> Facts:
    q = select(Lecture).where(Lecture.status.in_(HELD))
    if date_from:
        q = q.where(Lecture.date >= date_from)
    if date_to:
        q = q.where(Lecture.date <= date_to)
    if lecture_pred is not None:
        q = q.where(lecture_pred)
    if section_id:
        q = q.where(Lecture.section_id == section_id)
    if subject_id:
        q = q.where(Lecture.subject_id == subject_id)
    lectures = list(s.scalars(q.order_by(Lecture.date, Lecture.start_time)).unique())
    facts = Facts(lectures=lectures)
    if not lectures:
        return facts
    ids = [l.id for l in lectures]
    facts.enrolled = dict(s.execute(
        select(Student.section_id, func.count(Student.id))
        .where(Student.status == StudentStatus.ACTIVE, Student.section_id.is_not(None))
        .group_by(Student.section_id)).all())
    for lid, status, n in s.execute(
            select(Attendance.lecture_id, Attendance.status, func.count(Attendance.id))
            .where(Attendance.lecture_id.in_(ids), Attendance.status.in_(AttendanceStatus.ATTENDED))
            .group_by(Attendance.lecture_id, Attendance.status)).all():
        facts.attended[lid] = facts.attended.get(lid, 0) + n
        if status == AttendanceStatus.LATE:
            facts.late[lid] = n
    return facts


def student_stats(s: Session, student: Student, date_from: date | None = None, date_to: date | None = None) -> dict:
    """Per-student totals: held lectures of the section vs. own records."""
    held = 0
    if student.section_id:
        q = select(func.count(Lecture.id)).where(Lecture.section_id == student.section_id, Lecture.status.in_(HELD))
        if date_from:
            q = q.where(Lecture.date >= date_from)
        if date_to:
            q = q.where(Lecture.date <= date_to)
        held = s.scalar(q) or 0
    rq = (select(Attendance.status, func.count(Attendance.id)).where(Attendance.student_id == student.id)
          .group_by(Attendance.status))
    if date_from:
        rq = rq.where(Attendance.date >= date_from)
    if date_to:
        rq = rq.where(Attendance.date <= date_to)
    by_status = dict(s.execute(rq).all())
    present = by_status.get(AttendanceStatus.PRESENT, 0)
    late = by_status.get(AttendanceStatus.LATE, 0)
    excused = by_status.get(AttendanceStatus.EXCUSED, 0)
    attended = present + late
    # Excused lectures do NOT count as unexcused absences or penalize absence warnings.
    expected = max(held, attended + excused + by_status.get(AttendanceStatus.ABSENT, 0))
    absent = max(0, expected - attended - excused)
    last = s.scalar(select(func.max(Attendance.recorded_at)).where(
        Attendance.student_id == student.id, Attendance.status.in_(AttendanceStatus.ATTENDED)))
    effective_expected = max(0, expected - excused)
    return {
        "expected": expected, "present": present, "late": late, "excused": excused,
        "attended": attended, "absent": absent,
        "rate": None if effective_expected == 0 else round(100.0 * attended / effective_expected, 1),
        "last_attendance": last,
    }
