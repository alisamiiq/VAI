"""Common base page for all VAI views."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QHeaderView, QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from app.core.exceptions import VAIError
from app.services.container import ServiceContainer
from app.ui.animations import ToastBanner
from app.ui.theme import ThemeManager, ThemePalette
from app.ui.widgets.glass import GlassCard


class BasePage(QWidget):
    def __init__(self, services: ServiceContainer, theme: ThemeManager, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.services = services
        self.theme = theme
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.theme.changed.connect(self.apply_theme)

    @property
    def pal(self) -> ThemePalette:
        return self.theme.palette

    def refresh(self) -> None:
        """Called whenever the page becomes active."""

    def apply_theme(self, palette: ThemePalette) -> None:
        for card in self.findChildren(GlassCard):
            card.set_palette(palette)

    def toast(self, message: str, kind: str = "info") -> None:
        colors = {
            "info": self.pal.cyan,
            "success": self.pal.emerald,
            "warning": self.pal.amber,
            "error": self.pal.danger,
        }
        host = self.window() or self
        ToastBanner.show_toast(host, message, accent=colors.get(kind, self.pal.cyan), dark=self.pal.is_dark)

    def handle_error(self, exc: Exception) -> None:
        msg = exc.message if isinstance(exc, VAIError) else str(exc)
        self.toast(msg, "error")

    @staticmethod
    def make_table(headers: list[str]) -> QTableWidget:
        tbl = QTableWidget(0, len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.setAlternatingRowColors(True)
        tbl.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        tbl.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        tbl.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        tbl.verticalHeader().setVisible(False)
        tbl.verticalHeader().setDefaultSectionSize(44)
        tbl.setShowGrid(False)
        tbl.setSortingEnabled(True)
        hdr = tbl.horizontalHeader()
        hdr.setStretchLastSection(True)
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        return tbl

    @staticmethod
    def set_cell(table: QTableWidget, row: int, col: int, text: str, data=None) -> QTableWidgetItem:
        item = QTableWidgetItem(str(text))
        if data is not None:
            item.setData(Qt.ItemDataRole.UserRole, data)
        table.setItem(row, col, item)
        return item

    @staticmethod
    def page_header(title: str, subtitle: str) -> QVBoxLayout:
        box = QVBoxLayout()
        box.setSpacing(2)
        t = QLabel(title)
        t.setProperty("role", "title")
        s = QLabel(subtitle)
        s.setProperty("role", "subtitle")
        box.addWidget(t)
        box.addWidget(s)
        return box
