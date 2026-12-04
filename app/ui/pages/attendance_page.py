"""Attendance screen: centerpiece VAI SCANNER + Mock Biometric Simulator + Glass Attendance Records table."""
from __future__ import annotations

from datetime import date

from PySide6.QtCore import QDate, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton,
    QTabWidget, QVBoxLayout, QWidget,
)

from app.biometric import BiometricEvent, MockBiometricService
from app.core.permissions import P
from app.models import AttendanceStatus, LectureStatus
from app.services.attendance_service import ScanOutcome, ScanResult
from app.ui.pages.base_page import BasePage
from app.ui.theme import ThemePalette
from app.ui.widgets.glass import GlassCard, StatusBadge
from app.ui.widgets.scanner import ScannerWidget
from app.utils.formatting import fmt_date, fmt_time


class AttendancePage(BasePage):
    _scan_received = Signal(object)

    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        self._active_lecture_id: int | None = None
        self._scan_received.connect(self._process_biometric_event)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(12)

        lay.addLayout(self.page_header("Attendance", "Biometric VAI Scanner and verified attendance records"))

        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)

        self._build_scanner_tab()
        self._build_records_tab()

    # ---- Tab 1: VAI SCANNER --------------------------------------------
    def _build_scanner_tab(self) -> None:
        tab = QWidget()
        tab.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(0, 10, 0, 0)
        tl.setSpacing(14)

        # Session bar
        sbar = GlassCard(palette=self.pal, radius=14)
        sl = QHBoxLayout(sbar)
        sl.setContentsMargins(14, 10, 14, 10)
        sl.setSpacing(10)
        sl.addWidget(QLabel("Session:"))
        self.lec_combo = QComboBox()
        self.lec_combo.setMinimumWidth(280)
        self.lec_combo.currentIndexChanged.connect(self._on_lecture_selected)
        self.start_btn = QPushButton("Start Session")
        self.start_btn.setProperty("variant", "emerald")
        self.start_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_btn.clicked.connect(self._start_selected)
        self.close_btn = QPushButton("Close Session")
        self.close_btn.setProperty("variant", "danger")
        self.close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.close_btn.clicked.connect(self._close_selected)
        sl.addWidget(self.lec_combo, 1)
        sl.addWidget(self.start_btn)
        sl.addWidget(self.close_btn)
        tl.addWidget(sbar)

        # Main split: Scanner center + Live feed right
        body = QHBoxLayout()
        body.setSpacing(14)

        # Center VAI Scanner glass panel
        scan_panel = GlassCard(palette=self.pal, radius=20)
        spl = QVBoxLayout(scan_panel)
        spl.setContentsMargins(20, 18, 20, 18)
        spl.setSpacing(10)

        hdr = QHBoxLayout()
        t = QLabel("VAI SCANNER")
        t.setStyleSheet(f"font-size: 13px; font-weight: 700; letter-spacing: 2.2px; color: {self.pal.cyan};")
        self.dev_lbl = QLabel(self.services.biometric.device_name)
        self.dev_lbl.setProperty("role", "muted")
        hdr.addWidget(t)
        hdr.addStretch()
        hdr.addWidget(self.dev_lbl)
        spl.addLayout(hdr)

        self.scanner = ScannerWidget(palette=self.pal)
        spl.addWidget(self.scanner, 1)

        # Result detail strip
        self.result_card = GlassCard(palette=self.pal, radius=14)
        rl = QHBoxLayout(self.result_card)
        rl.setContentsMargins(16, 12, 16, 12)
        self.result_lbl = QLabel("Waiting for biometric scan...")
        self.result_lbl.setWordWrap(True)
        rl.addWidget(self.result_lbl)
        spl.addWidget(self.result_card)

        # USB QR Code Scanner bar (any HID USB QR reader types here and presses Enter)
        qr_bar = GlassCard(palette=self.pal, radius=12)
        ql = QHBoxLayout(qr_bar)
        ql.setContentsMargins(12, 8, 12, 8)
        ql.setSpacing(8)
        ql.addWidget(QLabel("QR Scanner:"))
        self.qr_input = QLineEdit()
        self.qr_input.setPlaceholderText("Scan Student QR ID Card or enter Student ID and press Enter...")
        self.qr_input.returnPressed.connect(self._scan_qr_input)
        qr_btn = QPushButton("Scan QR")
        qr_btn.setProperty("variant", "emerald")
        qr_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        qr_btn.clicked.connect(self._scan_qr_input)
        ql.addWidget(self.qr_input, 1)
        ql.addWidget(qr_btn)
        spl.addWidget(qr_bar)

        # Mock Fingerprint Simulator bar (visible only when using MockBiometricService)
        if isinstance(self.services.biometric, MockBiometricService):
            mock_bar = GlassCard(palette=self.pal, radius=12)
            ml = QHBoxLayout(mock_bar)
            ml.setContentsMargins(12, 8, 12, 8)
            ml.setSpacing(8)
            ml.addWidget(QLabel("Mock Sensor:"))
            self.mock_student = QComboBox()
            self.mock_student.setMinimumWidth(220)
            scan_btn = QPushButton("Simulate Fingerprint")
            scan_btn.setProperty("variant", "primary")
            scan_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            scan_btn.clicked.connect(self._simulate_selected)
            unk_btn = QPushButton("Test Unknown")
            unk_btn.setProperty("variant", "ghost")
            unk_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            unk_btn.clicked.connect(lambda: self._trigger_mock("FP-UNKNOWN-000"))
            ml.addWidget(self.mock_student, 1)
            ml.addWidget(scan_btn)
            ml.addWidget(unk_btn)
            spl.addWidget(mock_bar)

        body.addWidget(scan_panel, 3)

        # Right panel: Session stats + Live feed
        side = GlassCard(palette=self.pal, radius=18)
        sdl = QVBoxLayout(side)
        sdl.setContentsMargins(16, 16, 16, 16)
        sdl.setSpacing(10)

        st_hdr = QLabel("Session Summary")
        st_hdr.setProperty("role", "section")
        sdl.addWidget(st_hdr)

        self.stat_lbl = QLabel("Present: 0  ·  Late: 0  ·  Remaining: 0")
        self.stat_lbl.setProperty("role", "muted")
        sdl.addWidget(self.stat_lbl)

        feed_hdr = QLabel("Live Check-Ins")
        feed_hdr.setProperty("role", "section")
        sdl.addWidget(feed_hdr)

        self.feed_table = self.make_table(["Student", "Time", "Status"])
        self.feed_table.setSortingEnabled(False)
        sdl.addWidget(self.feed_table, 1)
        body.addWidget(side, 2)

        tl.addLayout(body, 1)
        self.scanner_tab = tab
        self.tabs.addTab(tab, "VAI Scanner")

    # ---- Tab 2: Attendance Records Table -------------------------------
    def _build_records_tab(self) -> None:
        tab = QWidget()
        tab.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(0, 10, 0, 0)
        tl.setSpacing(12)

        fcard = GlassCard(palette=self.pal, radius=14)
        fl = QHBoxLayout(fcard)
        fl.setContentsMargins(12, 10, 12, 10)
        fl.setSpacing(8)
        self.rec_search = QLineEdit()
        self.rec_search.setPlaceholderText("Search student, ID or subject...")
        self.rec_search.textChanged.connect(self._load_records)

        self.rec_from = QDateEdit()
        self.rec_from.setCalendarPopup(True)
        self.rec_from.setDate(QDate.currentDate().addDays(-30))
        self.rec_from.dateChanged.connect(self._load_records)

        self.rec_to = QDateEdit()
        self.rec_to.setCalendarPopup(True)
        self.rec_to.setDate(QDate.currentDate())
        self.rec_to.dateChanged.connect(self._load_records)

        self.rec_sub = QComboBox()
        self.rec_sub.currentIndexChanged.connect(self._load_records)
        self.rec_sec = QComboBox()
        self.rec_sec.currentIndexChanged.connect(self._load_records)
        self.rec_status = QComboBox()
        self.rec_status.addItem("All", None)
        for st in AttendanceStatus.ALL:
            self.rec_status.addItem(st.title(), st)
        self.rec_status.currentIndexChanged.connect(self._load_records)

        fl.addWidget(self.rec_search, 2)
        fl.addWidget(self.rec_from)
        fl.addWidget(self.rec_to)
        fl.addWidget(self.rec_sub, 1)
        fl.addWidget(self.rec_sec, 1)
        fl.addWidget(self.rec_status)
        tl.addWidget(fcard)

        tcard = GlassCard(palette=self.pal, radius=16)
        tcl = QVBoxLayout(tcard)
        tcl.setContentsMargins(12, 12, 12, 12)
        self.rec_table = self.make_table(["Date", "Time", "Student ID", "Student", "Subject", "Section", "Status", "Actions"])
        tcl.addWidget(self.rec_table)
        tl.addWidget(tcard, 1)
        self.tabs.addTab(tab, "Attendance Records")

    def apply_theme(self, palette: ThemePalette) -> None:
        super().apply_theme(palette)
        self.scanner.set_palette(palette)

    def select_lecture(self, lecture_id: int) -> None:
        self._active_lecture_id = lecture_id
        self.tabs.setCurrentIndex(0)
        self.refresh()

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
        except Exception as exc:
            self.handle_error(exc)
            return

        can_record = p.has(P.RECORD_ATTENDANCE)
        self.tabs.setTabVisible(0, can_record)
        if not can_record:
            self.tabs.setCurrentIndex(1)
        else:
            self._load_scanner_context()
        self._reload_record_filters()
        self._load_records()

    def _load_scanner_context(self) -> None:
        try:
            lectures = self.services.lectures.list_lectures()
        except Exception:
            lectures = []
        self.lec_combo.blockSignals(True)
        self.lec_combo.clear()
        for l in lectures:
            if l["status"] in (LectureStatus.ACTIVE, LectureStatus.SCHEDULED):
                tag = "[LIVE] " if l["status"] == LectureStatus.ACTIVE else ""
                self.lec_combo.addItem(f"{tag}{l['label']}", l["id"])
        if self._active_lecture_id:
            idx = self.lec_combo.findData(self._active_lecture_id)
            if idx >= 0:
                self.lec_combo.setCurrentIndex(idx)
        self.lec_combo.blockSignals(False)

        if hasattr(self, "mock_student"):
            self.mock_student.clear()
            try:
                for cand in self.services.attendance.scan_candidates():
                    fp = cand["fingerprint_id"] or "NO-FP"
                    self.mock_student.addItem(f"{cand['label']} [{cand['section']}] ({fp})", cand["fingerprint_id"])
            except Exception:
                pass

        self._on_lecture_selected()

    def _on_lecture_selected(self) -> None:
        lid = self.lec_combo.currentData()
        self._active_lecture_id = lid
        if not lid:
            self.services.biometric.stop_listening()
            self.scanner.set_state("idle", "No Active Lecture", "Create or start a lecture from the Lectures page")
            self.start_btn.setEnabled(False)
            self.close_btn.setEnabled(False)
            self.feed_table.setRowCount(0)
            return
        try:
            snap = self.services.attendance.session_snapshot(lid)
        except Exception as exc:
            self.handle_error(exc)
            return
        lec = snap["lecture"]
        is_active = lec["status"] == LectureStatus.ACTIVE
        self.start_btn.setEnabled(not is_active)
        self.close_btn.setEnabled(is_active)
        self.stat_lbl.setText(
            f"Present: {snap['present']}  ·  Late: {snap['late']}  ·  Remaining: {snap['remaining']} / {snap['enrolled']}"
        )
        self.feed_table.setRowCount(len(snap["feed"]))
        for r, rec in enumerate(snap["feed"]):
            self.set_cell(self.feed_table, r, 0, f"{rec['student']} ({rec['student_number']})")
            self.set_cell(self.feed_table, r, 1, fmt_time(rec["time"]))
            self.feed_table.setCellWidget(r, 2, StatusBadge(rec["status"].title(), rec["status"]))
        self.feed_table.resizeColumnsToContents()

        if is_active:
            self.services.biometric.start_listening(on_scan=lambda ev: self._scan_received.emit(ev))
            self.scanner.set_state("ready", "Ready for Scan", f"{lec['subject_code']} · {lec['section']}")
        else:
            self.services.biometric.stop_listening()
            self.scanner.set_state("idle", "Session Not Started", "Click 'Start Session' to activate the scanner")

    def _start_selected(self) -> None:
        if not self._active_lecture_id:
            return
        try:
            self.services.lectures.start_session(self._active_lecture_id)
            self.toast("Attendance session is now LIVE.", "success")
            self._load_scanner_context()
        except Exception as exc:
            self.handle_error(exc)

    def _close_selected(self) -> None:
        if not self._active_lecture_id:
            return
        try:
            self.services.lectures.close_session(self._active_lecture_id)
            self.toast("Session closed and absences finalized.", "info")
            self._active_lecture_id = None
            self._load_scanner_context()
            self._load_records()
        except Exception as exc:
            self.handle_error(exc)

    def _simulate_selected(self) -> None:
        fp = self.mock_student.currentData()
        if not fp:
            self.toast("Selected student has no enrolled Fingerprint ID.", "warning")
            return
        self._trigger_mock(fp)

    def _trigger_mock(self, fp: str) -> None:
        if isinstance(self.services.biometric, MockBiometricService):
            if not self._active_lecture_id:
                self.toast("Select and start a lecture session first.", "warning")
                return
            self.services.biometric.simulate_scan(fp)

    def _process_biometric_event(self, event: BiometricEvent) -> None:
        if not self._active_lecture_id:
            return
        self.scanner.set_state("scanning", "Scanning Fingerprint...", "Verifying biometric template")
        QTimer.singleShot(380, lambda: self._complete_scan(event.fingerprint_id))

    def _scan_qr_input(self) -> None:
        code = self.qr_input.text().strip()
        if not code:
            return
        self.qr_input.clear()
        self.scanner.set_state("scanning", "Scanning QR Code...", "Verifying Student ID Card")
        QTimer.singleShot(260, lambda: self._complete_qr_scan(code))

    def _complete_qr_scan(self, code: str) -> None:
        try:
            res: ScanResult = self.services.attendance.record_by_qr(self._active_lecture_id, code)
        except Exception as exc:
            self.handle_error(exc)
            return
        self._apply_scan_result(res)

    def _complete_scan(self, fingerprint_id: str) -> None:
        if not self._active_lecture_id:
            return
        try:
            res: ScanResult = self.services.attendance.record_by_fingerprint(self._active_lecture_id, fingerprint_id)
        except Exception as exc:
            self.handle_error(exc)
            return
        self._apply_scan_result(res)

    def _apply_scan_result(self, res: ScanResult) -> None:

        if res.outcome is ScanOutcome.SUCCESS:
            self.scanner.set_state("success", "SUCCESS", f"{res.student['full_name']} · {res.status.title()}")
            self.result_lbl.setText(
                f"<b style='color:{self.pal.emerald}'>VERIFIED</b>  |  "
                f"<b>{res.student['full_name']}</b> ({res.student['student_number']})  ·  "
                f"{res.lecture['subject_code']} · {res.student['section']}  ·  "
                f"{fmt_time(res.recorded_at)} · <b>{res.status.title()}</b>"
            )
            self.toast(f"Attendance recorded: {res.student['full_name']}", "success")
            self._on_lecture_selected_keep_state()
            self._load_records()
        elif res.outcome in (ScanOutcome.DUPLICATE, ScanOutcome.NOT_ASSIGNED, ScanOutcome.INACTIVE):
            self.scanner.set_state("warning", res.title, res.message)
            self.result_lbl.setText(f"<b style='color:{self.pal.amber}'>{res.title}</b>  —  {res.message}")
            self.toast(res.title, "warning")
        else:
            self.scanner.set_state("error", res.title, res.message)
            self.result_lbl.setText(f"<b style='color:{self.pal.danger}'>{res.title}</b>  —  {res.message}")
            self.toast(res.title, "error")

        QTimer.singleShot(2600, self._reset_ready)

    def _on_lecture_selected_keep_state(self) -> None:
        if not self._active_lecture_id:
            return
        snap = self.services.attendance.session_snapshot(self._active_lecture_id)
        self.stat_lbl.setText(
            f"Present: {snap['present']}  ·  Late: {snap['late']}  ·  Remaining: {snap['remaining']} / {snap['enrolled']}"
        )
        self.feed_table.setRowCount(len(snap["feed"]))
        for r, rec in enumerate(snap["feed"]):
            self.set_cell(self.feed_table, r, 0, f"{rec['student']} ({rec['student_number']})")
            self.set_cell(self.feed_table, r, 1, fmt_time(rec["time"]))
            self.feed_table.setCellWidget(r, 2, StatusBadge(rec["status"].title(), rec["status"]))

    def _reset_ready(self) -> None:
        if self._active_lecture_id:
            try:
                lec = self.services.lectures.get(self._active_lecture_id)
                if lec["status"] == LectureStatus.ACTIVE:
                    self.scanner.set_state("ready", "Ready for Scan", f"{lec['subject_code']} · {lec['section']}")
            except Exception:
                pass

    # ---- Records helpers -----------------------------------------------
    def _reload_record_filters(self) -> None:
        for combo, loader, label in (
            (self.rec_sub, self.services.subjects.list_subjects, "All Subjects"),
            (self.rec_sec, self.services.sections.list_sections, "All Sections"),
        ):
            cur = combo.currentData()
            combo.blockSignals(True)
            combo.clear()
            combo.addItem(label, None)
            try:
                for item in loader():
                    combo.addItem(item["label"], item["id"])
            except Exception:
                pass
            combo.setCurrentIndex(max(0, combo.findData(cur)))
            combo.blockSignals(False)

    def _load_records(self) -> None:
        try:
            p = self.services.auth.current_principal()
            can_manage = p.has(P.MANAGE_ATTENDANCE)
            qf, qt = self.rec_from.date(), self.rec_to.date()
            rows = self.services.attendance.list_records(
                date_from=date(qf.year(), qf.month(), qf.day()),
                date_to=date(qt.year(), qt.month(), qt.day()),
                subject_id=self.rec_sub.currentData(),
                section_id=self.rec_sec.currentData(),
                status=self.rec_status.currentData(),
                search=self.rec_search.text(),
            )
        except Exception as exc:
            self.handle_error(exc)
            return

        self.rec_table.setSortingEnabled(False)
        self.rec_table.setRowCount(len(rows))
        for r, rec in enumerate(rows):
            self.set_cell(self.rec_table, r, 0, fmt_date(rec["date"]), rec["id"])
            self.set_cell(self.rec_table, r, 1, fmt_time(rec["time"]))
            self.set_cell(self.rec_table, r, 2, rec["student_number"])
            self.set_cell(self.rec_table, r, 3, rec["student"])
            self.set_cell(self.rec_table, r, 4, f"{rec['subject_code']} · {rec['subject']}")
            self.set_cell(self.rec_table, r, 5, rec["section"])
            self.rec_table.setCellWidget(r, 6, StatusBadge(rec["status"].title(), rec["status"]))

            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            al.setSpacing(4)
            if can_manage:
                nxt = AttendanceStatus.PRESENT if rec["status"] != AttendanceStatus.PRESENT else AttendanceStatus.LATE
                b = QPushButton(f"Mark {nxt.title()}")
                b.setProperty("variant", "ghost")
                b.clicked.connect(lambda _=False, rid=rec["id"], st=nxt: self._change_status(rid, st))
                db = QPushButton("Delete")
                db.setProperty("variant", "danger")
                db.clicked.connect(lambda _=False, rid=rec["id"]: self._delete_rec(rid))
                al.addWidget(b)
                al.addWidget(db)
            self.rec_table.setCellWidget(r, 7, act)
        self.rec_table.setSortingEnabled(True)
        self.rec_table.resizeColumnsToContents()

    def _change_status(self, record_id: int, status: str) -> None:
        try:
            self.services.attendance.update_status(record_id, status)
            self.toast("Record updated.", "success")
            self._load_records()
        except Exception as exc:
            self.handle_error(exc)

    def _delete_rec(self, record_id: int) -> None:
        if QMessageBox.question(self, "Delete Record", "Delete this attendance record?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.attendance.delete_record(record_id)
            self.toast("Record deleted.", "warning")
            self._load_records()
        except Exception as exc:
            self.handle_error(exc)
