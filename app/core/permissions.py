"""RBAC catalogue: permission codes, default roles and the principal model.

Roles and their permission sets are stored in the database (``roles``,
``permissions``, ``role_permissions``) and are editable at runtime. The
defaults below are only used to seed a fresh database and to add newly
introduced permission codes on upgrade.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from app.core.exceptions import PermissionDeniedError


class P:
    """Permission codes (string constants so they serialise trivially)."""

    MANAGE_USERS = "manage_users"
    MANAGE_ROLES = "manage_roles"
    MANAGE_STUDENTS = "manage_students"
    VIEW_STUDENTS = "view_students"
    MANAGE_SUBJECTS = "manage_subjects"
    MANAGE_SECTIONS = "manage_sections"
    MANAGE_LECTURES = "manage_lectures"
    MANAGE_ASSIGNED_LECTURES = "manage_assigned_lectures"
    VIEW_ASSIGNED_SUBJECTS = "view_assigned_subjects"
    RECORD_ATTENDANCE = "record_attendance"
    MANAGE_ATTENDANCE = "manage_attendance"
    VIEW_ATTENDANCE = "view_attendance"
    VIEW_REPORTS = "view_reports"
    EXPORT_EXCEL = "export_excel"
    MANAGE_SETTINGS = "manage_settings"
    MANAGE_BACKUP = "manage_backup"
    VIEW_AUDIT_LOGS = "view_audit_logs"
    VIEW_DEPARTMENT_DATA = "view_department_data"
    VIEW_OWN_PROFILE = "view_own_profile"
    VIEW_OWN_ATTENDANCE = "view_own_attendance"
    VIEW_OWN_RECORDS = "view_own_records"


PERMISSION_DESCRIPTIONS: dict[str, str] = {
    P.MANAGE_USERS: "Create, edit, disable and delete accounts",
    P.MANAGE_ROLES: "Edit roles and their permissions",
    P.MANAGE_STUDENTS: "Create, edit and delete students",
    P.VIEW_STUDENTS: "View the student directory",
    P.MANAGE_SUBJECTS: "Create, edit and delete subjects",
    P.MANAGE_SECTIONS: "Create, edit and delete sections",
    P.MANAGE_LECTURES: "Manage all lectures",
    P.MANAGE_ASSIGNED_LECTURES: "Manage lectures of assigned subjects",
    P.VIEW_ASSIGNED_SUBJECTS: "View assigned subjects only",
    P.RECORD_ATTENDANCE: "Run attendance sessions and record check-ins",
    P.MANAGE_ATTENDANCE: "Modify and delete any attendance record",
    P.VIEW_ATTENDANCE: "View attendance records",
    P.VIEW_REPORTS: "Open the reports center",
    P.EXPORT_EXCEL: "Export data to Excel",
    P.MANAGE_SETTINGS: "Change system settings",
    P.MANAGE_BACKUP: "Backup, restore, import and export data",
    P.VIEW_AUDIT_LOGS: "View the audit log",
    P.VIEW_DEPARTMENT_DATA: "View all data of the department",
    P.VIEW_OWN_PROFILE: "View own student profile",
    P.VIEW_OWN_ATTENDANCE: "View own attendance",
    P.VIEW_OWN_RECORDS: "View own attendance records",
}

PERMISSION_DESCRIPTIONS_AR: dict[str, tuple[str, str]] = {
    P.MANAGE_USERS: ("إدارة الحسابات", "إنشاء وتعديل وتعطيل وحذف حسابات المستخدمين"),
    P.MANAGE_ROLES: ("إدارة الأدوار والصلاحيات", "تعديل الأدوار وتحديد صلاحيات كل دور"),
    P.MANAGE_STUDENTS: ("إدارة الطلاب", "إضافة وتعديل وحذف الطلاب واستيراد Excel"),
    P.VIEW_STUDENTS: ("عرض الطلاب", "مشاهدة دليل الطلاب وملفاتهم فقط بدون تعديل"),
    P.MANAGE_SUBJECTS: ("إدارة المواد الدراسية", "إضافة وتعديل وحذف المواد الدراسية"),
    P.MANAGE_SECTIONS: ("إدارة الشعب والأقسام", "إنشاء وتعديل وحذف الشعب والأقسام وتوزيع الطلاب"),
    P.MANAGE_LECTURES: ("إدارة جميع المحاضرات", "إنشاء وإدارة وفتح وإغلاق جميع المحاضرات في النظام"),
    P.MANAGE_ASSIGNED_LECTURES: ("إدارة محاضرات الأستاذ", "إنشاء وفتح وإغلاق محاضرات المواد الخاصة به فقط"),
    P.VIEW_ASSIGNED_SUBJECTS: ("عرض المواد المسندة", "مشاهدة المواد المخصصة للأستاذ فقط (عزل البيانات)"),
    P.RECORD_ATTENDANCE: ("تسجيل الحضور (الماسح)", "فتح ماسح VAI وتسجيل حضور الطلبة بالبصمة أو QR"),
    P.MANAGE_ATTENDANCE: ("تعديل وحذف سجلات الحضور", "تعديل حالة الحضور أو حذف أي سجل حضور في النظام"),
    P.VIEW_ATTENDANCE: ("عرض سجلات الحضور", "الاطلاع على سجلات الحضور والغياب"),
    P.VIEW_REPORTS: ("مركز التقارير", "فتح مركز التقارير ومشاهدة الإحصائيات"),
    P.EXPORT_EXCEL: ("تصدير تقارير Excel", "تنزيل التقارير والجداول بصيغة Excel (.xlsx)"),
    P.MANAGE_SETTINGS: ("إعدادات النظام", "تعديل اسم الجامعة والكلية وتوقيت الحضور وحد التأخير"),
    P.MANAGE_BACKUP: ("النسخ الاحتياطي والمزامنة", "أخذ نسخة احتياطية واستعادة قاعدة البيانات وJSON والمزامنة"),
    P.VIEW_AUDIT_LOGS: ("سجل التدقيق", "مراقبة سجل العمليات والنشاطات الأمنية في النظام"),
    P.VIEW_DEPARTMENT_DATA: ("عرض بيانات القسم بالكامل", "رؤية جميع بيانات الطلاب والشعب والمحاضرات في الأقسام"),
    P.VIEW_OWN_PROFILE: ("عرض ملف الطالب الشخصي", "مشاهدة الطالب لبياناته وبطاقته الشخصية فقط"),
    P.VIEW_OWN_ATTENDANCE: ("عرض حضور الطالب الشخصي", "مشاهدة الطالب لنسبة حضوره وغيابه فقط"),
    P.VIEW_OWN_RECORDS: ("عرض سجلات الطالب الشخصية", "مشاهدة الطالب لسجل محاضراته السابقة فقط"),
}

ALL_PERMISSIONS: tuple[str, ...] = tuple(PERMISSION_DESCRIPTIONS)

ADMIN_ROLE = "Administrator"

DEFAULT_ROLES: dict[str, dict] = {
    ADMIN_ROLE: {
        "description": "Full system access",
        "permissions": ALL_PERMISSIONS,
    },
    "Supervisor": {
        "description": "Manages students, lectures and attendance",
        "permissions": (P.MANAGE_STUDENTS, P.VIEW_STUDENTS, P.MANAGE_LECTURES, P.RECORD_ATTENDANCE,
                        P.MANAGE_ATTENDANCE, P.VIEW_ATTENDANCE, P.VIEW_REPORTS),
    },
    "Professor": {
        "description": "Teaches subjects, creates lectures for ready sections and records attendance",
        "permissions": (
            P.VIEW_ASSIGNED_SUBJECTS, P.MANAGE_ASSIGNED_LECTURES, P.MANAGE_SUBJECTS,
            P.VIEW_STUDENTS, P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE, P.VIEW_REPORTS, P.EXPORT_EXCEL,
        ),
    },
    "Doctor": {
        "description": "Teaches subjects, creates lectures for ready sections and records attendance",
        "permissions": (
            P.VIEW_ASSIGNED_SUBJECTS, P.MANAGE_ASSIGNED_LECTURES, P.MANAGE_SUBJECTS,
            P.VIEW_STUDENTS, P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE, P.VIEW_REPORTS,
        ),
    },
    "Head of Department": {
        "description": "Department-wide visibility and reporting",
        "permissions": (P.VIEW_DEPARTMENT_DATA, P.VIEW_STUDENTS, P.VIEW_ATTENDANCE, P.VIEW_REPORTS,
                        P.EXPORT_EXCEL),
    },
    "Student": {
        "description": "Views own profile and attendance",
        "permissions": (P.VIEW_OWN_PROFILE, P.VIEW_OWN_ATTENDANCE, P.VIEW_OWN_RECORDS),
    },
}

# Permissions that grant visibility over *all* academic data across every account.
GLOBAL_SCOPE_PERMISSIONS = frozenset({
    P.MANAGE_USERS, P.MANAGE_ROLES, P.MANAGE_LECTURES, P.MANAGE_ATTENDANCE, P.VIEW_DEPARTMENT_DATA,
})


@dataclass(frozen=True)
class Principal:
    """The authenticated identity attached to a validated session.

    Never contains the password or the raw session token.
    """

    user_id: int
    username: str
    name: str
    role: str
    permissions: frozenset[str] = field(default_factory=frozenset)
    session_id: int | None = None
    is_primary: bool = False
    university_id: int | None = None
    college_id: int | None = None

    @property
    def is_platform_developer(self) -> bool:
        return self.is_primary and self.role == ADMIN_ROLE and self.university_id is None and self.college_id is None

    @property
    def is_university_admin(self) -> bool:
        return self.role == ADMIN_ROLE and self.university_id is not None and self.college_id is None

    def has(self, *perms: str) -> bool:
        return all(p in self.permissions for p in perms)

    def has_any(self, *perms: str) -> bool:
        return any(p in self.permissions for p in perms)

    def require(self, *perms: str) -> None:
        for p in perms:
            if p not in self.permissions:
                raise PermissionDeniedError(p)

    def require_any(self, *perms: str) -> None:
        if not self.has_any(*perms):
            raise PermissionDeniedError(" | ".join(perms))

    # ---- data scope -------------------------------------------------
    @property
    def has_global_scope(self) -> bool:
        return bool(self.permissions & GLOBAL_SCOPE_PERMISSIONS)

    @property
    def is_instructor_scoped(self) -> bool:
        return not self.has_global_scope and self.has(P.VIEW_ASSIGNED_SUBJECTS)

    @property
    def is_student_scoped(self) -> bool:
        return (not self.has_global_scope and not self.is_instructor_scoped
                and self.has_any(P.VIEW_OWN_PROFILE, P.VIEW_OWN_ATTENDANCE, P.VIEW_OWN_RECORDS))
