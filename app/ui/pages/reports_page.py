"""Reports Center with 7 reports and formatted Excel (.xlsx) export."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from PySide6.QtCore import QDate, Qt
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QFileDialog, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
)

from app.core.permissions import P
from app.reports import ReportData, export_report_to_excel
from app.reports.report_service import REPORT_TYPES
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import GlassCard


class ReportsPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        self._current: ReportData | None = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(14)

        top = QHBoxLayout()
        top.addLayout(self.page_header("Reports Center", "Generate university attendance analytics and export to Excel"))
        top.addStretch()
        self.export_btn = QPushButton("Export Excel (.xlsx)")
        self.export_btn.setProperty("variant", "primary")
        self.export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_btn.clicked.connect(self._export_excel)
        top.addWidget(self.export_btn)
        lay.addLayout(top)

        # Filters bar
        fcard = GlassCard(palette=self.pal, radius=14)
        fl = QHBoxLayout(fcard)
        fl.setContentsMargins(14, 10, 14, 10)
        fl.setSpacing(10)

        self.type_cb = QComboBox()
        for key, title in REPORT_TYPES:
            self.type_cb.addItem(title, key)
        self.type_cb.currentIndexChanged.connect(self._generate)

        self.d_from = QDateEdit()
        self.d_from.setCalendarPopup(True)
        self.d_from.setDate(QDate.currentDate().addDays(-30))
        self.d_from.dateChanged.connect(self._generate)

        self.d_to = QDateEdit()
        self.d_to.setCalendarPopup(True)
        self.d_to.setDate(QDate.currentDate())
        self.d_to.dateChanged.connect(self._generate)

        self.sec_cb = QComboBox()
        self.sec_cb.currentIndexChanged.connect(self._generate)
        self.sub_cb = QComboBox()
        self.sub_cb.currentIndexChanged.connect(self._generate)

        fl.addWidget(self.type_cb, 2)
        fl.addWidget(self.d_from)
        fl.addWidget(self.d_to)
        fl.addWidget(self.sec_cb, 1)
        fl.addWidget(self.sub_cb, 1)
        lay.addWidget(fcard)

        # Summary strip
        self.summary_row = QHBoxLayout()
        self.summary_row.setSpacing(12)
        lay.addLayout(self.summary_row)

        # Table card
        tcard = GlassCard(palette=self.pal, radius=16)
        tl = QVBoxLayout(tcard)
        tl.setContentsMargins(12, 12, 12, 12)
        self.table = self.make_table([])
        tl.addWidget(self.table)
        lay.addWidget(tcard, 1)

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            self.export_btn.setVisible(p.has(P.EXPORT_EXCEL))
        except Exception as exc:
            self.handle_error(exc)
            return

        for cb, loader, label in (
            (self.sec_cb, self.services.sections.list_sections, "All Sections"),
            (self.sub_cb, self.services.subjects.list_subjects, "All Subjects"),
        ):
            cur = cb.currentData()
            cb.blockSignals(True)
            cb.clear()
            cb.addItem(label, None)
            try:
                for item in loader():
                    cb.addItem(item["label"], item["id"])
            except Exception:
                pass
            cb.setCurrentIndex(max(0, cb.findData(cur)))
            cb.blockSignals(False)
        self._generate()

    def _generate(self) -> None:
        qf, qt = self.d_from.date(), self.d_to.date()
        try:
            rep = self.services.reports.generate(
                self.type_cb.currentData(),
                date_from=date(qf.year(), qf.month(), qf.day()),
                date_to=date(qt.year(), qt.month(), qt.day()),
                section_id=self.sec_cb.currentData(),
                subject_id=self.sub_cb.currentData(),
            )
        except Exception as exc:
            self.handle_error(exc)
            return

        self._current = rep
        while self.summary_row.count():
            item = self.summary_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for k, v in rep.summary.items():
            card = GlassCard(palette=self.pal, radius=12)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(14, 10, 14, 10)
            l1 = QLabel(k.upper())
            l1.setProperty("role", "kpi-label")
            l2 = QLabel(v)
            l2.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {self.pal.cyan};")
            cl.addWidget(l1)
            cl.addWidget(l2)
            self.summary_row.addWidget(card)

        self.table.setSortingEnabled(False)
        self.table.setColumnCount(len(rep.columns))
        self.table.setHorizontalHeaderLabels(rep.columns)
        self.table.setRowCount(len(rep.rows))
        for r, row in enumerate(rep.rows):
            for c, val in enumerate(row):
                self.set_cell(self.table, r, c, str(val))
        self.table.setSortingEnabled(True)
        self.table.resizeColumnsToContents()

    def _export_excel(self) -> None:
        if not self._current:
            return
        try:
            self.services.auth.current_principal().require(P.EXPORT_EXCEL)
        except Exception as exc:
            self.handle_error(exc)
            return
        default_name = f"VAI_{self._current.key}_report.xlsx"
        path, _ = QFileDialog.getSaveFileName(self, "Export Excel Report", default_name, "Excel Files (*.xlsx)")
        if not path:
            return
        try:
            uni = str(self.services.settings.value("university_name") or "VAI")
            out = export_report_to_excel(self._current, Path(path), university_name=uni)
            self.toast(f"Exported to {out.name}", "success")
        except Exception as exc:
            self.handle_error(exc)
