"""Lectures scheduling and Attendance Session start/close page."""
from __future__ import annotations

from datetime import date, time

from PySide6.QtCore import QDate, QTime, Qt, Signal
from PySide6.QtWidgets import (
    QComboBox, QDateEdit, QFormLayout, QHBoxLayout, QLineEdit, QMessageBox,
    QPushButton, QTimeEdit, QVBoxLayout, QWidget,
)

from app.core.exceptions import VAIError
from app.core.permissions import P
from app.models import LectureStatus
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import EmptyState, GlassCard, GlassDialog, StatusBadge
from app.utils.formatting import fmt_date, fmt_time


class LecturesPage(BasePage):
    open_scanner_for = Signal(int)

    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(14)

        top = QHBoxLayout()
        top.addLayout(self.page_header("Lectures", "Schedule lectures and launch live biometric attendance sessions"))
        top.addStretch()
        self.add_btn = QPushButton("Create Lecture")
        self.add_btn.setProperty("variant", "primary")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(lambda: self._open_editor(None))
        top.addWidget(self.add_btn)
        lay.addLayout(top)

        bar = GlassCard(palette=self.pal, radius=14)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        bl.setSpacing(10)
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText("Search by subject or room...")
        self.search_in.textChanged.connect(self.refresh)
        self.status_filter = QComboBox()
        self.status_filter.addItem("All Statuses", None)
        for st in LectureStatus.ALL:
            self.status_filter.addItem(st.title(), st)
        self.status_filter.currentIndexChanged.connect(self.refresh)
        bl.addWidget(self.search_in, 2)
        bl.addWidget(self.status_filter, 1)
        lay.addWidget(bar)

        self.table_card = GlassCard(palette=self.pal, radius=16)
        tl = QVBoxLayout(self.table_card)
        tl.setContentsMargins(12, 12, 12, 12)
        self.table = self.make_table(["Date", "Time", "Subject", "Section", "Instructor", "Room", "Attendance", "Status", "Actions"])
        tl.addWidget(self.table)
        lay.addWidget(self.table_card, 1)

        self.empty_box = QVBoxLayout()
        lay.addLayout(self.empty_box)

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            can_manage = p.has_any(P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES)
            can_record = p.has(P.RECORD_ATTENDANCE)
            self.add_btn.setVisible(can_manage)
            rows = self.services.lectures.list_lectures(
                search=self.search_in.text(), status=self.status_filter.currentData()
            )
        except Exception as exc:
            self.handle_error(exc)
            return

        while self.empty_box.count():
            item = self.empty_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not rows and not self.search_in.text().strip():
            self.table_card.hide()
            self.empty_box.addWidget(EmptyState(
                "lectures", "No Lectures Scheduled",
                "Create a lecture and start its attendance session to activate VAI Scanner.",
                action_text="Create Lecture" if can_manage else None,
                on_action=(lambda: self._open_editor(None)) if can_manage else None,
                palette=self.pal,
            ))
            return

        self.table_card.show()
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for r, lec in enumerate(rows):
            self.set_cell(self.table, r, 0, fmt_date(lec["date"]), lec["id"])
            self.set_cell(self.table, r, 1, f"{fmt_time(lec['start_time'])} - {fmt_time(lec['end_time'])}")
            self.set_cell(self.table, r, 2, f"{lec['subject_code']} · {lec['subject']}")
            self.set_cell(self.table, r, 3, lec["section"])
            self.set_cell(self.table, r, 4, lec["instructor"])
            self.set_cell(self.table, r, 5, lec["room"])
            self.set_cell(self.table, r, 6, f"{lec['attended']} / {lec['enrolled']}")
            self.table.setCellWidget(r, 7, StatusBadge(lec["status"].title(), lec["status"]))

            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            al.setSpacing(6)
            if can_record and lec["status"] == LectureStatus.SCHEDULED:
                b = QPushButton("Start Session")
                b.setProperty("variant", "emerald")
                b.clicked.connect(lambda _=False, lid=lec["id"]: self._start_session(lid))
                al.addWidget(b)
            elif can_record and lec["status"] == LectureStatus.ACTIVE:
                b = QPushButton("Open Scanner")
                b.setProperty("variant", "primary")
                b.clicked.connect(lambda _=False, lid=lec["id"]: self.open_scanner_for.emit(lid))
                cb = QPushButton("Close")
                cb.setProperty("variant", "ghost")
                cb.clicked.connect(lambda _=False, lid=lec["id"]: self._close_session(lid))
                al.addWidget(b)
                al.addWidget(cb)
            if can_manage and lec["status"] != LectureStatus.CLOSED:
                eb = QPushButton("Edit")
                eb.setProperty("variant", "ghost")
                eb.clicked.connect(lambda _=False, row=lec: self._open_editor(row))
                al.addWidget(eb)
            if can_manage:
                db = QPushButton("Delete")
                db.setProperty("variant", "danger")
                db.clicked.connect(lambda _=False, row=lec: self._delete(row))
                al.addWidget(db)
            self.table.setCellWidget(r, 8, act)
        self.table.setSortingEnabled(True)
        self.table.resizeColumnsToContents()

    def _start_session(self, lecture_id: int) -> None:
        try:
            self.services.lectures.start_session(lecture_id)
            self.toast("Attendance session opened.", "success")
            self.open_scanner_for.emit(lecture_id)
        except Exception as exc:
            self.handle_error(exc)

    def _close_session(self, lecture_id: int) -> None:
        try:
            self.services.lectures.close_session(lecture_id)
            self.toast("Lecture session closed.", "info")
            self.refresh()
        except Exception as exc:
            self.handle_error(exc)

    def _open_editor(self, lec: dict | None) -> None:
        dlg = GlassDialog("Edit Lecture" if lec else "Create Lecture", palette=self.pal, width=480, parent=self)
        form = QFormLayout()
        form.setSpacing(10)

        subjects = self.services.subjects.list_subjects()
        sections = self.services.sections.list_sections()

        sub_cb = QComboBox()
        for s in subjects:
            sub_cb.addItem(s["label"], s["id"])
        sec_cb = QComboBox()

        def _sync_sections() -> None:
            sid = sub_cb.currentData()
            sec_cb.clear()
            allowed = next((set(s["section_ids"]) for s in subjects if s["id"] == sid), set())
            for sec in sections:
                if not allowed or sec["id"] in allowed:
                    sec_cb.addItem(sec["label"], sec["id"])

        sub_cb.currentIndexChanged.connect(_sync_sections)
        if lec:
            sub_cb.setCurrentIndex(max(0, sub_cb.findData(lec["subject_id"])))
        _sync_sections()
        if lec:
            sec_cb.setCurrentIndex(max(0, sec_cb.findData(lec["section_id"])))

        inst = QLineEdit(lec["instructor_name"] if lec else "")
        inst.setPlaceholderText("Defaults to subject instructor")
        room = QLineEdit(lec["room"] if lec and lec["room"] != "—" else "")
        room.setPlaceholderText("e.g. Hall B-204")

        d_edit = QDateEdit()
        d_edit.setCalendarPopup(True)
        d_val = lec["date"] if lec else date.today()
        d_edit.setDate(QDate(d_val.year, d_val.month, d_val.day))

        s_edit = QTimeEdit()
        st_val = lec["start_time"] if lec else time(9, 0)
        s_edit.setTime(QTime(st_val.hour, st_val.minute))

        e_edit = QTimeEdit()
        en_val = lec["end_time"] if lec else time(10, 30)
        e_edit.setTime(QTime(en_val.hour, en_val.minute))

        form.addRow("Subject *", sub_cb)
        form.addRow("Section *", sec_cb)
        form.addRow("Instructor", inst)
        form.addRow("Date *", d_edit)
        form.addRow("Start Time *", s_edit)
        form.addRow("End Time *", e_edit)
        form.addRow("Room", room)
        dlg.body_layout.addLayout(form)

        btns = QHBoxLayout()
        btns.addStretch()
        c_btn = QPushButton("Cancel")
        c_btn.setProperty("variant", "ghost")
        c_btn.clicked.connect(dlg.reject)
        s_btn = QPushButton("Save Lecture")
        s_btn.setProperty("variant", "primary")
        btns.addWidget(c_btn)
        btns.addWidget(s_btn)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            qd, qs, qe = d_edit.date(), s_edit.time(), e_edit.time()
            try:
                self.services.lectures.save_lecture(lec["id"] if lec else None, {
                    "subject_id": sub_cb.currentData(),
                    "section_id": sec_cb.currentData(),
                    "instructor_name": inst.text(),
                    "room": room.text(),
                    "date": date(qd.year(), qd.month(), qd.day()),
                    "start_time": time(qs.hour(), qs.minute()),
                    "end_time": time(qe.hour(), qe.minute()),
                })
                dlg.accept()
                self.toast("Lecture saved.", "success")
                self.refresh()
            except VAIError as exc:
                dlg.show_error(exc.message)

        s_btn.clicked.connect(_save)
        dlg.exec()

    def _delete(self, lec: dict) -> None:
        if QMessageBox.question(self, "Delete Lecture", f"Delete lecture {lec['label']}?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.lectures.delete_lecture(lec["id"])
            self.toast("Lecture deleted.", "warning")
            self.refresh()
        except Exception as exc:
            self.handle_error(exc)
