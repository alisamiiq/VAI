"""Motion design utilities: fade, slide, staggered entrance, animated counters and toasts."""
from __future__ import annotations

from PySide6.QtCore import (
    QEasingCurve, QParallelAnimationGroup, QPoint, QPropertyAnimation, QSequentialAnimationGroup,
    Qt, QTimer, Property,
)
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsOpacityEffect, QHBoxLayout, QLabel, QWidget


def fade_in(widget: QWidget, duration: int = 240, delay: int = 0) -> QPropertyAnimation:
    eff = widget.graphicsEffect()
    if not isinstance(eff, QGraphicsOpacityEffect):
        eff = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(eff)
    eff.setOpacity(0.0)
    anim = QPropertyAnimation(eff, b"opacity", widget)
    anim.setDuration(duration)
    anim.setStartValue(0.0)
    anim.setEndValue(1.0)
    anim.setEasingCurve(QEasingCurve.Type.OutCubic)
    if delay > 0:
        QTimer.singleShot(delay, anim.start)
    else:
        anim.start()
    widget._vai_fade = anim  # keep alive
    return anim


def slide_fade_in(widget: QWidget, dx: int = 0, dy: int = 18, duration: int = 260, delay: int = 0) -> None:
    eff = widget.graphicsEffect()
    if not isinstance(eff, QGraphicsOpacityEffect):
        eff = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(eff)
    eff.setOpacity(0.0)

    def _run() -> None:
        end_pos = widget.pos()
        start_pos = QPoint(end_pos.x() + dx, end_pos.y() + dy)
        group = QParallelAnimationGroup(widget)
        a_op = QPropertyAnimation(eff, b"opacity", group)
        a_op.setDuration(duration)
        a_op.setStartValue(0.0)
        a_op.setEndValue(1.0)
        a_op.setEasingCurve(QEasingCurve.Type.OutCubic)
        a_pos = QPropertyAnimation(widget, b"pos", group)
        a_pos.setDuration(duration)
        a_pos.setStartValue(start_pos)
        a_pos.setEndValue(end_pos)
        a_pos.setEasingCurve(QEasingCurve.Type.OutCubic)
        group.addAnimation(a_op)
        group.addAnimation(a_pos)
        group.start()
        widget._vai_motion = group

    if delay > 0:
        QTimer.singleShot(delay, _run)
    else:
        QTimer.singleShot(0, _run)


def stagger_widgets(widgets: list[QWidget], step_ms: int = 45, dy: int = 16) -> None:
    for idx, w in enumerate(widgets):
        slide_fade_in(w, dy=dy, duration=280, delay=idx * step_ms)


def shake_widget(widget: QWidget, amplitude: int = 8) -> None:
    origin = widget.pos()
    seq = QSequentialAnimationGroup(widget)
    for offset in (amplitude, -amplitude, amplitude // 2, -amplitude // 2, 0):
        a = QPropertyAnimation(widget, b"pos", seq)
        a.setDuration(42)
        a.setEndValue(QPoint(origin.x() + offset, origin.y()))
        seq.addAnimation(a)
    seq.start()
    widget._vai_shake = seq


class AnimatedCounterLabel(QLabel):
    """Smooth count-up numeric label for Dashboard KPIs."""

    def __init__(self, suffix: str = "", decimals: int = 0, parent: QWidget | None = None) -> None:
        super().__init__("0" + suffix, parent)
        self._value = 0.0
        self._suffix = suffix
        self._decimals = decimals
        self.setProperty("role", "kpi-value")

    def _get_val(self) -> float:
        return self._value

    def _set_val(self, v: float) -> None:
        self._value = v
        if self._decimals > 0:
            self.setText(f"{v:.{self._decimals}f}{self._suffix}")
        else:
            self.setText(f"{int(round(v)):,}{self._suffix}")

    counter_value = Property(float, _get_val, _set_val)

    def animate_to(self, target: float, duration: int = 620) -> None:
        anim = QPropertyAnimation(self, b"counter_value", self)
        anim.setDuration(duration)
        anim.setStartValue(0.0)
        anim.setEndValue(float(target))
        anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        anim.start()
        self._anim = anim


class ToastBanner(QWidget):
    """Floating glass toast notification with slide-in / fade-out motion."""

    def __init__(self, parent: QWidget, message: str, accent: str = "#38BDF8", dark: bool = True) -> None:
        super().__init__(parent)
        self._accent = accent
        self._dark = dark
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(16, 11, 18, 11)
        dot = QLabel("●")
        dot.setStyleSheet(f"color: {accent}; font-size: 10px;")
        lbl = QLabel(message)
        lbl.setStyleSheet(f"color: {'#F8FAFC' if dark else '#0F172A'}; font-weight: 600; font-size: 13px;")
        lay.addWidget(dot)
        lay.addWidget(lbl)
        self.adjustSize()

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        path = QPainterPath()
        path.addRoundedRect(self.rect().adjusted(1, 1, -1, -1), 12, 12)
        bg = QColor(15, 21, 33, 238) if self._dark else QColor(255, 255, 255, 244)
        p.fillPath(path, bg)
        p.setPen(QPen(QColor(self._accent), 1.2))
        p.drawPath(path)

    @classmethod
    def show_toast(cls, parent: QWidget, message: str, accent: str = "#38BDF8", dark: bool = True,
                   duration_ms: int = 2800) -> None:
        toast = cls(parent, message, accent=accent, dark=dark)
        x = max(16, parent.width() - toast.width() - 28)
        y = parent.height() - toast.height() - 26
        toast.move(x, y + 20)
        toast.show()
        toast.raise_()
        eff = QGraphicsOpacityEffect(toast)
        toast.setGraphicsEffect(eff)
        eff.setOpacity(0.0)

        enter = QParallelAnimationGroup(toast)
        a_op = QPropertyAnimation(eff, b"opacity", enter)
        a_op.setDuration(220)
        a_op.setStartValue(0.0)
        a_op.setEndValue(1.0)
        a_pos = QPropertyAnimation(toast, b"pos", enter)
        a_pos.setDuration(220)
        a_pos.setStartValue(QPoint(x, y + 20))
        a_pos.setEndValue(QPoint(x, y))
        a_pos.setEasingCurve(QEasingCurve.Type.OutCubic)
        enter.addAnimation(a_op)
        enter.addAnimation(a_pos)
        enter.start()
        toast._enter = enter

        def _dismiss() -> None:
            out = QPropertyAnimation(eff, b"opacity", toast)
            out.setDuration(240)
            out.setStartValue(1.0)
            out.setEndValue(0.0)
            out.finished.connect(toast.deleteLater)
            out.start()
            toast._out = out

        QTimer.singleShot(duration_ms, _dismiss)
