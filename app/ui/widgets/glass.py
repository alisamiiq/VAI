"""Glassmorphism primitives: GlassCard, LogoWidget, StatusBadge, EmptyState, GlassDialog, ShimmerSkeleton."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (
    QDialog, QFrame, QGraphicsOpacityEffect, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget,
)

from app.ui.icons import draw_vai_logo, render_icon
from app.ui.theme import DARK_GLASS, ThemePalette


class GlassCard(QFrame):
    """Layered frosted glass card with specular top highlight and hover glow."""

    def __init__(self, palette: ThemePalette = DARK_GLASS, radius: int = 16, hover_glow: bool = False,
                 accent: str | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self._radius = radius
        self._hover_glow = hover_glow
        self._accent = accent
        self._hovered = False
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def enterEvent(self, event) -> None:
        if self._hover_glow:
            self._hovered = True
            self.update()
        super().enterEvent(event)

    def leaveEvent(self, event) -> None:
        if self._hover_glow:
            self._hovered = False
            self.update()
        super().leaveEvent(event)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        path = QPainterPath()
        path.addRoundedRect(r, self._radius, self._radius)

        # Frosted gradient fill
        grad = QLinearGradient(0, r.top(), 0, r.bottom())
        if self._palette.is_dark:
            a1 = 212 if self._hovered else 182
            a2 = 175 if self._hovered else 150
            grad.setColorAt(0.0, QColor(28, 36, 52, a1))
            grad.setColorAt(1.0, QColor(15, 20, 31, a2))
        else:
            a1 = 236 if self._hovered else 206
            a2 = 212 if self._hovered else 180
            grad.setColorAt(0.0, QColor(255, 255, 255, a1))
            grad.setColorAt(1.0, QColor(241, 246, 252, a2))
        p.fillPath(path, grad)

        # Subtle specular top highlight
        p.save()
        p.setClipPath(path)
        hl = QLinearGradient(r.left(), r.top(), r.right(), r.top())
        hl.setColorAt(0.0, QColor(255, 255, 255, 0))
        hl.setColorAt(0.5, QColor(255, 255, 255, 42 if self._palette.is_dark else 160))
        hl.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.setPen(QPen(hl, 1.2))
        p.drawLine(r.topLeft() + (r.topRight() - r.topLeft()) * 0.08,
                   r.topLeft() + (r.topRight() - r.topLeft()) * 0.92)
        p.restore()

        # Border
        if self._hovered and self._accent:
            bcol = QColor(self._accent)
            bcol.setAlpha(155)
        elif self._hovered:
            bcol = QColor(56, 189, 248, 120)
        else:
            bcol = QColor(226, 232, 240, 28) if self._palette.is_dark else QColor(15, 23, 42, 24)
        p.setPen(QPen(bcol, 1.0))
        p.drawPath(path)


class LogoWidget(QWidget):
    """Vector VAI logo widget."""

    def __init__(self, height: int = 36, palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self.setFixedSize(int(height * 2.7), height)

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        draw_vai_logo(p, QRectF(self.rect()), self._palette.cyan, self._palette.violet, self._palette.text_primary)


class StatusBadge(QLabel):
    """Minimal pill badge for statuses (Present, Late, Absent, Active, etc.)."""

    _COLORS = {
        "present": ("#34D399", "rgba(52, 211, 153, 34)"),
        "active": ("#34D399", "rgba(52, 211, 153, 34)"),
        "success": ("#34D399", "rgba(52, 211, 153, 34)"),
        "late": ("#FBBF24", "rgba(251, 191, 36, 34)"),
        "scheduled": ("#38BDF8", "rgba(56, 189, 248, 34)"),
        "absent": ("#F87171", "rgba(248, 113, 113, 34)"),
        "failure": ("#F87171", "rgba(248, 113, 113, 34)"),
        "disabled": ("#F87171", "rgba(248, 113, 113, 34)"),
        "suspended": ("#FBBF24", "rgba(251, 191, 36, 34)"),
        "closed": ("#94A3B8", "rgba(148, 163, 184, 30)"),
    }

    def __init__(self, text: str, kind: str | None = None, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        fg, bg = self._COLORS.get((kind or text).lower(), ("#38BDF8", "rgba(56, 189, 248, 30)"))
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet(
            f"background: {bg}; color: {fg}; border: 1px solid {fg};"
            "border-radius: 10px; padding: 2px 10px; font-size: 11px; font-weight: 700;"
        )


class EmptyState(GlassCard):
    """Glass empty state with vector icon, title, subtitle and optional action button."""

    def __init__(self, icon_name: str, title: str, subtitle: str, action_text: str | None = None,
                 on_action=None, palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(palette=palette, radius=16, parent=parent)
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(10)
        lay.setContentsMargins(32, 42, 32, 42)

        icon_lbl = QLabel()
        icon_lbl.setPixmap(render_icon(icon_name, palette.cyan, 40, 1.5).pixmap(40, 40))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(icon_lbl)

        t_lbl = QLabel(title)
        t_lbl.setProperty("role", "section")
        t_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(t_lbl)

        s_lbl = QLabel(subtitle)
        s_lbl.setProperty("role", "muted")
        s_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        s_lbl.setWordWrap(True)
        lay.addWidget(s_lbl)

        if action_text and on_action:
            btn = QPushButton(action_text)
            btn.setProperty("variant", "primary")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(on_action)
            lay.addSpacing(6)
            lay.addWidget(btn, alignment=Qt.AlignmentFlag.AlignCenter)


class GlassDialog(QDialog):
    """Frameless animated glass modal dialog."""

    def __init__(self, title: str, palette: ThemePalette = DARK_GLASS, width: int = 460,
                 parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self.setModal(True)
        self.setWindowFlags(Qt.WindowType.Dialog | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumWidth(width)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 10)
        self.container = GlassCard(palette=palette, radius=18)
        outer.addWidget(self.container)

        self.body_layout = QVBoxLayout(self.container)
        self.body_layout.setContentsMargins(24, 20, 24, 22)
        self.body_layout.setSpacing(14)

        hdr = QHBoxLayout()
        t = QLabel(title)
        t.setProperty("role", "section")
        t.setStyleSheet("font-size: 17px; font-weight: 700;")
        close_btn = QPushButton()
        close_btn.setIcon(render_icon("close", palette.text_muted, 16))
        close_btn.setFixedSize(30, 30)
        close_btn.setProperty("variant", "ghost")
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.clicked.connect(self.reject)
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(close_btn)
        self.body_layout.addLayout(hdr)

        self.error_label = QLabel("")
        self.error_label.setProperty("role", "error")
        self.error_label.setWordWrap(True)
        self.error_label.hide()
        self.body_layout.addWidget(self.error_label)

    def show_error(self, msg: str) -> None:
        self.error_label.setText(msg)
        self.error_label.show()

    def clear_error(self) -> None:
        self.error_label.hide()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        eff = QGraphicsOpacityEffect(self.container)
        self.container.setGraphicsEffect(eff)
        anim = QPropertyAnimation(eff, b"opacity", self)
        anim.setDuration(200)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._fade = anim


class ShimmerSkeleton(QWidget):
    """Animated glass shimmer placeholder while loading data."""

    def __init__(self, height: int = 24, radius: int = 10, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setFixedHeight(height)
        self._radius = radius
        self._phase = -0.5
        self._timer = QTimer(self)
        self._timer.setInterval(30)
        self._timer.timeout.connect(self._step)
        self._timer.start()

    def _step(self) -> None:
        self._phase = -0.5 if self._phase > 1.5 else self._phase + 0.035
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(QRectF(self.rect()), self._radius, self._radius)
        g = QLinearGradient(self.width() * (self._phase - 0.3), 0, self.width() * (self._phase + 0.3), 0)
        g.setColorAt(0.0, QColor(148, 163, 184, 22))
        g.setColorAt(0.5, QColor(148, 163, 184, 58))
        g.setColorAt(1.0, QColor(148, 163, 184, 22))
        p.fillPath(path, g)


class DeveloperCreditBadge(QWidget):
    """Understated luxury frosted-glass developer credit pill: developed By :: Ali Sami - علي سامي."""

    TEXT = "developed By :: Ali Sami - علي سامي"

    def __init__(self, palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self._phase = -0.6
        self.setFixedHeight(34)
        self.setMinimumWidth(280)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._timer = QTimer(self)
        self._timer.setInterval(45)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def _tick(self) -> None:
        self._phase = -0.6 if self._phase > 2.2 else self._phase + 0.02
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        radius = r.height() / 2.0

        pill = QPainterPath()
        pill.addRoundedRect(r, radius, radius)

        # Frosted crystal surface
        bg = QLinearGradient(r.left(), r.top(), r.right(), r.bottom())
        if self._palette.is_dark:
            bg.setColorAt(0.0, QColor(255, 255, 255, 24))
            bg.setColorAt(1.0, QColor(255, 255, 255, 10))
        else:
            bg.setColorAt(0.0, QColor(255, 255, 255, 200))
            bg.setColorAt(1.0, QColor(248, 250, 252, 165))
        p.fillPath(pill, bg)

        # Delicate moving specular sheen
        p.save()
        p.setClipPath(pill)
        sheen = QLinearGradient(r.width() * (self._phase - 0.28), 0, r.width() * (self._phase + 0.28), 0)
        peak = 42 if self._palette.is_dark else 160
        sheen.setColorAt(0.0, QColor(255, 255, 255, 0))
        sheen.setColorAt(0.5, QColor(255, 255, 255, peak))
        sheen.setColorAt(1.0, QColor(255, 255, 255, 0))
        p.fillPath(pill, sheen)
        p.restore()

        # Crisp hairline glass border + specular top edge
        border = QColor(255, 255, 255, 44) if self._palette.is_dark else QColor(255, 255, 255, 235)
        p.setPen(QPen(border, 1.0))
        p.drawPath(pill)
        p.setPen(QPen(QColor(255, 255, 255, 76 if self._palette.is_dark else 255), 1.0))
        p.drawLine(r.left() + radius, r.top() + 0.8, r.right() - radius, r.top() + 0.8)

        # Clean monochrome typography (LTR-isolated)
        font = QFont()
        font.setPointSize(9)
        font.setWeight(QFont.Weight.DemiBold)
        p.setFont(font)
        p.setPen(QColor(241, 245, 249, 226) if self._palette.is_dark else QColor(15, 23, 42, 210))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, "\u2066" + self.TEXT + "\u2069")

