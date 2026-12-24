"""First-run Create Administrator screen and unified VAI Login screen."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout, QWidget

from app.core.exceptions import VAIError
from app.services.container import ServiceContainer
from app.ui.animations import shake_widget, slide_fade_in
from app.ui.icons import render_icon
from app.ui.theme import ThemeManager
from app.ui.widgets.glass import DeveloperCreditBadge, GlassCard, LogoWidget


class AuthView(QWidget):
    """Single authentication surface: shows Create Administrator only when no admin exists, otherwise Login."""

    authenticated = Signal(object)  # emits Principal

    def __init__(self, services: ServiceContainer, theme: ThemeManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.services = services
        self.theme = theme
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        root = QVBoxLayout(self)
        root.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.setContentsMargins(24, 24, 24, 24)
        root.setSpacing(14)

        self.card = GlassCard(palette=theme.palette, radius=22)
        self.card.setFixedWidth(430)
        root.addWidget(self.card, alignment=Qt.AlignmentFlag.AlignCenter)

        self.dev_credit = DeveloperCreditBadge(palette=theme.palette)
        root.addWidget(self.dev_credit, alignment=Qt.AlignmentFlag.AlignCenter)

        self.card_layout = QVBoxLayout(self.card)
        self.card_layout.setContentsMargins(34, 34, 34, 34)
        self.card_layout.setSpacing(14)

        self.theme.changed.connect(self._on_theme)
        self.refresh_mode()

    def _on_theme(self, pal) -> None:
        self.card.set_palette(pal)
        self.dev_credit.set_palette(pal)
        self.refresh_mode()

    def _clear_card(self) -> None:
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub = item.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

    def refresh_mode(self) -> None:
        self._clear_card()
        if not self.services.auth.has_administrator():
            self._build_initial_admin()
        else:
            self._build_login()
        slide_fade_in(self.card, dy=20, duration=300)

    def _add_brand_header(self, title: str, subtitle: str) -> None:
        logo = LogoWidget(height=46, palette=self.theme.palette)
        self.card_layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)
        tag = QLabel("VERIFIED ATTENDANCE INTELLIGENCE")
        tag.setStyleSheet(f"color: {self.theme.palette.text_muted}; font-size: 10px; letter-spacing: 2.2px; font-weight: 600;")
        tag.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.card_layout.addWidget(tag)
        self.card_layout.addSpacing(8)
        t = QLabel(title)
        t.setStyleSheet("font-size: 20px; font-weight: 700;")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s = QLabel(subtitle)
        s.setProperty("role", "muted")
        s.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s.setWordWrap(True)
        self.card_layout.addWidget(t)
        self.card_layout.addWidget(s)
        self.card_layout.addSpacing(4)

    def _password_row(self, placeholder: str) -> tuple[QLineEdit, QHBoxLayout]:
        row = QHBoxLayout()
        row.setSpacing(6)
        edit = QLineEdit()
        edit.setPlaceholderText(placeholder)
        edit.setEchoMode(QLineEdit.EchoMode.Password)
        toggle = QPushButton()
        toggle.setIcon(render_icon("eye", self.theme.palette.text_muted, 16))
        toggle.setFixedSize(36, 36)
        toggle.setProperty("variant", "ghost")
        toggle.setCursor(Qt.CursorShape.PointingHandCursor)
        toggle.setCheckable(True)
        toggle.toggled.connect(
            lambda checked: edit.setEchoMode(QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password)
        )
        row.addWidget(edit, 1)
        row.addWidget(toggle)
        return edit, row

    # ---- Initial Setup: Create Administrator ---------------------------
    def _build_initial_admin(self) -> None:
        self._add_brand_header("Create Administrator", "First-time setup. Create the primary administrator account.")
        self._err = QLabel("")
        self._err.setProperty("role", "error")
        self._err.setWordWrap(True)
        self._err.hide()
        self.card_layout.addWidget(self._err)

        self._name = QLineEdit()
        self._name.setPlaceholderText("Full Name")
        self._user = QLineEdit()
        self._user.setPlaceholderText("Username (letters, numbers, . _ -)")
        self._pw, pw_row = self._password_row("Password (min 8 chars, mixed)")
        self._confirm, cf_row = self._password_row("Confirm Password")

        for lbl_txt, widget in (("Name", self._name), ("Username", self._user)):
            l = QLabel(lbl_txt)
            l.setProperty("role", "muted")
            self.card_layout.addWidget(l)
            self.card_layout.addWidget(widget)

        l1 = QLabel("Password")
        l1.setProperty("role", "muted")
        self.card_layout.addWidget(l1)
        self.card_layout.addLayout(pw_row)

        l2 = QLabel("Confirm Password")
        l2.setProperty("role", "muted")
        self.card_layout.addWidget(l2)
        self.card_layout.addLayout(cf_row)

        self._submit = QPushButton("Create Administrator")
        self._submit.setProperty("variant", "primary")
        self._submit.setMinimumHeight(42)
        self._submit.setCursor(Qt.CursorShape.PointingHandCursor)
        self._submit.clicked.connect(self._do_create_admin)
        self._confirm.returnPressed.connect(self._do_create_admin)
        self.card_layout.addSpacing(6)
        self.card_layout.addWidget(self._submit)

    def _do_create_admin(self) -> None:
        self._err.hide()
        self._submit.setEnabled(False)
        self._submit.setText("Creating account...")
        try:
            self.services.auth.create_initial_administrator(
                self._name.text(), self._user.text(), self._pw.text(), self._confirm.text()
            )
            self.refresh_mode()
        except VAIError as exc:
            self._err.setText(exc.message)
            self._err.show()
            shake_widget(self.card)
            self._submit.setEnabled(True)
            self._submit.setText("Create Administrator")

    # ---- Unified VAI Login ---------------------------------------------
    def _build_login(self) -> None:
        self._add_brand_header("VAI Login", "Sign in with your university account")
        self._err = QLabel("")
        self._err.setProperty("role", "error")
        self._err.setWordWrap(True)
        self._err.hide()
        self.card_layout.addWidget(self._err)

        l_u = QLabel("Username")
        l_u.setProperty("role", "muted")
        self._user = QLineEdit()
        self._user.setPlaceholderText("Enter username")
        self.card_layout.addWidget(l_u)
        self.card_layout.addWidget(self._user)

        l_p = QLabel("Password")
        l_p.setProperty("role", "muted")
        self._pw, pw_row = self._password_row("Enter password")
        self.card_layout.addWidget(l_p)
        self.card_layout.addLayout(pw_row)

        self._submit = QPushButton("Sign In")
        self._submit.setProperty("variant", "primary")
        self._submit.setMinimumHeight(42)
        self._submit.setCursor(Qt.CursorShape.PointingHandCursor)
        self._submit.clicked.connect(self._do_login)
        self._pw.returnPressed.connect(self._do_login)
        self._user.returnPressed.connect(self._pw.setFocus)
        self.card_layout.addSpacing(8)
        self.card_layout.addWidget(self._submit)
        QTimer.singleShot(60, self._user.setFocus)

    def _do_login(self) -> None:
        self._err.hide()
        self._submit.setEnabled(False)
        self._submit.setText("Verifying...")
        QTimer.singleShot(80, self._finish_login)

    def _finish_login(self) -> None:
        try:
            principal = self.services.auth.login(self._user.text(), self._pw.text(), client="desktop")
            self._pw.clear()
            self.authenticated.emit(principal)
        except VAIError as exc:
            self._err.setText(exc.message)
            self._err.show()
            shake_widget(self.card)
            self._submit.setEnabled(True)
            self._submit.setText("Sign In")
