"""Account Management, RBAC Roles/Permissions editor and Audit Logs."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QPushButton, QScrollArea, QTabWidget, QVBoxLayout, QWidget,
)

from app.core.exceptions import VAIError
from app.core.permissions import P, PERMISSION_DESCRIPTIONS_AR
from app.ui.pages.base_page import BasePage
from app.ui.widgets.glass import GlassCard, GlassDialog, StatusBadge
from app.utils.formatting import fmt_datetime


class AccountsPage(BasePage):
    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(4, 4, 12, 16)
        lay.setSpacing(12)

        lay.addLayout(self.page_header("Access Control", "Manage accounts, RBAC roles and security audit logs"))

        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)

        self._build_accounts_tab()
        self._build_roles_tab()
        self._build_audit_tab()

    # ---- Tab 1: Accounts -----------------------------------------------
    def _build_accounts_tab(self) -> None:
        tab = QWidget()
        tab.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(0, 10, 0, 0)
        tl.setSpacing(12)

        bar = GlassCard(palette=self.pal, radius=14)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        bl.setSpacing(10)
        self.u_search = QLineEdit()
        self.u_search.setPlaceholderText("Search by name or username...")
        self.u_search.textChanged.connect(self._load_users)
        self.u_role = QComboBox()
        self.u_role.currentIndexChanged.connect(self._load_users)
        self.u_status = QComboBox()
        self.u_status.addItem("All Statuses", None)
        self.u_status.addItem("Active", "active")
        self.u_status.addItem("Disabled", "disabled")
        self.u_status.currentIndexChanged.connect(self._load_users)
        add_btn = QPushButton("Add Account")
        add_btn.setProperty("variant", "primary")
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.clicked.connect(lambda: self._open_user_modal(None))
        bl.addWidget(self.u_search, 2)
        bl.addWidget(self.u_role, 1)
        bl.addWidget(self.u_status, 1)
        bl.addWidget(add_btn)
        tl.addWidget(bar)

        tcard = GlassCard(palette=self.pal, radius=16)
        tcl = QVBoxLayout(tcard)
        tcl.setContentsMargins(12, 12, 12, 12)
        self.u_table = self.make_table(["Name", "Username", "Role", "Status", "Last Login", "Actions"])
        tcl.addWidget(self.u_table)
        tl.addWidget(tcard, 1)
        self.tabs.addTab(tab, "Account Management")

    # ---- Tab 2: RBAC Roles ---------------------------------------------
    def _build_roles_tab(self) -> None:
        tab = QWidget()
        tab.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(0, 10, 0, 0)
        tl.setSpacing(12)

        top = QHBoxLayout()
        top.addStretch()
        add_r = QPushButton("New Role")
        add_r.setProperty("variant", "primary")
        add_r.clicked.connect(lambda: self._open_role_modal(None))
        top.addWidget(add_r)
        tl.addLayout(top)

        tcard = GlassCard(palette=self.pal, radius=16)
        tcl = QVBoxLayout(tcard)
        tcl.setContentsMargins(12, 12, 12, 12)
        self.r_table = self.make_table(["Role", "Description", "Users", "Permissions", "Actions"])
        tcl.addWidget(self.r_table)
        tl.addWidget(tcard, 1)
        self.tabs.addTab(tab, "Roles & Permissions")

    # ---- Tab 3: Audit Logs ---------------------------------------------
    def _build_audit_tab(self) -> None:
        tab = QWidget()
        tab.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        tl = QVBoxLayout(tab)
        tl.setContentsMargins(0, 10, 0, 0)
        tl.setSpacing(12)

        bar = GlassCard(palette=self.pal, radius=14)
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(14, 10, 14, 10)
        self.a_search = QLineEdit()
        self.a_search.setPlaceholderText("Filter by actor, action or details...")
        self.a_search.textChanged.connect(self._load_audit)
        ref = QPushButton("Refresh")
        ref.clicked.connect(self._load_audit)
        bl.addWidget(self.a_search, 1)
        bl.addWidget(ref)
        tl.addWidget(bar)

        tcard = GlassCard(palette=self.pal, radius=16)
        tcl = QVBoxLayout(tcard)
        tcl.setContentsMargins(12, 12, 12, 12)
        self.a_table = self.make_table(["Timestamp", "Actor", "Action", "Entity", "Result", "Details"])
        tcl.addWidget(self.a_table)
        tl.addWidget(tcard, 1)
        self.tabs.addTab(tab, "Audit Logs")

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
        except Exception as exc:
            self.handle_error(exc)
            return
        self.tabs.setTabVisible(0, p.has(P.MANAGE_USERS))
        self.tabs.setTabVisible(1, p.has(P.MANAGE_ROLES))
        self.tabs.setTabVisible(2, p.has(P.VIEW_AUDIT_LOGS))
        if p.has(P.MANAGE_USERS):
            self._reload_role_filter()
            self._load_users()
        if p.has(P.MANAGE_ROLES):
            self._load_roles()
        if p.has(P.VIEW_AUDIT_LOGS):
            self._load_audit()

    def _reload_role_filter(self) -> None:
        cur = self.u_role.currentData()
        self.u_role.blockSignals(True)
        self.u_role.clear()
        self.u_role.addItem("All Roles", None)
        for r in self.services.roles.list_roles():
            self.u_role.addItem(r["name"], r["id"])
        self.u_role.setCurrentIndex(max(0, self.u_role.findData(cur)))
        self.u_role.blockSignals(False)

    def _load_users(self) -> None:
        try:
            users = self.services.users.list_users(
                search=self.u_search.text(), role_id=self.u_role.currentData(), status=self.u_status.currentData()
            )
        except Exception as exc:
            self.handle_error(exc)
            return
        self.u_table.setSortingEnabled(False)
        self.u_table.setRowCount(len(users))
        for r, u in enumerate(users):
            self.set_cell(self.u_table, r, 0, u["name"], u["id"])
            self.set_cell(self.u_table, r, 1, u["username"])
            self.set_cell(self.u_table, r, 2, u["role"])
            self.u_table.setCellWidget(r, 3, StatusBadge(u["status"], u["status"]))
            self.set_cell(self.u_table, r, 4, fmt_datetime(u["last_login_at"]))

            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            al.setSpacing(5)
            eb = QPushButton("Edit")
            eb.setProperty("variant", "ghost")
            eb.clicked.connect(lambda _=False, row=u: self._open_user_modal(row))
            pb = QPushButton("Password")
            pb.setProperty("variant", "ghost")
            pb.clicked.connect(lambda _=False, row=u: self._open_password_modal(row))
            tb = QPushButton("Disable" if u["is_active"] else "Enable")
            tb.setProperty("variant", "ghost" if u["is_active"] else "emerald")
            tb.clicked.connect(lambda _=False, row=u: self._toggle_active(row))
            db = QPushButton("Delete")
            db.setProperty("variant", "danger")
            db.clicked.connect(lambda _=False, row=u: self._delete_user(row))
            for b in (eb, pb, tb, db):
                al.addWidget(b)
            self.u_table.setCellWidget(r, 5, act)
        self.u_table.setSortingEnabled(True)
        self.u_table.resizeColumnsToContents()

    def _open_user_modal(self, user: dict | None) -> None:
        """Minimal account model: Name, Username, Password (on create), Role."""
        dlg = GlassDialog("Edit Account" if user else "Add Account", palette=self.pal, width=440, parent=self)
        form = QFormLayout()
        form.setSpacing(10)
        name = QLineEdit(user["name"] if user else "")
        username = QLineEdit(user["username"] if user else "")
        role_cb = QComboBox()
        for r in self.services.roles.list_roles():
            role_cb.addItem(r["name"], r["id"])
        if user:
            role_cb.setCurrentIndex(max(0, role_cb.findData(user["role_id"])))

        form.addRow("Name *", name)
        form.addRow("Username *", username)
        pw = None
        if user is None:
            pw = QLineEdit()
            pw.setEchoMode(QLineEdit.EchoMode.Password)
            pw.setPlaceholderText("Min 8 characters, mixed")
            form.addRow("Password *", pw)
        form.addRow("Role *", role_cb)
        dlg.body_layout.addLayout(form)

        btns = QHBoxLayout()
        btns.addStretch()
        c = QPushButton("Cancel")
        c.setProperty("variant", "ghost")
        c.clicked.connect(dlg.reject)
        s = QPushButton("Save Account")
        s.setProperty("variant", "primary")
        btns.addWidget(c)
        btns.addWidget(s)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            try:
                if user is None:
                    self.services.users.create_user(name.text(), username.text(), pw.text(), role_cb.currentData())
                else:
                    self.services.users.update_user(user["id"], name.text(), username.text(), role_cb.currentData())
                dlg.accept()
                self.toast("Account saved.", "success")
                self._load_users()
            except VAIError as exc:
                dlg.show_error(exc.message)

        s.clicked.connect(_save)
        dlg.exec()

    def _open_password_modal(self, user: dict) -> None:
        dlg = GlassDialog(f"Change Password — {user['username']}", palette=self.pal, width=420, parent=self)
        form = QFormLayout()
        pw1 = QLineEdit()
        pw1.setEchoMode(QLineEdit.EchoMode.Password)
        pw2 = QLineEdit()
        pw2.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("New Password *", pw1)
        form.addRow("Confirm Password *", pw2)
        dlg.body_layout.addLayout(form)
        btns = QHBoxLayout()
        btns.addStretch()
        c = QPushButton("Cancel")
        c.setProperty("variant", "ghost")
        c.clicked.connect(dlg.reject)
        s = QPushButton("Update Password")
        s.setProperty("variant", "primary")
        btns.addWidget(c)
        btns.addWidget(s)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            try:
                self.services.users.set_password(user["id"], pw1.text(), pw2.text())
                dlg.accept()
                self.toast("Password updated.", "success")
            except VAIError as exc:
                dlg.show_error(exc.message)

        s.clicked.connect(_save)
        dlg.exec()

    def _toggle_active(self, user: dict) -> None:
        try:
            self.services.users.set_active(user["id"], not user["is_active"])
            self.toast(f"Account {'disabled' if user['is_active'] else 'enabled'}.", "info")
            self._load_users()
        except Exception as exc:
            self.handle_error(exc)

    def _delete_user(self, user: dict) -> None:
        if QMessageBox.question(self, "Delete Account", f"Delete account '{user['username']}'?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.users.delete_user(user["id"])
            self.toast("Account deleted.", "warning")
            self._load_users()
        except Exception as exc:
            self.handle_error(exc)

    # ---- Roles ---------------------------------------------------------
    def _load_roles(self) -> None:
        roles = self.services.roles.list_roles()
        self.r_table.setSortingEnabled(False)
        self.r_table.setRowCount(len(roles))
        for r, role in enumerate(roles):
            self.set_cell(self.r_table, r, 0, role["name"], role["id"])
            self.set_cell(self.r_table, r, 1, role["description"])
            self.set_cell(self.r_table, r, 2, str(role["users"]))
            self.set_cell(self.r_table, r, 3, f"{len(role['permissions'])} permission(s)")
            act = QWidget()
            al = QHBoxLayout(act)
            al.setContentsMargins(4, 4, 4, 4)
            eb = QPushButton("Edit")
            eb.setProperty("variant", "ghost")
            eb.clicked.connect(lambda _=False, row=role: self._open_role_modal(row))
            al.addWidget(eb)
            if not role["locked"]:
                db = QPushButton("Delete")
                db.setProperty("variant", "danger")
                db.clicked.connect(lambda _=False, row=role: self._delete_role(row))
                al.addWidget(db)
            self.r_table.setCellWidget(r, 4, act)
        self.r_table.setSortingEnabled(True)
        self.r_table.resizeColumnsToContents()

    def _open_role_modal(self, role: dict | None) -> None:
        dlg = GlassDialog("Edit Role" if role else "Create Role", palette=self.pal, width=520, parent=self)
        form = QFormLayout()
        name = QLineEdit(role["name"] if role else "")
        desc = QLineEdit(role["description"] if role else "")
        if role and role["locked"]:
            name.setEnabled(False)
        form.addRow("Role Name *", name)
        form.addRow("Description", desc)
        dlg.body_layout.addLayout(form)

        lbl = QLabel("Permissions")
        lbl.setProperty("role", "muted")
        dlg.body_layout.addWidget(lbl)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(230)
        box = QWidget()
        bl = QVBoxLayout(box)
        selected = set(role["permissions"]) if role else set()
        checks: list[tuple[str, QCheckBox]] = []
        for perm in self.services.roles.list_permissions():
            ar_pair = PERMISSION_DESCRIPTIONS_AR.get(perm["code"])
            label = f"{ar_pair[0]} — {ar_pair[1]}" if ar_pair else f"{perm['code']}  —  {perm['description']}"
            cb = QCheckBox(label)
            cb.setChecked(perm["code"] in selected)
            if role and role["locked"]:
                cb.setEnabled(False)
            bl.addWidget(cb)
            checks.append((perm["code"], cb))
        scroll.setWidget(box)
        dlg.body_layout.addWidget(scroll)

        btns = QHBoxLayout()
        btns.addStretch()
        c = QPushButton("Cancel")
        c.setProperty("variant", "ghost")
        c.clicked.connect(dlg.reject)
        s = QPushButton("Save Role")
        s.setProperty("variant", "primary")
        btns.addWidget(c)
        btns.addWidget(s)
        dlg.body_layout.addLayout(btns)

        def _save() -> None:
            dlg.clear_error()
            try:
                perms = [code for code, cb in checks if cb.isChecked()]
                self.services.roles.save_role(role["id"] if role else None, name.text(), desc.text(), perms)
                dlg.accept()
                self.toast("Role saved.", "success")
                self._load_roles()
            except VAIError as exc:
                dlg.show_error(exc.message)

        s.clicked.connect(_save)
        dlg.exec()

    def _delete_role(self, role: dict) -> None:
        if QMessageBox.question(self, "Delete Role", f"Delete role '{role['name']}'?") != QMessageBox.StandardButton.Yes:
            return
        try:
            self.services.roles.delete_role(role["id"])
            self.toast("Role deleted.", "warning")
            self._load_roles()
        except Exception as exc:
            self.handle_error(exc)

    # ---- Audit Logs ----------------------------------------------------
    def _load_audit(self) -> None:
        try:
            logs = self.services.audit.list_logs(search=self.a_search.text())
        except Exception as exc:
            self.handle_error(exc)
            return
        self.a_table.setSortingEnabled(False)
        self.a_table.setRowCount(len(logs))
        for r, row in enumerate(logs):
            self.set_cell(self.a_table, r, 0, fmt_datetime(row["created_at"]))
            self.set_cell(self.a_table, r, 1, row["actor"])
            self.set_cell(self.a_table, r, 2, row["action"])
            self.set_cell(self.a_table, r, 3, f"{row['entity_type']} #{row['entity_id']}")
            self.a_table.setCellWidget(r, 4, StatusBadge(row["result"].title(), row["result"]))
            self.set_cell(self.a_table, r, 5, row["details"])
        self.a_table.setSortingEnabled(True)
        self.a_table.resizeColumnsToContents()
