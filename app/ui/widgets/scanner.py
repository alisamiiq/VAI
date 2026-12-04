"""VAI SCANNER — centerpiece animated circular biometric scanner widget."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QTimer, Qt
from PySide6.QtGui import QColor, QConicalGradient, QFont, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.ui.theme import DARK_GLASS, ThemePalette


class ScannerWidget(QWidget):
    """Animated circular biometric scanner with Ready, Scanning, Success, Warning and Error states."""

    STATE_COLORS = {
        "ready": "#38BDF8",      # Cyan
        "scanning": "#A78BFA",   # Violet
        "success": "#34D399",    # Emerald
        "warning": "#FBBF24",    # Amber (duplicate / wrong section)
        "error": "#F87171",      # Red (student not found)
        "idle": "#64748B",       # Silver
    }

    def __init__(self, palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self._state = "idle"
        self._headline = "Select a Lecture"
        self._subline = "Start a lecture session to activate VAI Scanner"
        self._t = 0.0
        self._scan_y = 0.0
        self._pulse = 0.0
        self.setMinimumSize(320, 320)

        self._timer = QTimer(self)
        self._timer.setInterval(24)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def set_state(self, state: str, headline: str, subline: str = "") -> None:
        self._state = state
        self._headline = headline
        self._subline = subline
        self._pulse = 1.0
        self.update()

    def _tick(self) -> None:
        if not self.isVisible():
            return
        speed = 0.09 if self._state == "scanning" else 0.032
        self._t += speed
        self._scan_y = (math.sin(self._t * (2.6 if self._state == "scanning" else 1.2)) + 1.0) * 0.5
        if self._pulse > 0.0:
            self._pulse = max(0.0, self._pulse - 0.025)
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        cx, cy = w / 2.0, h * 0.44
        radius = min(w, h) * 0.30
        color = QColor(self.STATE_COLORS.get(self._state, "#38BDF8"))

        # 1. Ambient radial glow
        glow = QRadialGradient(cx, cy, radius * 1.95)
        glow.setColorAt(0.0, QColor(color.red(), color.green(), color.blue(), 68 if self._state != "idle" else 22))
        glow.setColorAt(0.55, QColor(color.red(), color.green(), color.blue(), 18))
        glow.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(glow)
        p.drawEllipse(QPointF(cx, cy), radius * 1.95, radius * 1.95)

        # 2. Expanding radar waves
        if self._state in ("ready", "scanning", "success"):
            for i in range(3):
                phase = (self._t * 0.35 + i / 3.0) % 1.0
                r_wave = radius * (1.02 + phase * 0.65)
                alpha = int((1.0 - phase) * (110 if self._state == "scanning" else 65))
                p.setPen(QPen(QColor(color.red(), color.green(), color.blue(), alpha), 1.4))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(QPointF(cx, cy), r_wave, r_wave)

        # Impact pulse ring on state transition
        if self._pulse > 0.01:
            pr = radius * (1.0 + (1.0 - self._pulse) * 0.7)
            p.setPen(QPen(QColor(color.red(), color.green(), color.blue(), int(self._pulse * 180)), 2.5))
            p.drawEllipse(QPointF(cx, cy), pr, pr)

        # 3. Frosted core disc
        disc_bg = QColor(17, 24, 39, 210) if self._palette.is_dark else QColor(255, 255, 255, 225)
        p.setBrush(disc_bg)
        p.setPen(QPen(QColor(color.red(), color.green(), color.blue(), 120), 1.6))
        p.drawEllipse(QPointF(cx, cy), radius, radius)

        # 4. Rotating precision sweep arc
        conical = QConicalGradient(cx, cy, -math.degrees(self._t * 2.1))
        conical.setColorAt(0.0, QColor(color.red(), color.green(), color.blue(), 235))
        conical.setColorAt(0.28, QColor(color.red(), color.green(), color.blue(), 40))
        conical.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
        p.setPen(QPen(conical, 3.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.setBrush(Qt.BrushStyle.NoBrush)
        arc_rect = QRectF(cx - radius - 6, cy - radius - 6, (radius + 6) * 2, (radius + 6) * 2)
        p.drawEllipse(arc_rect)

        # 5. Biometric concentric fingerprint ridges inside the disc
        p.save()
        p.setBrush(Qt.BrushStyle.NoBrush)
        ridge_col = QColor(color.red(), color.green(), color.blue(), 195 if self._state != "idle" else 90)
        p.setPen(QPen(ridge_col, 2.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for k, frac in enumerate((0.20, 0.34, 0.48, 0.62)):
            rr = radius * frac
            start_ang = (25 + k * 28) * 16
            span_ang = (240 + (k % 2) * 35) * 16
            p.drawArc(QRectF(cx - rr, cy - rr * 1.08, rr * 2, rr * 2.16), start_ang, span_ang)
        p.restore()

        # 6. Moving laser scan line + light sweep
        if self._state in ("ready", "scanning"):
            ly = cy - radius * 0.72 + self._scan_y * (radius * 1.44)
            half_chord = math.sqrt(max(0.0, (radius * 0.88) ** 2 - (ly - cy) ** 2))
            sweep = QLinearGradient(cx, ly - 16, cx, ly + 16)
            sweep.setColorAt(0.0, QColor(color.red(), color.green(), color.blue(), 0))
            sweep.setColorAt(0.5, QColor(color.red(), color.green(), color.blue(), 110))
            sweep.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(sweep)
            p.drawRect(QRectF(cx - half_chord, ly - 14, half_chord * 2, 28))

            line_grad = QLinearGradient(cx - half_chord, ly, cx + half_chord, ly)
            line_grad.setColorAt(0.0, QColor(color.red(), color.green(), color.blue(), 0))
            line_grad.setColorAt(0.5, QColor(255, 255, 255, 235))
            line_grad.setColorAt(1.0, QColor(color.red(), color.green(), color.blue(), 0))
            p.setPen(QPen(line_grad, 2.2))
            p.drawLine(QPointF(cx - half_chord, ly), QPointF(cx + half_chord, ly))

        # 7. Orbiting micro-particles
        if self._state != "idle":
            p.setPen(Qt.PenStyle.NoPen)
            for idx in range(6):
                ang = self._t * 0.85 + idx * (math.tau / 6.0)
                pr = radius * 1.24 + 5 * math.sin(self._t * 2 + idx)
                px = cx + math.cos(ang) * pr
                py = cy + math.sin(ang) * pr
                p.setBrush(QColor(color.red(), color.green(), color.blue(), 150))
                p.drawEllipse(QPointF(px, py), 2.3, 2.3)

        # 8. Status text below the ring
        ty = cy + radius + 24
        p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        p.setPen(color if self._state != "idle" else QColor(self._palette.text_primary))
        p.drawText(QRectF(16, ty, w - 32, 28), Qt.AlignmentFlag.AlignCenter, self._headline)

        if self._subline:
            p.setFont(QFont("Segoe UI", 10))
            p.setPen(QColor(self._palette.text_muted))
            p.drawText(QRectF(20, ty + 28, w - 40, 22), Qt.AlignmentFlag.AlignCenter, self._subline)
