"""Settings page: Institution, Theme (Dark/Light Glass), Attendance rules, Backup & Restore / JSON."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

from app.core.permissions import P
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import GlassCard


class SettingsPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer.addWidget(scroll)

        body = QWidget()
        body.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        scroll.setWidget(body)
        lay = QVBoxLayout(body)
        lay.setContentsMargins(4, 4, 12, 24)
        lay.setSpacing(16)

        lay.addLayout(self.page_header("Settings", "Configure institution profile, appearance, attendance policy and backups"))

        # Appearance card (available to every user)
        app_card = GlassCard(palette=self.pal, radius=16)
        al = QFormLayout(app_card)
        al.setContentsMargins(20, 18, 20, 18)
        al.setSpacing(12)
        at = QLabel("Appearance")
        at.setProperty("role", "section")
        al.addRow(at)

        self.theme_cb = QComboBox()
        self.theme_cb.addItem("Dark Glass (Graphite + Cyan + Violet)", "dark")
        self.theme_cb.addItem("Light Glass (Frosted White + Silver + Cyan)", "light")
        self.theme_cb.setCurrentIndex(0 if self.pal.is_dark else 1)
        self.theme_cb.currentIndexChanged.connect(lambda: self.theme.set_theme(self.theme_cb.currentData()))
        al.addRow("Glass Theme", self.theme_cb)

        self.lang_cb = QComboBox()
        self.lang_cb.addItem("العربية (RTL)", "ar")
        self.lang_cb.addItem("English (LTR)", "en")
        self.lang_cb.currentIndexChanged.connect(self._on_lang_changed)
        al.addRow("Language / اللغة", self.lang_cb)
        lay.addWidget(app_card)

        # System & Attendance settings card (admin)
        self.sys_card = GlassCard(palette=self.pal, radius=16)
        sl = QFormLayout(self.sys_card)
        sl.setContentsMargins(20, 18, 20, 18)
        sl.setSpacing(12)
        st = QLabel("Institution & Attendance Policy")
        st.setProperty("role", "section")
        sl.addRow(st)

        self.uni_in = QLineEdit()
        self.col_in = QLineEdit()
        self.col_in.setPlaceholderText("e.g. College of Computer Science")
        self.dept_in = QLineEdit()
        self.timing_cb = QComboBox()
        self.timing_cb.addItem("At Start of Lecture (Apply Late Threshold)", "start")
        self.timing_cb.addItem("At End of Lecture / Exit (Disable Late Threshold)", "end")
        self.late_spin = QSpinBox()
        self.late_spin.setRange(0, 180)
        self.late_spin.setSuffix(" min")
        self.timing_cb.currentIndexChanged.connect(
            lambda: self.late_spin.setEnabled(self.timing_cb.currentData() != "end")
        )
        self.low_spin = QSpinBox()
        self.low_spin.setRange(1, 100)
        self.low_spin.setSuffix(" %")
        self.auto_abs = QCheckBox("Automatically mark non-attending students Absent when closing a session")
        self.sess_spin = QSpinBox()
        self.sess_spin.setRange(5, 1440)
        self.sess_spin.setSuffix(" min")

        sl.addRow("University Name", self.uni_in)
        sl.addRow("College Name", self.col_in)
        sl.addRow("Default Department", self.dept_in)
        sl.addRow("Attendance Timing", self.timing_cb)
        sl.addRow("Late Threshold", self.late_spin)
        sl.addRow("Low Attendance Alert", self.low_spin)
        sl.addRow("Session Idle Timeout", self.sess_spin)
        sl.addRow("", self.auto_abs)

        save_btn = QPushButton("Save Settings")
        save_btn.setProperty("variant", "primary")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save_settings)
        sl.addRow("", save_btn)
        lay.addWidget(self.sys_card)

        # Backup & Portability card
        self.bak_card = GlassCard(palette=self.pal, radius=16)
        bl = QVBoxLayout(self.bak_card)
        bl.setContentsMargins(20, 18, 20, 18)
        bl.setSpacing(12)
        bt = QLabel("Backup, Restore & JSON Portability")
        bt.setProperty("role", "section")
        bs = QLabel("Protect university attendance data with local SQLite backups or portable JSON archives.")
        bs.setProperty("role", "muted")
        bl.addWidget(bt)
        bl.addWidget(bs)

        row = QHBoxLayout()
        row.setSpacing(10)
        b1 = QPushButton("Backup Database")
        b1.setProperty("variant", "emerald")
        b1.clicked.connect(self._backup_db)
        b2 = QPushButton("Restore Database")
        b2.clicked.connect(self._restore_db)
        b3 = QPushButton("Export JSON")
        b3.clicked.connect(self._export_json)
        b4 = QPushButton("Import JSON")
        b4.clicked.connect(self._import_json)
        for b in (b1, b2, b3, b4):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            row.addWidget(b)
        row.addStretch()
        bl.addLayout(row)
        lay.addWidget(self.bak_card)
        lay.addStretch()

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            cfg = self.services.settings.get_all()
        except Exception as exc:
            self.handle_error(exc)
            return
        self.theme_cb.blockSignals(True)
        self.theme_cb.setCurrentIndex(0 if self.pal.is_dark else 1)
        self.theme_cb.blockSignals(False)

        self.lang_cb.blockSignals(True)
        self.lang_cb.setCurrentIndex(max(0, self.lang_cb.findData(str(cfg.get("language", "ar")))))
        self.lang_cb.blockSignals(False)

        self.sys_card.setVisible(p.has(P.MANAGE_SETTINGS))
        self.bak_card.setVisible(p.has(P.MANAGE_BACKUP))
        self.uni_in.setText(str(cfg.get("university_name", "")))
        self.col_in.setText(str(cfg.get("college_name", "")))
        self.dept_in.setText(str(cfg.get("department_name", "")))
        timing = str(cfg.get("attendance_timing", "start"))
        self.timing_cb.setCurrentIndex(max(0, self.timing_cb.findData(timing)))
        self.late_spin.setEnabled(timing != "end")
        self.late_spin.setValue(int(cfg.get("late_threshold_minutes", 10)))
        self.low_spin.setValue(int(cfg.get("low_attendance_threshold", 75)))
        self.sess_spin.setValue(int(cfg.get("session_timeout_minutes", 60)))
        self.auto_abs.setChecked(bool(cfg.get("auto_mark_absent", True)))

    def _on_lang_changed(self) -> None:
        lang = self.lang_cb.currentData() or "ar"
        win = self.window()
        if win is not None:
            win.setLayoutDirection(
                Qt.LayoutDirection.RightToLeft if lang == "ar" else Qt.LayoutDirection.LeftToRight
            )

    def _save_settings(self) -> None:
        try:
            self.services.settings.update({
                "university_name": self.uni_in.text(),
                "college_name": self.col_in.text(),
                "department_name": self.dept_in.text(),
                "language": self.lang_cb.currentData() or "ar",
                "attendance_timing": self.timing_cb.currentData() or "start",
                "late_threshold_minutes": self.late_spin.value(),
                "low_attendance_threshold": self.low_spin.value(),
                "session_timeout_minutes": self.sess_spin.value(),
                "auto_mark_absent": self.auto_abs.isChecked(),
            })
            self.toast("Settings saved.", "success")
        except Exception as exc:
            self.handle_error(exc)

    def _backup_db(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Save Database Backup", "vai_backup.db", "SQLite Database (*.db)")
        if not path:
            return
        try:
            out = self.services.backup.backup_database(Path(path))
            self.toast(f"Backup created: {out.name}", "success")
        except Exception as exc:
            self.handle_error(exc)

    def _restore_db(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Restore Database Backup", "", "SQLite Database (*.db)")
        if not path:
            return
        ans = QMessageBox.warning(
            self, "Restore Database",
            "Restoring a backup will replace the current database (a safety copy is saved automatically). Continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ans != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.backup.restore_database(Path(path))
            self.toast("Database restored successfully.", "success")
        except Exception as exc:
            self.handle_error(exc)

    def _export_json(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export VAI Data (JSON)", "vai_export.json", "JSON Files (*.json)")
        if not path:
            return
        try:
            out = self.services.backup.export_json(Path(path))
            self.toast(f"Exported JSON: {out.name}", "success")
        except Exception as exc:
            self.handle_error(exc)

    def _import_json(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Import VAI Data (JSON)", "", "JSON Files (*.json)")
        if not path:
            return
        try:
            counts = self.services.backup.import_json(Path(path))
            self.toast(f"Imported {counts['students']} students, {counts['attendance']} records.", "success")
        except Exception as exc:
            self.handle_error(exc)
