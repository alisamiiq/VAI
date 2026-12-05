"""Primary-Administrator-Only Master Oversight page (all departments, sections, professors, lectures & accounts)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QHBoxLayout, QHeaderView, QLabel, QPushButton, QTabWidget,
    QTableWidget, QTableWidgetItem, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import GlassCard


class MasterOversightPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(14)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setProperty("variant", "primary")
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        lay.addLayout(self.page_header(
            "Master Oversight (Primary Admin)",
            "Complete view across all departments, sections, professors, lectures, attendance and accounts",
            [refresh_btn],
        ))

        bar = GlassCard(palette=self.pal, radius=14)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        bl.addWidget(QLabel("Department:"))
        self.dept_cb = QComboBox()
        self.dept_cb.currentIndexChanged.connect(self.refresh)
        bl.addWidget(self.dept_cb)
        bl.addStretch()
        self.kpi_lbl = QLabel("")
        self.kpi_lbl.setProperty("role", "muted")
        bl.addWidget(self.kpi_lbl)
        lay.addWidget(bar)

        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)

        # Tab 1: Departments -> Sections -> Lectures & Attendance tree
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Department / Section / Lecture", "Professor / Info", "Present", "Late", "Absent", "Rate"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tabs.addTab(self.tree, "Departments & Sections")

        # Tab 2: Accounts & Professors table
        self.acc_table = QTableWidget(0, 7)
        self.acc_table.setHorizontalHeaderLabels(["Name", "Username", "Role", "Status", "Subjects", "Lectures", "Check-Ins"])
        self.acc_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.acc_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabs.addTab(self.acc_table, "Professors & Accounts")

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            if not p.is_primary:
                return
            sel_dept = self.dept_cb.currentData()
            data = self.services.dashboard.master_overview(department_id=sel_dept)
        except Exception as exc:
            self.handle_error(exc)
            return

        self.dept_cb.blockSignals(True)
        self.dept_cb.clear()
        self.dept_cb.addItem("All Departments", None)
        for d in data["all_departments"]:
            self.dept_cb.addItem(d["name"], d["id"])
        idx = self.dept_cb.findData(sel_dept)
        if idx >= 0:
            self.dept_cb.setCurrentIndex(idx)
        self.dept_cb.blockSignals(False)

        k = data["kpis"]
        self.kpi_lbl.setText(
            f"Depts: {k['departments']} | Sections: {k['sections']} | Students: {k['students']} | "
            f"Lectures: {k['lectures']} | Present: {k['present'] + k['late']} | Absent: {k['absent']} | Rate: {k['attendance_rate']}%"
        )

        self.tree.clear()
        for dept in data["departments"]:
            d_item = QTreeWidgetItem([
                dept["name"],
                f"{dept['section_count']} sections · {dept['student_count']} students",
                str(dept["present"]), str(dept["late"]), str(dept["absent"]), f"{dept['attendance_rate']}%",
            ])
            for sec in dept["sections"]:
                profs = ", ".join(sorted({s["instructor_name"] for s in sec["subjects"] if s["instructor_name"]})) or "—"
                s_item = QTreeWidgetItem([
                    f"Section {sec['name']} ({sec['student_count']} students)",
                    profs,
                    str(sec["present"]), str(sec["late"]), str(sec["absent"]), f"{sec['attendance_rate']}%",
                ])
                for lec in sec["lectures"]:
                    l_item = QTreeWidgetItem([
                        f"{lec['date']} {lec['start_time']} · {lec['subject_code']} {lec['subject_name']} ({lec['room']})",
                        lec["instructor"],
                        str(lec["present"]), str(lec["late"]), str(lec["absent"]), f"{lec['attendance_rate']}%",
                    ])
                    s_item.addChild(l_item)
                d_item.addChild(s_item)
            self.tree.addTopLevelItem(d_item)
            d_item.setExpanded(True)

        accs = data["accounts"]
        self.acc_table.setRowCount(len(accs))
        for r, a in enumerate(accs):
            vals = [
                a["name"], f"@{a['username']}", a["role"],
                "Active" if a["is_active"] else "Disabled",
                ", ".join(a["subjects_list"]) or "—",
                str(a["lectures_count"]), str(a["attendance_recorded"]),
            ]
            for c, v in enumerate(vals):
                self.acc_table.setItem(r, c, QTableWidgetItem(v))
