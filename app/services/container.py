"""Application service container (dependency injection root)."""
from __future__ import annotations

from app.biometric import IBiometricService, MockBiometricService, WindowsFingerprintService
from app.core.config import AppConfig, load_config
from app.database.bootstrap import bootstrap
from app.database.engine import Database
from app.reports.report_service import ReportService
from app.services.attendance_service import AttendanceService
from app.services.audit_service import AuditService
from app.services.auth_service import AuthService
from app.services.backup_service import BackupService
from app.services.base import MemoryTokenStore, ServiceContext, TokenStore
from app.services.dashboard_service import DashboardService
from app.services.exam_service import ExamService
from app.services.lecture_service import LectureService
from app.services.material_service import MaterialService
from app.services.notification_service import NotificationService
from app.services.platform_service import PlatformService
from app.services.role_service import RoleService
from app.services.section_service import SectionService
from app.services.settings_service import SettingsService
from app.services.student_service import StudentService
from app.services.subject_service import SubjectService
from app.services.sync_service import SyncService
from app.services.telegram_service import TelegramService
from app.services.user_service import UserService


class ServiceContainer:
    def __init__(self, config: AppConfig | None = None, tokens: TokenStore | None = None) -> None:
        self.config = config or load_config()
        self.db = Database(self.config.database_url, echo=self.config.debug, schema=self.config.db_schema)
        bootstrap(self.db)

        self.ctx = ServiceContext(config=self.config, db=self.db, tokens=tokens or MemoryTokenStore())
        self.settings = SettingsService(self.ctx)
        self.auth = AuthService(self.ctx)
        self.ctx.settings = self.settings
        self.ctx.auth = self.auth

        self.users = UserService(self.ctx)
        self.roles = RoleService(self.ctx)
        self.sections = SectionService(self.ctx)
        self.subjects = SubjectService(self.ctx)
        self.students = StudentService(self.ctx)
        self.lectures = LectureService(self.ctx)
        self.exams = ExamService(self.ctx)
        self.materials = MaterialService(self.ctx)
        self.platform = PlatformService(self.ctx)
        self.attendance = AttendanceService(self.ctx)
        self.dashboard = DashboardService(self.ctx)
        self.reports = ReportService(self.ctx)
        self.audit = AuditService(self.ctx)
        self.backup = BackupService(self.ctx)
        self.sync = SyncService(self.ctx)
        self.telegram = TelegramService(self.ctx, self)
        self.ctx.telegram = self.telegram  # type: ignore[attr-defined]
        self.notifications = NotificationService(self.ctx, self)
        self.ctx.notifications = self.notifications  # type: ignore[attr-defined]

        self.biometric: IBiometricService = (
            WindowsFingerprintService() if self.config.biometric_provider == "windows" else MockBiometricService()
        )

    def shutdown(self) -> None:
        self.biometric.stop_listening()
        try:
            self.auth.logout()
        except Exception:
            pass
        self.db.dispose()
