"""Short cinematic VAI splash screen with progressive logo & title reveal."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer, Signal
from PySide6.QtWidgets import QGraphicsOpacityEffect, QLabel, QVBoxLayout, QWidget

from app.ui.theme import DARK_GLASS, ThemePalette
from app.ui.widgets.background import DynamicBackground
from app.ui.widgets.glass import LogoWidget


class SplashScreen(QWidget):
    finished = Signal()

    def __init__(self, palette: ThemePalette = DARK_GLASS) -> None:
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setFixedSize(560, 340)

        self._bg = DynamicBackground(palette, self)
        self._bg.setGeometry(self.rect())

        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(14)

        self.logo = LogoWidget(height=74, palette=palette)
        self.subtitle = QLabel("Verified Attendance Intelligence")
        self.subtitle.setStyleSheet(
            f"color: {palette.text_secondary}; font-size: 14px; letter-spacing: 3.2px; font-weight: 500;"
        )
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.status = QLabel("Initializing secure workspace...")
        self.status.setStyleSheet(f"color: {palette.text_muted}; font-size: 11px; letter-spacing: 1px;")
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lay.addWidget(self.logo, alignment=Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.subtitle)
        lay.addSpacing(12)
        lay.addWidget(self.status)
        credit = QLabel("تطوير وهندسة النظام · علي سامي مهنا الحسيني")
        credit.setStyleSheet(f"color: {palette.text_muted}; font-size: 11px; margin-top: 8px;")
        credit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(credit)

        self._op_logo = QGraphicsOpacityEffect(self.logo)
        self._op_logo.setOpacity(0.0)
        self.logo.setGraphicsEffect(self._op_logo)

        self._op_sub = QGraphicsOpacityEffect(self.subtitle)
        self._op_sub.setOpacity(0.0)
        self.subtitle.setGraphicsEffect(self._op_sub)

        self._op_status = QGraphicsOpacityEffect(self.status)
        self._op_status.setOpacity(0.0)
        self.status.setGraphicsEffect(self._op_status)

    def start(self) -> None:
        self.show()
        self._anim(self._op_logo, 0.0, 1.0, 520)
        QTimer.singleShot(340, lambda: self._anim(self._op_sub, 0.0, 1.0, 480))
        QTimer.singleShot(620, lambda: self._anim(self._op_status, 0.0, 1.0, 320))
        QTimer.singleShot(1450, self._close_out)

    def _anim(self, effect: QGraphicsOpacityEffect, a: float, b: float, ms: int):
        anim = QPropertyAnimation(effect, b"opacity", self)
        anim.setDuration(ms)
        anim.setStartValue(a)
        anim.setEndValue(b)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        return anim

    def _close_out(self) -> None:
        self.close()
        self.finished.emit()
