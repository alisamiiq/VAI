"""Sections & Departments management page."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from app.core.exceptions import VAIError
from app.core.permissions import P
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import EmptyState, GlassCard, GlassDialog


class SectionsPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(14)

        top = QHBoxLayout()
        top.addLayout(self.page_header("Sections", "Organize academic sections, departments, subjects and students"))
        top.addStretch()
        self.add_btn = QPushButton("Add Section")
        self.add_btn.setProperty("variant", "primary")
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.clicked.connect(lambda: self._open_editor(None))
        top.addWidget(self.add_btn)
        lay.addLayout(top)

        bar = GlassCard(palette=self.pal, radius=14)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText("Search sections or departments...")
        self.search_in.textChanged.connect(self.refresh)
        bl.addWidget(self.search_in)
        lay.addWidget(bar)

        self.table_card = GlassCard(palette=self.pal, radius=16)
        tl = QVBoxLayout(self.table_card)
        tl.setContentsMargins(12, 12, 12, 12)
        self.table = self.make_table(["Section", "Department", "Students", "Subjects", "Actions"])
        tl.addWidget(self.table)
        lay.addWidget(self.table_card, 1)

        self.empty_box = QVBoxLayout()
        lay.addLayout(self.empty_box)

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            can_manage = p.has(P.MANAGE_SECTIONS)
            self.add_btn.setVisible(can_manage)
            rows = self.services.sections.list_sections(search=self.search_in.text())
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
                "sections", "No Sections Yet",
                "Create a section (e.g. Section A — Computer Science) to group students and subjects.",
                action_text="Add Section" if can_manage else None,
                on_action=(lambda: self._open_editor(None)) if can_manage else None,
                palette=self.pal,
            ))
            return

        self.table_card.show()
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for r, sec in enumerate(rows):
            self.set_cell(self.table, r, 0, sec["name"], sec["id"])
            self.set_cell(self.table, r, 1, sec["department"])
            self.set_cell(self.table, r, 2, str(sec["students"]))
            self.set_cell(self.table, r, 3, sec["subjects"])
            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            al.setSpacing(6)
            if can_manage:
                ab = QPushButton("Assign Students")
                ab.setProperty("variant", "ghost")
                ab.clicked.connect(lambda _=False, row=sec: self._assign_students(row))
                eb = QPushButton("Edit")
                eb.setProperty("variant", "ghost")
                eb.clicked.connect(lambda _=False, row=sec: self._open_editor(row))
                db = QPushButton("Delete")
                db.setProperty("variant", "danger")
                db.clicked.connect(lambda _=False, row=sec: self._delete(row))
                al.addWidget(ab)
                al.addWidget(eb)
                al.addWidget(db)
            self.table.setCellWidget(r, 4, act)
        self.table.setSortingEnabled(True)
        self.table.resizeColumnsToContents()

    def _open_editor(self, sec: dict | None) -> None:
        dlg = GlassDialog("Edit Section" if sec else "Add Section", palette=self.pal, width=460, parent=self)
        form = QFormLayout()
        form.setSpacing(10)
        name = QLineEdit(sec["name"] if sec else "")
        name.setPlaceholderText("e.g. 1, 2, A, or Section A")
        dept = QLineEdit(sec["department"] if sec else "")
        dept.setPlaceholderText("e.g. Computer Science")
        form.addRow("Section Name / Number *", name)
        form.addRow("Department *", dept)
        dlg.body_layout.addLayout(form)

        lbl = QLabel("Linked Subjects")
        lbl.setProperty("role", "muted")
        dlg.body_layout.addWidget(lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMaximumHeight(140)
        box_w = QWidget()
        box_l = QVBoxLayout(box_w)
        checks: list[tuple[int, QCheckBox]] = []
        selected = set(sec["subject_ids"]) if sec else set()
        for sub in self.services.subjects.list_subjects():
            cb = QCheckBox(sub["label"])
            cb.setChecked(sub["id"] in selected)
            box_l.addWidget(cb)
            checks.append((sub["id"], cb))
        scroll.setWidget(box_w)
        dlg.body_layout.addWidget(scroll)

        btns = QHBoxLayout()
        btns.addStretch()
        c_btn = QPushButton("Cancel")
        c_btn.setProperty("variant", "ghost")
        c_btn.clicked.connect(dlg.reject)
        s_btn = QPushButton("Save Section")
        s_btn.setProperty("variant", "primary")
        btns.addWidget(c_btn)
        btns.addWidget(s_btn)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            try:
                sub_ids = [sid for sid, cb in checks if cb.isChecked()]
                self.services.sections.save_section(sec["id"] if sec else None, name.text(), dept.text(), sub_ids)
                dlg.accept()
                self.toast("Section saved.", "success")
                self.refresh()
            except VAIError as exc:
                dlg.show_error(exc.message)

        s_btn.clicked.connect(_save)
        dlg.exec()

    def _assign_students(self, sec: dict) -> None:
        dlg = GlassDialog(f"Assign Students to {sec['name']}", palette=self.pal, width=480, parent=self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(260)
        box_w = QWidget()
        box_l = QVBoxLayout(box_w)
        checks: list[tuple[int, QCheckBox]] = []
        for st in self.services.students.list_students():
            cb = QCheckBox(f"{st['full_name']} ({st['student_number']}) — {st['section']}")
            cb.setChecked(st["section_id"] == sec["id"])
            box_l.addWidget(cb)
            checks.append((st["id"], cb))
        scroll.setWidget(box_w)
        dlg.body_layout.addWidget(scroll)

        btns = QHBoxLayout()
        btns.addStretch()
        c_btn = QPushButton("Cancel")
        c_btn.setProperty("variant", "ghost")
        c_btn.clicked.connect(dlg.reject)
        s_btn = QPushButton("Assign Selected")
        s_btn.setProperty("variant", "primary")
        btns.addWidget(c_btn)
        btns.addWidget(s_btn)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            ids = [sid for sid, cb in checks if cb.isChecked()]
            try:
                n = self.services.sections.assign_students(sec["id"], ids)
                dlg.accept()
                self.toast(f"Assigned {n} student(s) to {sec['name']}.", "success")
                self.refresh()
            except Exception as exc:
                dlg.show_error(str(exc))

        s_btn.clicked.connect(_save)
        dlg.exec()

    def _delete(self, sec: dict) -> None:
        if QMessageBox.question(self, "Delete Section", f"Delete {sec['label']}?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.sections.delete_section(sec["id"])
            self.toast("Section deleted.", "warning")
            self.refresh()
        except Exception as exc:
            self.handle_error(exc)
