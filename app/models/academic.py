"""Academic domain: departments, sections, subjects, students, lectures, attendance."""
from __future__ import annotations

import datetime as dt

from sqlalchemy import (
    CheckConstraint, Column, Date, DateTime, ForeignKey, Index, Integer, LargeBinary, String, Table, Text, Time,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, now


class StudentStatus:
    ACTIVE = "active"
    SUSPENDED = "suspended"
    GRADUATED = "graduated"
    WITHDRAWN = "withdrawn"
    ALL = (ACTIVE, SUSPENDED, GRADUATED, WITHDRAWN)


class LectureStatus:
    SCHEDULED = "scheduled"
    ACTIVE = "active"
    CLOSED = "closed"
    ALL = (SCHEDULED, ACTIVE, CLOSED)


class AttendanceStatus:
    PRESENT = "present"
    LATE = "late"
    ABSENT = "absent"
    EXCUSED = "excused"
    ALL = (PRESENT, LATE, ABSENT, EXCUSED)
    ATTENDED = (PRESENT, LATE)


class AttendanceMethod:
    BIOMETRIC = "biometric"
    QR = "qr"
    NFC = "nfc"
    FACE = "face"
    MANUAL = "manual"
    SYSTEM = "system"  # auto-marked absences when a session closes


section_subjects = Table(
    "section_subjects",
    Base.metadata,
    Column("section_id", ForeignKey("sections.id", ondelete="CASCADE"), primary_key=True),
    Column("subject_id", ForeignKey("subjects.id", ondelete="CASCADE"), primary_key=True),
)


class Department(TimestampMixin, Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    college_id: Mapped[int | None] = mapped_column(ForeignKey("colleges.id", ondelete="CASCADE"), index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    code: Mapped[str | None] = mapped_column(String(16))

    sections: Mapped[list["Section"]] = relationship(back_populates="department")


class Section(TimestampMixin, Base):
    __tablename__ = "sections"
    __table_args__ = (UniqueConstraint("department_id", "name", name="uq_sections_department_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    stage: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id", ondelete="RESTRICT"), nullable=False,
                                               index=True)

    department: Mapped[Department] = relationship(back_populates="sections", lazy="joined")
    subjects: Mapped[list["Subject"]] = relationship(secondary=section_subjects, back_populates="sections",
                                                     lazy="selectin")
    students: Mapped[list["Student"]] = relationship(back_populates="section")


class Subject(TimestampMixin, Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(primary_key=True)
    college_id: Mapped[int | None] = mapped_column(ForeignKey("colleges.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(String(24), nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    instructor_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    # Optional link to the account that teaches the subject (drives instructor scope).
    instructor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)

    sections: Mapped[list[Section]] = relationship(secondary=section_subjects, back_populates="subjects",
                                                   lazy="selectin")


class Student(TimestampMixin, Base):
    __tablename__ = "students"
    __table_args__ = (
        CheckConstraint("status in ('active','suspended','graduated','withdrawn')", name="status"),
        Index("ix_students_full_name", "full_name"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    student_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(160), nullable=False)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id", ondelete="SET NULL"), index=True)
    section_id: Mapped[int | None] = mapped_column(ForeignKey("sections.id", ondelete="SET NULL"), index=True)
    stage: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    gender: Mapped[str] = mapped_column(String(16), default="", nullable=False)
    phone: Mapped[str | None] = mapped_column(String(32))
    email: Mapped[str | None] = mapped_column(String(160))
    fingerprint_id: Mapped[str | None] = mapped_column(String(64), unique=True)
    nfc_uid: Mapped[str | None] = mapped_column(String(64), unique=True)
    face_descriptor: Mapped[str | None] = mapped_column(Text)
    qr_payload: Mapped[str | None] = mapped_column(String(128))
    status: Mapped[str] = mapped_column(String(16), default=StudentStatus.ACTIVE, nullable=False)

    department: Mapped[Department | None] = relationship(lazy="joined")
    section: Mapped[Section | None] = relationship(back_populates="students", lazy="joined")


class Lecture(TimestampMixin, Base):
    __tablename__ = "lectures"
    __table_args__ = (
        CheckConstraint("status in ('scheduled','active','closed')", name="status"),
        CheckConstraint("end_time > start_time", name="time_order"),
        Index("ix_lectures_date_status", "date", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id", ondelete="RESTRICT"), nullable=False, index=True)
    section_id: Mapped[int] = mapped_column(ForeignKey("sections.id", ondelete="RESTRICT"), nullable=False, index=True)
    instructor_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    instructor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    start_time: Mapped[dt.time] = mapped_column(Time, nullable=False)
    end_time: Mapped[dt.time] = mapped_column(Time, nullable=False)
    room: Mapped[str] = mapped_column(String(48), default="", nullable=False)
    attendance_timing: Mapped[str] = mapped_column(String(16), default="", nullable=False)
    status: Mapped[str] = mapped_column(String(16), default=LectureStatus.SCHEDULED, nullable=False)
    opened_at: Mapped[dt.datetime | None] = mapped_column(DateTime)
    closed_at: Mapped[dt.datetime | None] = mapped_column(DateTime)

    subject: Mapped[Subject] = relationship(lazy="joined")
    section: Mapped[Section] = relationship(lazy="joined")


class Attendance(Base):
    """One row per student per lecture per date.

    ``uq_attendance_student_lecture_date`` enforces duplicate prevention at the
    database level, independently of the UI and the service layer.
    """

    __tablename__ = "attendance"
    __table_args__ = (
        UniqueConstraint("student_id", "lecture_id", "date", name="uq_attendance_student_lecture_date"),
        CheckConstraint("status in ('present','late','absent','excused')", name="status"),
        Index("ix_attendance_date_status", "date", "status"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), nullable=False, index=True)
    lecture_id: Mapped[int] = mapped_column(ForeignKey("lectures.id", ondelete="CASCADE"), nullable=False, index=True)
    date: Mapped[dt.date] = mapped_column(Date, nullable=False)
    recorded_at: Mapped[dt.datetime] = mapped_column(DateTime, default=now, nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)
    method: Mapped[str] = mapped_column(String(16), default=AttendanceMethod.BIOMETRIC, nullable=False)
    recorded_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))

    student: Mapped[Student] = relationship(lazy="joined")
    lecture: Mapped[Lecture] = relationship(lazy="joined")


class DepartmentMaterial(TimestampMixin, Base):
    """PDF handouts and lecture materials uploaded per department."""

    __tablename__ = "department_materials"

    id: Mapped[int] = mapped_column(primary_key=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"), nullable=False,
                                               index=True)
    subject_id: Mapped[int | None] = mapped_column(ForeignKey("subjects.id", ondelete="SET NULL"), index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), default="application/pdf", nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    content: Mapped[bytes] = mapped_column(LargeBinary, nullable=False, deferred=True)
    uploaded_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    uploader_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    downloads_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    department: Mapped[Department] = relationship(lazy="joined")
    subject: Mapped[Subject | None] = relationship(lazy="joined")


class Exam(TimestampMixin, Base):
    """Scheduled exam with scope caption and optional attached study file."""

    __tablename__ = "exams"
    __table_args__ = (
        Index("ix_exams_college_date", "college_id", "exam_date"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    college_id: Mapped[int | None] = mapped_column(ForeignKey("colleges.id", ondelete="CASCADE"), index=True)
    department_id: Mapped[int | None] = mapped_column(ForeignKey("departments.id", ondelete="CASCADE"), index=True)
    section_id: Mapped[int | None] = mapped_column(ForeignKey("sections.id", ondelete="CASCADE"), index=True)
    subject_id: Mapped[int] = mapped_column(ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False, index=True)
    instructor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    instructor_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    exam_type: Mapped[str] = mapped_column(String(24), default="quiz", nullable=False)
    exam_type_custom: Mapped[str] = mapped_column(String(80), default="", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="scheduled", nullable=False)
    status_note: Mapped[str] = mapped_column(String(300), default="", nullable=False)
    exam_date: Mapped[dt.date] = mapped_column(Date, nullable=False, index=True)
    start_time: Mapped[dt.time] = mapped_column(Time, nullable=False)
    end_time: Mapped[dt.time | None] = mapped_column(Time)
    room: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    scope_from: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    scope_to: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    caption: Mapped[str] = mapped_column(Text, default="", nullable=False)
    attachment_filename: Mapped[str | None] = mapped_column(String(255))
    attachment_mime: Mapped[str | None] = mapped_column(String(120))
    attachment_size: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attachment_content: Mapped[bytes | None] = mapped_column(LargeBinary, deferred=True)
    downloads_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"))
    created_by_name: Mapped[str] = mapped_column(String(120), default="", nullable=False)

    subject: Mapped[Subject] = relationship(lazy="joined")
    department: Mapped[Department | None] = relationship(lazy="joined")
    section: Mapped[Section | None] = relationship(lazy="joined")

