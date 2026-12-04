"""Minimal geometric vector icons and the VAI brand mark (zero emojis)."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap


def render_icon(name: str, color: str = "#CBD5E1", size: int = 20, stroke: float = 1.7) -> QIcon:
    pm = QPixmap(size, size)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(color), stroke, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)

    s = float(size)
    u = s / 24.0

    def pt(x: float, y: float) -> QPointF:
        return QPointF(x * u, y * u)

    if name == "dashboard":
        for rx, ry, rw, rh in ((3, 3, 8, 8), (13, 3, 8, 5), (13, 10, 8, 11), (3, 13, 8, 8)):
            p.drawRoundedRect(QRectF(rx * u, ry * u, rw * u, rh * u), 2 * u, 2 * u)
    elif name == "students":
        p.drawEllipse(QRectF(7 * u, 3.5 * u, 6 * u, 6 * u))
        path = QPainterPath(pt(3, 20))
        path.cubicTo(pt(3, 15.5), pt(6.5, 13.5), pt(10, 13.5))
        path.cubicTo(pt(13.5, 13.5), pt(17, 15.5), pt(17, 20))
        p.drawPath(path)
        p.drawEllipse(QRectF(15.5 * u, 5 * u, 4.5 * u, 4.5 * u))
        p2 = QPainterPath(pt(17.5, 13.8))
        p2.cubicTo(pt(19.8, 14.3), pt(21.2, 16), pt(21.2, 19.5))
        p.drawPath(p2)
    elif name == "subjects":
        p.drawRoundedRect(QRectF(4 * u, 3 * u, 16 * u, 18 * u), 2.5 * u, 2.5 * u)
        p.drawLine(pt(8, 3), pt(8, 21))
        p.drawLine(pt(11, 8.5), pt(17, 8.5))
        p.drawLine(pt(11, 13), pt(17, 13))
    elif name == "sections":
        p.drawRoundedRect(QRectF(3.5 * u, 4 * u, 7 * u, 7 * u), 1.8 * u, 1.8 * u)
        p.drawRoundedRect(QRectF(13.5 * u, 4 * u, 7 * u, 7 * u), 1.8 * u, 1.8 * u)
        p.drawRoundedRect(QRectF(3.5 * u, 13.5 * u, 7 * u, 7 * u), 1.8 * u, 1.8 * u)
        p.drawRoundedRect(QRectF(13.5 * u, 13.5 * u, 7 * u, 7 * u), 1.8 * u, 1.8 * u)
    elif name == "lectures":
        p.drawRoundedRect(QRectF(3 * u, 5 * u, 18 * u, 16 * u), 2.5 * u, 2.5 * u)
        p.drawLine(pt(3, 10), pt(21, 10))
        p.drawLine(pt(8, 3), pt(8, 7))
        p.drawLine(pt(16, 3), pt(16, 7))
        p.drawLine(pt(8, 15), pt(12, 15))
    elif name == "attendance":
        p.drawArc(QRectF(4 * u, 4 * u, 16 * u, 16 * u), 20 * 16, 230 * 16)
        p.drawArc(QRectF(7.5 * u, 7.5 * u, 9 * u, 9 * u), 40 * 16, 260 * 16)
        p.drawArc(QRectF(10.5 * u, 10.5 * u, 3 * u, 3 * u), 0, 360 * 16)
        p.drawLine(pt(12, 12), pt(12, 20))
    elif name == "reports":
        p.drawLine(pt(4, 20), pt(20, 20))
        p.drawLine(pt(7, 20), pt(7, 13))
        p.drawLine(pt(12, 20), pt(12, 7))
        p.drawLine(pt(17, 20), pt(17, 10))
    elif name == "accounts":
        p.drawPath(QPainterPath(pt(12, 3)))
        shield = QPainterPath(pt(12, 3))
        shield.lineTo(pt(19.5, 6))
        shield.lineTo(pt(19.5, 12))
        shield.cubicTo(pt(19.5, 16.5), pt(16, 19.5), pt(12, 21))
        shield.cubicTo(pt(8, 19.5), pt(4.5, 16.5), pt(4.5, 12))
        shield.lineTo(pt(4.5, 6))
        shield.closeSubpath()
        p.drawPath(shield)
        p.drawLine(pt(9.2, 12.2), pt(11.2, 14.2))
        p.drawLine(pt(11.2, 14.2), pt(15.2, 10))
    elif name == "settings":
        p.drawEllipse(QRectF(8.5 * u, 8.5 * u, 7 * u, 7 * u))
        for deg in range(0, 360, 45):
            p.save()
            p.translate(12 * u, 12 * u)
            p.rotate(deg)
            p.drawLine(QPointF(0, -8.8 * u), QPointF(0, -6.6 * u))
            p.restore()
    elif name == "search":
        p.drawEllipse(QRectF(4 * u, 4 * u, 12.5 * u, 12.5 * u))
        p.drawLine(pt(15, 15), pt(20.5, 20.5))
    elif name == "plus":
        p.drawLine(pt(12, 5), pt(12, 19))
        p.drawLine(pt(5, 12), pt(19, 12))
    elif name == "logout":
        p.drawLine(pt(15, 12), pt(4, 12))
        p.drawLine(pt(8, 8), pt(4, 12))
        p.drawLine(pt(8, 16), pt(4, 12))
        path = QPainterPath(pt(11, 5))
        path.lineTo(pt(19, 5))
        path.lineTo(pt(19, 19))
        path.lineTo(pt(11, 19))
        p.drawPath(path)
    elif name == "sun":
        p.drawEllipse(QRectF(8 * u, 8 * u, 8 * u, 8 * u))
        for deg in range(0, 360, 45):
            p.save()
            p.translate(12 * u, 12 * u)
            p.rotate(deg)
            p.drawLine(QPointF(0, -9.5 * u), QPointF(0, -7.2 * u))
            p.restore()
    elif name == "moon":
        path = QPainterPath(pt(15.5, 4.5))
        path.cubicTo(pt(9.5, 5.5), pt(6.5, 12), pt(10, 17))
        path.cubicTo(pt(12.5, 20.5), pt(17.5, 20.5), pt(20, 17.5))
        path.cubicTo(pt(14.5, 18), pt(11.5, 12.5), pt(15.5, 4.5))
        p.drawPath(path)
    elif name == "download":
        p.drawLine(pt(12, 4), pt(12, 15))
        p.drawLine(pt(8, 11.5), pt(12, 15.5))
        p.drawLine(pt(16, 11.5), pt(12, 15.5))
        p.drawLine(pt(5, 19.5), pt(19, 19.5))
    elif name == "refresh":
        p.drawArc(QRectF(4.5 * u, 4.5 * u, 15 * u, 15 * u), 35 * 16, 290 * 16)
        p.drawLine(pt(17.5, 5), pt(19.5, 8.5))
        p.drawLine(pt(19.5, 8.5), pt(15.5, 9))
    elif name == "eye":
        path = QPainterPath(pt(2.5, 12))
        path.cubicTo(pt(6, 6.5), pt(18, 6.5), pt(21.5, 12))
        path.cubicTo(pt(18, 17.5), pt(6, 17.5), pt(2.5, 12))
        p.drawPath(path)
        p.drawEllipse(QRectF(9.5 * u, 9.5 * u, 5 * u, 5 * u))
    elif name == "check":
        p.drawLine(pt(5, 12.5), pt(10, 17.5))
        p.drawLine(pt(10, 17.5), pt(19, 7))
    elif name == "close":
        p.drawLine(pt(6, 6), pt(18, 18))
        p.drawLine(pt(18, 6), pt(6, 18))
    p.end()
    return QIcon(pm)


def draw_vai_logo(p: QPainter, rect: QRectF, cyan: str = "#38BDF8", violet: str = "#A78BFA",
                  text_color: str = "#F8FAFC") -> None:
    """Minimal geometric VAI wordmark where the signature 'A' is a precision prism."""
    p.save()
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    cx, cy = rect.center().x(), rect.center().y()
    h = min(rect.height(), rect.width() * 0.42)
    w = h * 2.45
    x0 = cx - w / 2.0
    y0 = cy - h / 2.0

    grad = QLinearGradient(x0, y0, x0 + w, y0 + h)
    grad.setColorAt(0.0, QColor(cyan))
    grad.setColorAt(1.0, QColor(violet))

    stroke = max(2.2, h * 0.115)
    pen_main = QPen(QColor(text_color), stroke, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
    pen_accent = QPen(grad, stroke * 1.08, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)

    # V
    p.setPen(pen_main)
    v_path = QPainterPath(QPointF(x0 + w * 0.04, y0 + h * 0.12))
    v_path.lineTo(QPointF(x0 + w * 0.19, y0 + h * 0.88))
    v_path.lineTo(QPointF(x0 + w * 0.34, y0 + h * 0.12))
    p.drawPath(v_path)

    # Signature geometric A (apex chevron + glowing verification bar)
    p.setPen(pen_accent)
    a_path = QPainterPath(QPointF(x0 + w * 0.41, y0 + h * 0.88))
    a_path.lineTo(QPointF(x0 + w * 0.57, y0 + h * 0.10))
    a_path.lineTo(QPointF(x0 + w * 0.73, y0 + h * 0.88))
    p.drawPath(a_path)
    # Floating verification node inside the A
    p.setBrush(grad)
    p.setPen(Qt.PenStyle.NoPen)
    r = stroke * 0.72
    p.drawEllipse(QPointF(x0 + w * 0.57, y0 + h * 0.64), r, r)

    # I
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(pen_main)
    p.drawLine(QPointF(x0 + w * 0.86, y0 + h * 0.12), QPointF(x0 + w * 0.86, y0 + h * 0.88))
    p.restore()
