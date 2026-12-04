"""Students directory, CRUD modal and Student Profile modal with attendance chart."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import (
    QComboBox, QFormLayout, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QVBoxLayout, QWidget,
)

from app.core.exceptions import VAIError
from app.core.permissions import P
from app.models import StudentStatus
from app.ui.pages.base_page import BasePage
from app.ui.widgets.charts import BarChart
from app.ui.widgets.glass import EmptyState, GlassCard, GlassDialog, StatusBadge
from app.utils.formatting import fmt_datetime, fmt_percent
from app.utils.qrcode_svg import qr_matrix


class _QrWidget(QWidget):
    """Crisp vector QR code widget painted directly from ``qr_matrix``."""

    def __init__(self, payload: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._mat = qr_matrix(payload)
        self.setFixedSize(98, 98)

    def paintEvent(self, event) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#FFFFFF"))
        n = len(self._mat)
        quiet = 3
        cell = self.width() / (n + quiet * 2)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#0F172A"))
        for r, row in enumerate(self._mat):
            for c, on in enumerate(row):
                if on:
                    p.drawRect(QRectF((c + quiet) * cell, (r + quiet) * cell, cell + 0.3, cell + 0.3))


class StudentsPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        self._rows: list[dict] = []

        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(14)

        top = QHBoxLayout()
        top.addLayout(self.page_header("Students", "Manage university students, biometric IDs and attendance profiles"))
        top.addStretch()
        self.add_btn = QPushButton("Add Student")
        self.add_btn.setProperty("variant", "primary")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(lambda: self._open_editor(None))
        top.addWidget(self.add_btn)
        lay.addLayout(top)

        # Filters bar
        filt_card = GlassCard(palette=self.pal, radius=14)
        fl = QHBoxLayout(filt_card)
        fl.setContentsMargins(14, 10, 14, 10)
        fl.setSpacing(10)
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText("Search by name, Student ID, fingerprint or email...")
        self.search_in.textChanged.connect(self.refresh)
        self.sec_filter = QComboBox()
        self.sec_filter.setMinimumWidth(160)
        self.sec_filter.currentIndexChanged.connect(self.refresh)
        self.status_filter = QComboBox()
        self.status_filter.addItem("All Statuses", None)
        for st in StudentStatus.ALL:
            self.status_filter.addItem(st.title(), st)
        self.status_filter.currentIndexChanged.connect(self.refresh)
        fl.addWidget(self.search_in, 2)
        fl.addWidget(self.sec_filter, 1)
        fl.addWidget(self.status_filter, 1)
        lay.addWidget(filt_card)

        # Table card
        self.table_card = GlassCard(palette=self.pal, radius=16)
        tl = QVBoxLayout(self.table_card)
        tl.setContentsMargins(12, 12, 12, 12)
        self.table = self.make_table(["Student ID", "Full Name", "Department", "Section", "Fingerprint ID", "Status", "Actions"])
        self.table.doubleClicked.connect(self._open_selected_profile)
        tl.addWidget(self.table)
        lay.addWidget(self.table_card, 1)

        self.empty_box = QVBoxLayout()
        lay.addLayout(self.empty_box)

    def _reload_sections_combo(self) -> None:
        cur = self.sec_filter.currentData()
        self.sec_filter.blockSignals(True)
        self.sec_filter.clear()
        self.sec_filter.addItem("All Sections", None)
        try:
            for sec in self.services.sections.list_sections():
                self.sec_filter.addItem(sec["label"], sec["id"])
        except Exception:
            pass
        idx = self.sec_filter.findData(cur)
        self.sec_filter.setCurrentIndex(max(0, idx))
        self.sec_filter.blockSignals(False)

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            can_manage = p.has(P.MANAGE_STUDENTS)
            self.add_btn.setVisible(can_manage)
            self._reload_sections_combo()
            self._rows = self.services.students.list_students(
                search=self.search_in.text(),
                section_id=self.sec_filter.currentData(),
                status=self.status_filter.currentData(),
            )
        except Exception as exc:
            self.handle_error(exc)
            return

        # Clear empty state
        while self.empty_box.count():
            item = self.empty_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not self._rows and not self.search_in.text().strip():
            self.table_card.hide()
            self.empty_box.addWidget(EmptyState(
                "students", "No Students Yet",
                "Add your first student to enroll them in sections and biometric attendance.",
                action_text="Add Student" if can_manage else None,
                on_action=(lambda: self._open_editor(None)) if can_manage else None,
                palette=self.pal,
            ))
            return

        self.table_card.show()
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(self._rows))
        for r, st in enumerate(self._rows):
            self.set_cell(self.table, r, 0, st["student_number"], st["id"])
            self.set_cell(self.table, r, 1, st["full_name"])
            self.set_cell(self.table, r, 2, st["department"])
            self.set_cell(self.table, r, 3, st["section"])
            self.set_cell(self.table, r, 4, st["fingerprint_id"] or "Not Enrolled")
            self.table.setCellWidget(r, 5, StatusBadge(st["status"].title(), st["status"]))

            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            al.setSpacing(6)
            prof_btn = QPushButton("Profile")
            prof_btn.setProperty("variant", "ghost")
            prof_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            prof_btn.clicked.connect(lambda _=False, sid=st["id"]: self._open_profile(sid))
            al.addWidget(prof_btn)
            qr_btn = QPushButton("ID Card (QR)")
            qr_btn.setProperty("variant", "ghost")
            qr_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            qr_btn.clicked.connect(lambda _=False, sid=st["id"]: self._open_id_card(sid))
            al.addWidget(qr_btn)
            if can_manage:
                edit_btn = QPushButton("Edit")
                edit_btn.setProperty("variant", "ghost")
                edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                edit_btn.clicked.connect(lambda _=False, row=st: self._open_editor(row))
                del_btn = QPushButton("Delete")
                del_btn.setProperty("variant", "danger")
                del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                del_btn.clicked.connect(lambda _=False, row=st: self._delete_student(row))
                al.addWidget(edit_btn)
                al.addWidget(del_btn)
            self.table.setCellWidget(r, 6, act)
        self.table.setSortingEnabled(True)
        self.table.resizeColumnsToContents()

    def _open_selected_profile(self) -> None:
        row = self.table.currentRow()
        if row >= 0:
            item = self.table.item(row, 0)
            if item and item.data(Qt.ItemDataRole.UserRole):
                self._open_profile(item.data(Qt.ItemDataRole.UserRole))

    def _open_editor(self, student: dict | None) -> None:
        dlg = GlassDialog("Edit Student" if student else "Add Student", palette=self.pal, width=480, parent=self)
        form = QFormLayout()
        form.setSpacing(10)

        num = QLineEdit(student["student_number"] if student else "")
        name = QLineEdit(student["full_name"] if student else "")
        all_secs = self.services.sections.list_sections()
        depts = sorted({s["department"] for s in all_secs if s.get("department")})
        cur_dept = student["department"] if student and student["department"] != "—" else ""
        if cur_dept and cur_dept not in depts:
            depts.append(cur_dept)

        dept = QComboBox()
        dept.addItem("Select Department", "")
        for d in depts:
            dept.addItem(d, d)
        if cur_dept:
            dept.setCurrentIndex(max(0, dept.findData(cur_dept)))

        sec = QComboBox()

        def _sync_sections(selected_id: int | None = None) -> None:
            chosen = dept.currentData() or ""
            sec.clear()
            sec.addItem("Unassigned", None)
            for s in all_secs:
                if not chosen or s["department"] == chosen:
                    sec.addItem(s["name"] if chosen else s["label"], s["id"])
            if selected_id:
                sec.setCurrentIndex(max(0, sec.findData(selected_id)))

        dept.currentIndexChanged.connect(lambda: _sync_sections(None))
        _sync_sections(student["section_id"] if student else None)

        phone = QLineEdit(student["phone"] if student else "")
        email = QLineEdit(student["email"] if student else "")

        fp_row = QHBoxLayout()
        fp = QLineEdit(student["fingerprint_id"] if student else "")
        fp.setPlaceholderText("e.g. FP-A1B2C3D4")
        enroll_btn = QPushButton("Enroll")
        enroll_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        enroll_btn.clicked.connect(lambda: fp.setText(self.services.biometric.enroll(name.text())))
        fp_row.addWidget(fp, 1)
        fp_row.addWidget(enroll_btn)

        status = QComboBox()
        for st in StudentStatus.ALL:
            status.addItem(st.title(), st)
        if student:
            status.setCurrentIndex(max(0, status.findData(student["status"])))

        form.addRow("Student ID *", num)
        form.addRow("Full Name *", name)
        form.addRow("Department", dept)
        form.addRow("Section", sec)
        form.addRow("Phone", phone)
        form.addRow("Email", email)
        form.addRow("Fingerprint ID", fp_row)
        form.addRow("Status", status)
        dlg.body_layout.addLayout(form)

        btns = QHBoxLayout()
        btns.addStretch()
        cancel = QPushButton("Cancel")
        cancel.setProperty("variant", "ghost")
        cancel.clicked.connect(dlg.reject)
        save = QPushButton("Save Student")
        save.setProperty("variant", "primary")
        save.setCursor(Qt.CursorShape.PointingHandCursor)
        btns.addWidget(cancel)
        btns.addWidget(save)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            try:
                self.services.students.save_student(student["id"] if student else None, {
                    "student_number": num.text(), "full_name": name.text(), "department": dept.currentData() or "",
                    "section_id": sec.currentData(), "phone": phone.text(), "email": email.text(),
                    "fingerprint_id": fp.text(), "status": status.currentData(),
                })
                dlg.accept()
                self.toast("Student saved successfully.", "success")
                self.refresh()
            except VAIError as exc:
                dlg.show_error(exc.message)

        save.clicked.connect(_save)
        dlg.exec()

    def _delete_student(self, student: dict) -> None:
        ans = QMessageBox.question(self, "Delete Student", f"Delete {student['full_name']} ({student['student_number']})?")
        if ans != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.students.delete_student(student["id"])
            self.toast("Student removed.", "warning")
            self.refresh()
        except Exception as exc:
            self.handle_error(exc)

    def _open_profile(self, student_id: int) -> None:
        try:
            data = self.services.students.profile(student_id)
        except Exception as exc:
            self.handle_error(exc)
            return
        st, stats = data["student"], data["stats"]
        dlg = GlassDialog(f"{st['full_name']} — Student Profile", palette=self.pal, width=640, parent=self)

        meta = QGridLayout()
        meta.setSpacing(8)
        for i, (k, v) in enumerate((
            ("Student ID", st["student_number"]),
            ("Department", st["department"]),
            ("Section", st["section"]),
            ("Fingerprint ID", st["fingerprint_id"] or "Not Enrolled"),
            ("Last Attendance", fmt_datetime(stats["last_attendance"])),
            ("Status", st["status"].title()),
        )):
            lbl = QLabel(f"<span style='color:{self.pal.text_muted}'>{k}:</span> <b>{v}</b>")
            meta.addWidget(lbl, i // 2, i % 2)
        dlg.body_layout.addLayout(meta)

        # Stats strip
        strip = QHBoxLayout()
        strip.setSpacing(10)
        for label, val, col in (
            ("ATTENDANCE RATE", fmt_percent(stats["rate"]), self.pal.cyan),
            ("PRESENT", str(stats["present"]), self.pal.emerald),
            ("LATE", str(stats["late"]), self.pal.amber),
            ("ABSENT", str(stats["absent"]), self.pal.danger),
        ):
            c = GlassCard(palette=self.pal, radius=12)
            cl = QVBoxLayout(c)
            cl.setContentsMargins(12, 10, 12, 10)
            l1 = QLabel(label)
            l1.setProperty("role", "kpi-label")
            l2 = QLabel(val)
            l2.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {col};")
            cl.addWidget(l1)
            cl.addWidget(l2)
            strip.addWidget(c)
        dlg.body_layout.addLayout(strip)

        # Student monthly attendance chart
        ct = QLabel("Monthly Attendance Rate")
        ct.setProperty("role", "section")
        dlg.body_layout.addWidget(ct)
        chart = BarChart(start_color=self.pal.cyan, end_color=self.pal.violet, palette=self.pal)
        chart.setFixedHeight(175)
        chart.set_data(data["monthly"], animate=True)
        dlg.body_layout.addWidget(chart)
        dlg.exec()

    def _open_id_card(self, student_id: int) -> None:
        try:
            data = self.services.students.id_card(student_id)
        except Exception as exc:
            self.handle_error(exc)
            return
        st = data["student"]
        dlg = GlassDialog(f"{st['full_name']} — Lecture Attendance Card (QR)", palette=self.pal, width=520, parent=self)
        card = GlassCard(palette=self.pal, radius=16)
        card_v = QVBoxLayout(card)
        card_v.setContentsMargins(18, 16, 18, 14)
        card_v.setSpacing(12)
        row = QHBoxLayout()
        row.setSpacing(18)
        info = QVBoxLayout()
        info.addWidget(QLabel(f"<b>{data['university_name']}</b>"))
        if data.get("college_name"):
            col_l = QLabel(data["college_name"])
            col_l.setStyleSheet(f"color: {self.pal.cyan}; font-weight: 600;")
            info.addWidget(col_l)
        name_l = QLabel(st["full_name"])
        name_l.setStyleSheet("font-size: 17px; font-weight: 700;")
        info.addWidget(name_l)
        id_l = QLabel(f"ID: {st['student_number']}")
        id_l.setStyleSheet(f"color: {self.pal.cyan}; font-weight: 700;")
        info.addWidget(id_l)
        info.addWidget(QLabel(f"Department: {st['department']}"))
        info.addWidget(QLabel(f"Section: {st['section']}"))
        info.addStretch()
        row.addLayout(info, 1)
        row.addWidget(_QrWidget(data["qr_payload"]))
        card_v.addLayout(row)
        note_l = QLabel("ملاحظة: هذه البطاقة مخصصة لتسجيل حضور المحاضرات فقط ولا تُعد هوية جامعية رسمية.")
        note_l.setProperty("role", "muted")
        note_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        note_l.setWordWrap(True)
        card_v.addWidget(note_l)
        dlg.body_layout.addWidget(card)

        btns = QHBoxLayout()
        btns.addStretch()
        copy_btn = QPushButton("Copy QR Code")
        copy_btn.setProperty("variant", "primary")
        copy_btn.clicked.connect(lambda: (QGuiApplication.clipboard().setText(data["qr_payload"]),
                                          self.toast("QR code copied.", "info")))
        btns.addWidget(copy_btn)
        dlg.body_layout.addLayout(btns)
        dlg.exec()
