"""ORM models. Import ``Base`` and entity classes from here."""
from app.models.base import Base, TimestampMixin
from app.models.identity import AuditLog, College, Permission, Role, University, User, UserSession, role_permissions
from app.models.academic import (
    Attendance, AttendanceMethod, AttendanceStatus, Department, DepartmentMaterial, Exam, Lecture, LectureStatus,
    Section, Student, StudentStatus, Subject, section_subjects,
)
from app.models.system import Notification, NotificationRead, PushSubscription, Setting, TelegramLink

__all__ = [
    "Base", "TimestampMixin", "AuditLog", "College", "Permission", "Role", "University", "User", "UserSession",
    "role_permissions", "Attendance", "AttendanceMethod", "AttendanceStatus", "Department", "DepartmentMaterial",
    "Exam", "Lecture", "LectureStatus", "Section", "Student", "StudentStatus", "Subject", "section_subjects",
    "Setting", "TelegramLink", "PushSubscription", "Notification", "NotificationRead",
]
