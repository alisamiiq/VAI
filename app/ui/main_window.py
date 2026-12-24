"""Main VAI Window: Dynamic Glass Background, Animated Sidebar with sliding indicator, and Page Transitions."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRect, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QApplication, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from app import APP_FULL_NAME, APP_NAME
from app.core.permissions import P, Principal
from app.services.container import ServiceContainer
from app.ui.animations import fade_in, slide_fade_in
from app.ui.icons import render_icon
from app.ui.pages.accounts_page import AccountsPage
from app.ui.pages.attendance_page import AttendancePage
from app.ui.pages.auth_pages import AuthView
from app.ui.pages.base_page import BasePage
from app.ui.pages.dashboard_page import DashboardPage
from app.ui.pages.lectures_page import LecturesPage
from app.ui.pages.master_page import MasterOversightPage
from app.ui.pages.reports_page import ReportsPage
from app.ui.pages.sections_page import SectionsPage
from app.ui.pages.settings_page import SettingsPage
from app.ui.pages.students_page import StudentsPage
from app.ui.pages.subjects_page import SubjectsPage
from app.ui.theme import ThemeManager, ThemePalette, build_stylesheet
from app.ui.widgets.background import DynamicBackground
from app.ui.widgets.glass import DeveloperCreditBadge, GlassCard, LogoWidget


class _ActiveIndicator(QWidget):
    """Animated glowing glass highlight bar that glides behind the active sidebar item."""

    def __init__(self, palette: ThemePalette, parent: QWidget) -> None:
        super().__init__(parent)
        self._palette = palette
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.hide()

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def move_to(self, target_rect: QRect, animate: bool = True) -> None:
        if not self.isVisible() or not animate:
            self.setGeometry(target_rect)
            self.show()
            return
        anim = QPropertyAnimation(self, b"geometry", self)
        anim.setDuration(230)
        anim.setStartValue(self.geometry())
        anim.setEndValue(target_rect)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._anim = anim

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.rect().adjusted(0, 1, 0, -1)
        path = QPainterPath()
        path.addRoundedRect(r, 11, 11)
        c = QColor(self._palette.cyan)
        bg = QColor(c.red(), c.green(), c.blue(), 34 if self._palette.is_dark else 28)
        p.fillPath(path, bg)
        p.setPen(QPen(QColor(c.red(), c.green(), c.blue(), 110), 1.0))
        p.drawPath(path)
        # Left glowing accent bar
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c)
        p.drawRoundedRect(3, 8, 3.5, max(8, r.height() - 16), 2, 2)


class MainWindow(QMainWindow):
    def __init__(self, services: ServiceContainer, theme: ThemeManager) -> None:
        super().__init__()
        self.services = services
        self.theme = theme
        self._principal: Principal | None = None
        self._nav_buttons: dict[str, QPushButton] = {}
        self._pages: dict[str, BasePage] = {}
        self._current_key: str | None = None

        self.setWindowTitle(f"{APP_NAME} — {APP_FULL_NAME}")
        self.resize(1360, 820)
        self.setMinimumSize(1120, 680)

        # Root container with painted dynamic aurora background
        self._bg = DynamicBackground(theme.palette, self)
        self.setCentralWidget(self._bg)
        root_lay = QVBoxLayout(self._bg)
        root_lay.setContentsMargins(0, 0, 0, 0)

        self._root_stack = QStackedWidget()
        self._root_stack.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        root_lay.addWidget(self._root_stack)

        # Layer 0: Auth view (Initial Admin Setup / VAI Login)
        self.auth_view = AuthView(services, theme)
        self.auth_view.authenticated.connect(self._on_authenticated)
        self._root_stack.addWidget(self.auth_view)

        # Layer 1: Authenticated Workspace (Glass Sidebar + Animated Page Stack)
        self.shell = QWidget()
        self.shell.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._build_shell()
        self._root_stack.addWidget(self.shell)

        self.theme.changed.connect(self._apply_theme)
        self._apply_theme(theme.palette)

    def _build_shell(self) -> None:
        lay = QHBoxLayout(self.shell)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(16)

        # Frosted Glass Sidebar
        self.sidebar = GlassCard(palette=self.theme.palette, radius=20)
        self.sidebar.setFixedWidth(236)
        s_lay = QVBoxLayout(self.sidebar)
        s_lay.setContentsMargins(14, 20, 14, 16)
        s_lay.setSpacing(6)

        self.logo = LogoWidget(height=34, palette=self.theme.palette)
        s_lay.addWidget(self.logo, alignment=Qt.AlignmentFlag.AlignLeft)
        sub = QLabel("Verified Attendance")
        sub.setProperty("role", "muted")
        sub.setStyleSheet("font-size: 11px; padding-left: 4px;")
        s_lay.addWidget(sub)
        s_lay.addSpacing(14)

        # Nav container with sliding active indicator
        self._nav_host = QWidget()
        self._nav_host.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._indicator = _ActiveIndicator(self.theme.palette, self._nav_host)
        self._nav_layout = QVBoxLayout(self._nav_host)
        self._nav_layout.setContentsMargins(0, 0, 0, 0)
        self._nav_layout.setSpacing(4)

        self._nav_specs = [
            ("dashboard", "Dashboard", "dashboard"),
            ("students", "Students", "students"),
            ("subjects", "Subjects", "subjects"),
            ("sections", "Sections", "sections"),
            ("lectures", "Lectures", "lectures"),
            ("attendance", "Attendance", "attendance"),
            ("reports", "Reports", "reports"),
            ("master", "Master Oversight", "accounts"),
            ("accounts", "Accounts", "accounts"),
            ("settings", "Settings", "settings"),
        ]
        for key, label, icon_name in self._nav_specs:
            btn = QPushButton(f"  {label}")
            btn.setObjectName(f"nav_{key}")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(40)
            btn.setStyleSheet("text-align: left; padding-left: 14px; background: transparent; border: none;")
            btn.clicked.connect(lambda _=False, k=key: self.navigate(k))
            self._nav_layout.addWidget(btn)
            self._nav_buttons[key] = btn

        s_lay.addWidget(self._nav_host)
        s_lay.addStretch()

        # Quick theme toggle & signed-in user footer
        self.theme_btn = QPushButton("  Light Glass")
        self.theme_btn.setProperty("variant", "ghost")
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.setStyleSheet("text-align: left; padding-left: 12px;")
        self.theme_btn.clicked.connect(self.theme.toggle)
        s_lay.addWidget(self.theme_btn)

        self.user_card = GlassCard(palette=self.theme.palette, radius=14)
        ul = QVBoxLayout(self.user_card)
        ul.setContentsMargins(12, 10, 12, 10)
        ul.setSpacing(4)
        self.user_name_lbl = QLabel("—")
        self.user_name_lbl.setStyleSheet("font-weight: 700; font-size: 13px;")
        self.user_role_lbl = QLabel("—")
        self.user_role_lbl.setProperty("role", "muted")
        self.logout_btn = QPushButton("  Sign Out")
        self.logout_btn.setProperty("variant", "ghost")
        self.logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logout_btn.setStyleSheet("text-align: left; padding: 6px 8px;")
        self.logout_btn.clicked.connect(self._logout)
        ul.addWidget(self.user_name_lbl)
        ul.addWidget(self.user_role_lbl)
        ul.addWidget(self.logout_btn)
        s_lay.addWidget(self.user_card)

        lay.addWidget(self.sidebar)

        # Pages stack + persistent glass developer credit footer
        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(10)
        self.page_stack = QStackedWidget()
        self.page_stack.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        right_col.addWidget(self.page_stack, 1)
        self.dev_credit = DeveloperCreditBadge(palette=self.theme.palette)
        right_col.addWidget(self.dev_credit, alignment=Qt.AlignmentFlag.AlignCenter)
        lay.addLayout(right_col, 1)

        self._pages = {
            "dashboard": DashboardPage(self.services, self.theme),
            "students": StudentsPage(self.services, self.theme),
            "subjects": SubjectsPage(self.services, self.theme),
            "sections": SectionsPage(self.services, self.theme),
            "lectures": LecturesPage(self.services, self.theme),
            "attendance": AttendancePage(self.services, self.theme),
            "reports": ReportsPage(self.services, self.theme),
            "master": MasterOversightPage(self.services, self.theme),
            "accounts": AccountsPage(self.services, self.theme),
            "settings": SettingsPage(self.services, self.theme),
        }
        for page in self._pages.values():
            self.page_stack.addWidget(page)

        # Cross-page shortcuts (Open VAI Scanner directly for a lecture)
        self._pages["dashboard"].open_scanner_for.connect(self._open_scanner_for)
        self._pages["lectures"].open_scanner_for.connect(self._open_scanner_for)

    def _open_scanner_for(self, lecture_id: int) -> None:
        self.navigate("attendance")
        self._pages["attendance"].select_lecture(lecture_id)

    def _on_authenticated(self, principal: Principal) -> None:
        self._principal = principal
        self.user_name_lbl.setText(principal.name)
        self.user_role_lbl.setText(f"{principal.role} · @{principal.username}")
        self._apply_rbac_nav(principal)

        # Animated transition from Login -> Workspace
        self._root_stack.setCurrentWidget(self.shell)
        fade_in(self.shell, duration=320)
        QTimer.singleShot(40, lambda: self.navigate("dashboard", animate_indicator=False))

    def _apply_rbac_nav(self, p: Principal) -> None:
        visibility = {
            "dashboard": True,
            "master": bool(p.is_primary),
            "students": p.has_any(P.MANAGE_STUDENTS, P.VIEW_STUDENTS, P.VIEW_DEPARTMENT_DATA,
                                  P.VIEW_ASSIGNED_SUBJECTS, P.RECORD_ATTENDANCE),
            "subjects": p.has_any(P.MANAGE_SUBJECTS, P.VIEW_ASSIGNED_SUBJECTS, P.VIEW_DEPARTMENT_DATA),
            "sections": p.has_any(P.MANAGE_SECTIONS, P.VIEW_DEPARTMENT_DATA, P.MANAGE_STUDENTS),
            "lectures": p.has_any(P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE,
                                  P.VIEW_DEPARTMENT_DATA),
            "attendance": p.has_any(P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE, P.MANAGE_ATTENDANCE,
                                    P.VIEW_OWN_ATTENDANCE, P.VIEW_OWN_RECORDS),
            "reports": p.has(P.VIEW_REPORTS),
            "accounts": p.has_any(P.MANAGE_USERS, P.MANAGE_ROLES, P.VIEW_AUDIT_LOGS),
            "settings": True,
        }
        for key, visible in visibility.items():
            self._nav_buttons[key].setVisible(visible)

    def navigate(self, key: str, animate_indicator: bool = True) -> None:
        if key not in self._pages:
            return
        self._current_key = key
        page = self._pages[key]
        self.page_stack.setCurrentWidget(page)
        page.refresh()
        slide_fade_in(page, dx=18, dy=0, duration=230)
        self._refresh_nav_styles()
        btn = self._nav_buttons[key]
        QTimer.singleShot(10, lambda: self._indicator.move_to(btn.geometry(), animate=animate_indicator))

    def _refresh_nav_styles(self) -> None:
        pal = self.theme.palette
        for key, _label, icon_name in self._nav_specs:
            btn = self._nav_buttons[key]
            active = key == self._current_key
            color = pal.cyan if active else pal.text_secondary
            btn.setIcon(render_icon(icon_name, color, 18, 1.8 if active else 1.5))
            weight = "700" if active else "500"
            btn.setStyleSheet(
                f"text-align: left; padding-left: 14px; background: transparent; border: none;"
                f"color: {pal.text_primary if active else pal.text_secondary}; font-weight: {weight};"
            )

    def _apply_theme(self, palette: ThemePalette) -> None:
        QApplication.instance().setStyleSheet(build_stylesheet(palette))
        self._bg.set_palette(palette)
        self.sidebar.set_palette(palette)
        self.user_card.set_palette(palette)
        self.logo.set_palette(palette)
        self._indicator.set_palette(palette)
        self.dev_credit.set_palette(palette)
        self.theme_btn.setText("  Light Glass" if palette.is_dark else "  Dark Glass")
        self.theme_btn.setIcon(render_icon("sun" if palette.is_dark else "moon", palette.cyan, 17))
        self.logout_btn.setIcon(render_icon("logout", palette.text_muted, 16))
        self._refresh_nav_styles()

    def _logout(self) -> None:
        self.services.biometric.stop_listening()
        self.services.auth.logout()
        self._principal = None
        self._current_key = None
        self.auth_view.refresh_mode()
        self._root_stack.setCurrentWidget(self.auth_view)
        fade_in(self.auth_view, duration=260)

    def closeEvent(self, event) -> None:
        self.services.shutdown()
        super().closeEvent(event)
