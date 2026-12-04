"""Custom animated glass-compatible charts (Line/Area and Bar)."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPointF, QPropertyAnimation, QRectF, Qt, Property
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QWidget

from app.ui.theme import DARK_GLASS, ThemePalette


class _AnimatedChart(QWidget):
    def __init__(self, palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._palette = palette
        self._data: list[dict] = []
        self._progress = 1.0
        self.setMinimumHeight(185)

    def _get_progress(self) -> float:
        return self._progress

    def _set_progress(self, v: float) -> None:
        self._progress = v
        self.update()

    progress = Property(float, _get_progress, _set_progress)

    def set_palette(self, palette: ThemePalette) -> None:
        self._palette = palette
        self.update()

    def set_data(self, items: list[dict], animate: bool = True) -> None:
        self._data = items or []
        if animate:
            anim = QPropertyAnimation(self, b"progress", self)
            anim.setDuration(680)
            anim.setStartValue(0.0)
            anim.setEndValue(1.0)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            anim.start()
            self._anim = anim
        else:
            self._progress = 1.0
            self.update()


class LineAreaChart(_AnimatedChart):
    """Smooth gradient line + area chart for daily / weekly attendance rates."""

    def __init__(self, accent: str | None = None, palette: ThemePalette = DARK_GLASS,
                 parent: QWidget | None = None) -> None:
        super().__init__(palette=palette, parent=parent)
        self._accent = accent

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        ml, mr, mt, mb = 36, 16, 16, 28
        pw, ph = max(1, w - ml - mr), max(1, h - mt - mb)
        accent = QColor(self._accent or self._palette.cyan)

        # Horizontal grid + axis labels
        p.setFont(QFont("Segoe UI", 8))
        for pct in (0, 25, 50, 75, 100):
            y = mt + ph * (1.0 - pct / 100.0)
            p.setPen(QPen(QColor(148, 163, 184, 24 if self._palette.is_dark else 30), 1))
            p.drawLine(QPointF(ml, y), QPointF(w - mr, y))
            p.setPen(QColor(self._palette.text_muted))
            p.drawText(QRectF(0, y - 8, ml - 6, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{pct}%")

        if not self._data:
            p.setPen(QColor(self._palette.text_muted))
            p.drawText(QRectF(ml, mt, pw, ph), Qt.AlignmentFlag.AlignCenter, "No attendance data yet")
            return

        n = len(self._data)
        pts: list[QPointF] = []
        for i, item in enumerate(self._data):
            x = ml + (pw * i / max(1, n - 1)) if n > 1 else ml + pw / 2.0
            val = max(0.0, min(100.0, float(item.get("value", 0.0)))) * self._progress
            y = mt + ph * (1.0 - val / 100.0)
            pts.append(QPointF(x, y))

        line_path = QPainterPath(pts[0])
        for i in range(1, len(pts)):
            mid_x = (pts[i - 1].x() + pts[i].x()) / 2.0
            line_path.cubicTo(QPointF(mid_x, pts[i - 1].y()), QPointF(mid_x, pts[i].y()), pts[i])

        area_path = QPainterPath(line_path)
        area_path.lineTo(QPointF(pts[-1].x(), mt + ph))
        area_path.lineTo(QPointF(pts[0].x(), mt + ph))
        area_path.closeSubpath()

        fill = QLinearGradient(0, mt, 0, mt + ph)
        fill.setColorAt(0.0, QColor(accent.red(), accent.green(), accent.blue(), 80))
        fill.setColorAt(1.0, QColor(accent.red(), accent.green(), accent.blue(), 0))
        p.fillPath(area_path, fill)

        p.setPen(QPen(accent, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.drawPath(line_path)

        # Nodes & X labels
        step = max(1, n // 7)
        for i, pt in enumerate(pts):
            p.setBrush(accent)
            p.setPen(QPen(QColor(self._palette.bg_base), 1.5))
            p.drawEllipse(pt, 3.2, 3.2)
            if i % step == 0 or i == n - 1:
                p.setPen(QColor(self._palette.text_muted))
                p.drawText(QRectF(pt.x() - 28, h - mb + 4, 56, 20), Qt.AlignmentFlag.AlignCenter,
                           str(self._data[i].get("label", "")))


class BarChart(_AnimatedChart):
    """Rounded glass gradient bar chart for sections, subjects and student monthly history."""

    def __init__(self, start_color: str | None = None, end_color: str | None = None,
                 palette: ThemePalette = DARK_GLASS, parent: QWidget | None = None) -> None:
        super().__init__(palette=palette, parent=parent)
        self._c1 = start_color
        self._c2 = end_color

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        ml, mr, mt, mb = 36, 14, 18, 28
        pw, ph = max(1, w - ml - mr), max(1, h - mt - mb)

        p.setFont(QFont("Segoe UI", 8))
        for pct in (0, 50, 100):
            y = mt + ph * (1.0 - pct / 100.0)
            p.setPen(QPen(QColor(148, 163, 184, 24 if self._palette.is_dark else 30), 1))
            p.drawLine(QPointF(ml, y), QPointF(w - mr, y))
            p.setPen(QColor(self._palette.text_muted))
            p.drawText(QRectF(0, y - 8, ml - 6, 16), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{pct}%")

        if not self._data:
            p.setPen(QColor(self._palette.text_muted))
            p.drawText(QRectF(ml, mt, pw, ph), Qt.AlignmentFlag.AlignCenter, "No data available")
            return

        n = len(self._data)
        slot = pw / max(1, n)
        bar_w = min(38.0, max(12.0, slot * 0.52))
        c1 = QColor(self._c1 or self._palette.cyan)
        c2 = QColor(self._c2 or self._palette.violet)

        for i, item in enumerate(self._data):
            val = max(0.0, min(100.0, float(item.get("value", 0.0))))
            bh = ph * (val / 100.0) * self._progress
            cx = ml + slot * (i + 0.5)
            bx = cx - bar_w / 2.0
            by = mt + ph - bh

            if bh > 1.5:
                rect = QRectF(bx, by, bar_w, bh)
                grad = QLinearGradient(bx, by, bx, mt + ph)
                grad.setColorAt(0.0, c1)
                grad.setColorAt(1.0, QColor(c2.red(), c2.green(), c2.blue(), 170))
                path = QPainterPath()
                path.addRoundedRect(rect, 6, 6)
                p.fillPath(path, grad)

                if self._progress > 0.7:
                    p.setPen(QColor(self._palette.text_secondary))
                    p.drawText(QRectF(cx - 24, by - 16, 48, 14), Qt.AlignmentFlag.AlignCenter, f"{val:.0f}%")

            p.setPen(QColor(self._palette.text_muted))
            p.drawText(QRectF(cx - slot / 2.0, h - mb + 4, slot, 20), Qt.AlignmentFlag.AlignCenter,
                       str(item.get("label", ""))[:10])
