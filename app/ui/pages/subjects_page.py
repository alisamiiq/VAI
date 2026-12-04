"""Subjects (Courses) management page."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from app.core.exceptions import VAIError
from app.core.permissions import P
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import EmptyState, GlassCard, GlassDialog


class SubjectsPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(14)

        top = QHBoxLayout()
        top.addLayout(self.page_header("Subjects", "Manage university courses, instructors and linked sections"))
        top.addStretch()
        self.add_btn = QPushButton("Add Subject")
        self.add_btn.setProperty("variant", "primary")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(lambda: self._open_editor(None))
        top.addWidget(self.add_btn)
        lay.addLayout(top)

        bar = GlassCard(palette=self.pal, radius=14)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText("Search subjects by code, name or instructor...")
        self.search_in.textChanged.connect(self.refresh)
        bl.addWidget(self.search_in)
        lay.addWidget(bar)

        self.table_card = GlassCard(palette=self.pal, radius=16)
        tl = QVBoxLayout(self.table_card)
        tl.setContentsMargins(12, 12, 12, 12)
        self.table = self.make_table(["Code", "Subject Name", "Instructor", "Sections", "Lectures", "Actions"])
        tl.addWidget(self.table)
        lay.addWidget(self.table_card, 1)

        self.empty_box = QVBoxLayout()
        lay.addLayout(self.empty_box)

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            can_manage = p.has(P.MANAGE_SUBJECTS)
            self.add_btn.setVisible(can_manage)
            rows = self.services.subjects.list_subjects(search=self.search_in.text())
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
                "subjects", "No Subjects Yet",
                "Create your first academic subject and link it to sections.",
                action_text="Add Subject" if can_manage else None,
                on_action=(lambda: self._open_editor(None)) if can_manage else None,
                palette=self.pal,
            ))
            return

        self.table_card.show()
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for r, sub in enumerate(rows):
            self.set_cell(self.table, r, 0, sub["code"], sub["id"])
            self.set_cell(self.table, r, 1, sub["name"])
            self.set_cell(self.table, r, 2, sub["instructor"])
            self.set_cell(self.table, r, 3, sub["sections"])
            self.set_cell(self.table, r, 4, str(sub["lectures"]))
            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            al.setSpacing(6)
            if can_manage:
                eb = QPushButton("Edit")
                eb.setProperty("variant", "ghost")
                eb.clicked.connect(lambda _=False, row=sub: self._open_editor(row))
                db = QPushButton("Delete")
                db.setProperty("variant", "danger")
                db.clicked.connect(lambda _=False, row=sub: self._delete(row))
                al.addWidget(eb)
                al.addWidget(db)
            self.table.setCellWidget(r, 5, act)
        self.table.setSortingEnabled(True)
        self.table.resizeColumnsToContents()

    def _open_editor(self, subject: dict | None) -> None:
        dlg = GlassDialog("Edit Subject" if subject else "Add Subject", palette=self.pal, width=480, parent=self)
        form = QFormLayout()
        form.setSpacing(10)

        code = QLineEdit(subject["code"] if subject else "")
        code.setPlaceholderText("e.g. CS301")
        name = QLineEdit(subject["name"] if subject else "")
        name.setPlaceholderText("e.g. Software Engineering")
        inst_name = QLineEdit(subject["instructor_name"] if subject else "")

        inst_combo = QComboBox()
        inst_combo.addItem("None (Manual Name Only)", None)
        try:
            for u in self.services.users.list_instructors():
                inst_combo.addItem(f"{u['name']} ({u['role']})", u["id"])
        except Exception:
            pass
        if subject and subject["instructor_user_id"]:
            inst_combo.setCurrentIndex(max(0, inst_combo.findData(subject["instructor_user_id"])))

        form.addRow("Subject Code *", code)
        form.addRow("Subject Name *", name)
        form.addRow("Instructor Account", inst_combo)
        form.addRow("Instructor Display Name", inst_name)
        dlg.body_layout.addLayout(form)

        lbl = QLabel("Assigned Sections")
        lbl.setProperty("role", "muted")
        dlg.body_layout.addWidget(lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(140)
        box_w = QWidget()
        box_l = QVBoxLayout(box_w)
        box_l.setContentsMargins(4, 4, 4, 4)
        checks: list[tuple[int, QCheckBox]] = []
        selected = set(subject["section_ids"]) if subject else set()
        for sec in self.services.sections.list_sections():
            cb = QCheckBox(sec["label"])
            cb.setChecked(sec["id"] in selected)
            box_l.addWidget(cb)
            checks.append((sec["id"], cb))
        scroll.setWidget(box_w)
        dlg.body_layout.addWidget(scroll)

        btns = QHBoxLayout()
        btns.addStretch()
        c_btn = QPushButton("Cancel")
        c_btn.setProperty("variant", "ghost")
        c_btn.clicked.connect(dlg.reject)
        s_btn = QPushButton("Save Subject")
        s_btn.setProperty("variant", "primary")
        btns.addWidget(c_btn)
        btns.addWidget(s_btn)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            try:
                sec_ids = [sid for sid, cb in checks if cb.isChecked()]
                self.services.subjects.save_subject(
                    subject["id"] if subject else None, code.text(), name.text(),
                    inst_name.text(), inst_combo.currentData(), sec_ids,
                )
                dlg.accept()
                self.toast("Subject saved.", "success")
                self.refresh()
            except VAIError as exc:
                dlg.show_error(exc.message)

        s_btn.clicked.connect(_save)
        dlg.exec()

    def _delete(self, sub: dict) -> None:
        if QMessageBox.question(self, "Delete Subject", f"Delete {sub['code']} — {sub['name']}?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.subjects.delete_subject(sub["id"])
            self.toast("Subject deleted.", "warning")
            self.refresh()
        except Exception as exc:
            self.handle_error(exc)
