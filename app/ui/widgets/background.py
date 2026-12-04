"""Dynamic ambient background: Graphite/Frosted base, drifting Cyan & Violet aurora, subtle grid and soft particles."""
from __future__ import annotations

import math
import random

from PySide6.QtCore import QPointF, QTimer, Qt
from PySide6.QtGui import QColor, QLinearGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QWidget

from app.ui.theme import DARK_GLASS, ThemePalette


class DynamicBackground(QWidget):
    """GPU-friendly ambient canvas painted at ~30 FPS behind the glass layers."""

    def __init__(self, palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self._t = 0.0
        rng = random.Random(42)
        self._particles = [
            (rng.random(), rng.random(), rng.uniform(1.2, 2.8), rng.uniform(0.0002, 0.0006), rng.uniform(0, 6.28))
            for _ in range(28)
        ]
        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)
        self._timer.start()

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def _tick(self) -> None:
        if not self.isVisible():
            return
        self._t += 0.012
        self.update()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if w <= 0 or h <= 0:
            return

        # 1. Base graphite / frosted gradient
        base = QLinearGradient(0, 0, w, h)
        if self._palette.is_dark:
            base.setColorAt(0.0, QColor("#07090F"))
            base.setColorAt(0.5, QColor("#0C1019"))
            base.setColorAt(1.0, QColor("#090C14"))
        else:
            base.setColorAt(0.0, QColor("#EEF3F9"))
            base.setColorAt(0.5, QColor("#E7EFF8"))
            base.setColorAt(1.0, QColor("#F3F6FB"))
        p.fillRect(self.rect(), base)

        # 2. Slow-drifting Aurora orbs (Cyan + Violet + subtle Emerald)
        orbs = [
            (0.22 + 0.08 * math.sin(self._t * 0.7), 0.20 + 0.07 * math.cos(self._t * 0.5),
             0.46, QColor(56, 189, 248, 38 if self._palette.is_dark else 34)),
            (0.78 + 0.07 * math.cos(self._t * 0.6), 0.28 + 0.08 * math.sin(self._t * 0.4),
             0.48, QColor(167, 139, 250, 34 if self._palette.is_dark else 28)),
            (0.52 + 0.09 * math.sin(self._t * 0.35 + 1.5), 0.85 + 0.05 * math.cos(self._t * 0.45),
             0.42, QColor(52, 211, 153, 22 if self._palette.is_dark else 20)),
        ]
        for cx_f, cy_f, r_f, col in orbs:
            cx, cy = cx_f * w, cy_f * h
            rad = max(w, h) * r_f
            grad = QRadialGradient(cx, cy, rad)
            grad.setColorAt(0.0, col)
            grad.setColorAt(0.55, QColor(col.red(), col.green(), col.blue(), col.alpha() // 3))
            grad.setColorAt(1.0, QColor(col.red(), col.green(), col.blue(), 0))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(grad)
            p.drawEllipse(QPointF(cx, cy), rad, rad)

        # 3. Ultra-subtle architectural grid
        grid_col = QColor(148, 163, 184, 14 if self._palette.is_dark else 16)
        p.setPen(QPen(grid_col, 1.0))
        step = 56
        for x in range(0, w, step):
            p.drawLine(x, 0, x, h)
        for y in range(0, h, step):
            p.drawLine(0, y, w, y)

        # 4. Soft ambient particles
        p.setPen(Qt.PenStyle.NoPen)
        for px, py, size, speed, phase in self._particles:
            x = ((px + self._t * speed * 12) % 1.0) * w
            y = ((py - self._t * speed * 18) % 1.0) * h
            alpha = int((0.25 + 0.25 * math.sin(self._t * 2.0 + phase)) * (130 if self._palette.is_dark else 90))
            c = QColor(56, 189, 248, alpha) if phase < 3.1 else QColor(167, 139, 250, alpha)
            p.setBrush(c)
            p.drawEllipse(QPointF(x, y), size, size)
