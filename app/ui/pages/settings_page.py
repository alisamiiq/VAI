"""Settings page: Institution, Theme (Dark/Light Glass), Attendance rules, Backup & Restore / JSON."""
from __future__ import annotations

from pathlib import Path
import threading

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QMessageBox, QPushButton, QScrollArea, QSpinBox, QVBoxLayout, QWidget,
)

from app.core.permissions import P
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import GlassCard


class SettingsPage(BasePage):
    _sync_done = Signal(dict)

    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        self._sync_done.connect(self._on_sync_done)
        self._auto_sync_timer = QTimer(self)
        self._auto_sync_timer.setInterval(60_000)
        self._auto_sync_timer.timeout.connect(self._tick_auto_sync)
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

        # Cloud Sync (Offline-First) card
        self.sync_card = GlassCard(palette=self.pal, radius=16)
        cyl = QFormLayout(self.sync_card)
        cyl.setContentsMargins(20, 18, 20, 18)
        cyl.setSpacing(12)
        cyt = QLabel("Cloud Sync (Offline-First)")
        cyt.setProperty("role", "section")
        cyl.addRow(cyt)

        self.sync_url_lbl = QLabel("Cloud Database URL")
        self.sync_url_in = QLineEdit()
        self.sync_url_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.sync_url_in.setPlaceholderText("postgresql://user:pass@host/neondb?sslmode=require")
        self.auto_sync_cb = QCheckBox("Auto-sync in background every 60 seconds when internet is available")
        self.sync_status_lbl = QLabel("Local SQLite Only")
        self.sync_status_lbl.setProperty("role", "muted")
        cyl.addRow(self.sync_url_lbl, self.sync_url_in)
        cyl.addRow("", self.auto_sync_cb)
        cyl.addRow("Sync Status", self.sync_status_lbl)

        sync_row = QHBoxLayout()
        sync_row.setSpacing(10)
        self.sync_save_btn = QPushButton("Save Sync Settings")
        self.sync_save_btn.setProperty("variant", "primary")
        self.sync_save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sync_save_btn.clicked.connect(self._save_sync_settings)
        self.sync_now_btn = QPushButton("Sync Now")
        self.sync_now_btn.setProperty("variant", "emerald")
        self.sync_now_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sync_now_btn.clicked.connect(lambda: self._run_sync(manual=True))
        sync_row.addWidget(self.sync_save_btn)
        sync_row.addWidget(self.sync_now_btn)
        sync_row.addStretch()
        cyl.addRow("", sync_row)
        lay.addWidget(self.sync_card)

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

        # Development & Engineering Team card
        team_card = GlassCard(palette=self.pal, radius=16)
        tl = QVBoxLayout(team_card)
        tl.setContentsMargins(20, 18, 20, 18)
        tl.setSpacing(6)
        tt = QLabel("فريق التطوير والهندسة")
        tt.setProperty("role", "section")
        t1 = QLabel("مطور ومصمم النظام: علي سامي مهنا الحسيني")
        t2 = QLabel("المساهمون في العمل: محمد وسام خميس · زيد عباس محمد")
        t3 = QLabel("طلبة قسم هندسة تقنيات البرمجيات والذكاء الاصطناعي — الشعبة الخامسة")
        t3.setProperty("role", "muted")
        for w in (tt, t1, t2, t3):
            tl.addWidget(w)
        lay.addWidget(team_card)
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
        st = self.services.sync.status()
        preconf = bool(st.get("preconfigured"))
        self.sync_card.setVisible(bool(st.get("is_local_sqlite")) and (p.has(P.MANAGE_SETTINGS) or p.has(P.MANAGE_BACKUP)))
        self.sync_url_lbl.setVisible(not preconf)
        self.sync_url_in.setVisible(not preconf)
        self.sync_url_in.setText(str(cfg.get("cloud_sync_url", "")))
        self.auto_sync_cb.setChecked(bool(cfg.get("auto_sync", True)))
        self._update_sync_label(st)
        if st.get("is_local_sqlite") and st.get("configured") and st.get("auto_sync"):
            if not self._auto_sync_timer.isActive():
                self._auto_sync_timer.start()
        else:
            self._auto_sync_timer.stop()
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

    def _update_sync_label(self, st: dict) -> None:
        status = st.get("last_status", "local_only")
        ts = st.get("last_sync_at")
        ts_txt = f" ({str(ts).replace('T', ' ')[:19]})" if ts else ""
        if status == "synced":
            self.sync_status_lbl.setText(f"Synced with Cloud{ts_txt}")
        elif status == "offline":
            self.sync_status_lbl.setText("Offline Mode — working locally")
        elif st.get("configured"):
            self.sync_status_lbl.setText("Configured — ready to sync")
        else:
            self.sync_status_lbl.setText("Local SQLite Only")

    def _save_sync_settings(self) -> None:
        try:
            payload: dict = {"auto_sync": self.auto_sync_cb.isChecked()}
            if self.sync_url_in.isVisible():
                payload["cloud_sync_url"] = self.sync_url_in.text().strip()
            self.services.settings.update(payload)
            self.toast("Sync settings saved.", "success")
            self.refresh()
        except Exception as exc:
            self.handle_error(exc)

    def _tick_auto_sync(self) -> None:
        self._run_sync(manual=False)

    def _run_sync(self, *, manual: bool = True) -> None:
        url = self.sync_url_in.text().strip() or None
        if manual:
            self.sync_now_btn.setEnabled(False)
            self.sync_now_btn.setText("Syncing...")

        def _worker() -> None:
            try:
                res = self.services.sync.sync_now(remote_url=url)
                res["_manual"] = manual
            except Exception as exc:
                res = {"online": False, "status": "error", "error": str(exc), "_manual": manual}
            self._sync_done.emit(res)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_sync_done(self, res: dict) -> None:
        manual = bool(res.pop("_manual", True))
        self.sync_now_btn.setEnabled(True)
        self.sync_now_btn.setText("Sync Now")
        if res.get("online") and res.get("status") == "synced":
            pushed = sum((res.get("pushed") or {}).values())
            pulled = sum((res.get("pulled") or {}).values())
            if manual:
                self.toast(f"Sync complete (pushed {pushed}, pulled {pulled}).", "success")
        elif res.get("status") == "offline":
            if manual:
                self.toast("Cloud unreachable — continuing in offline mode.", "warning")
        elif res.get("status") == "error" and manual:
            self.toast(str(res.get("error") or "Sync failed."), "error")
        try:
            self._update_sync_label(self.services.sync.status())
        except Exception:
            pass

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
