"""End-to-end automated verification of VAI security, RBAC, attendance, reports and backup."""
from __future__ import annotations

import tempfile
import unittest
from datetime import date, time
from pathlib import Path

from openpyxl import load_workbook
from sqlalchemy import select

from app.core.config import AppConfig
from app.core.exceptions import AuthenticationError, ConflictError, PermissionDeniedError
from app.models import User
from app.reports import export_report_to_excel
from app.services.attendance_service import ScanOutcome
from app.services.container import ServiceContainer


class TestVAICore(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        p = Path(self._tmp.name)
        cfg = AppConfig(data_dir=p, database_url="sqlite:///" + (p / "vai_test.db").as_posix())
        cfg.ensure_dirs()
        self.tmp_dir = p
        self.svc = ServiceContainer(cfg)

    def tearDown(self) -> None:
        self.svc.shutdown()
        self._tmp.cleanup()

    def _setup_admin(self) -> None:
        self.assertFalse(self.svc.auth.has_administrator())
        self.svc.auth.create_initial_administrator("System Admin", "admin", "AdminPass123", "AdminPass123")
        self.assertTrue(self.svc.auth.has_administrator())

    def _ensure_staff_role(self, name: str) -> int:
        from app.core.permissions import P
        roles = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}
        if name in roles:
            return roles[name]
        self.svc.roles.save_role(None, name, f"Custom {name} role", [
            P.VIEW_ASSIGNED_SUBJECTS, P.MANAGE_ASSIGNED_LECTURES, P.MANAGE_SUBJECTS,
            P.VIEW_STUDENTS, P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE, P.VIEW_REPORTS, P.EXPORT_EXCEL,
        ])
        return {r["name"]: r["id"] for r in self.svc.roles.list_roles()}[name]

    def test_first_run_replay_and_argon2_hashing(self) -> None:
        self._setup_admin()
        # Replaying initial setup must be rejected
        with self.assertRaises(ConflictError):
            self.svc.auth.create_initial_administrator("Evil", "admin2", "AdminPass123", "AdminPass123")

        # Password must be stored as Argon2id hash, never plaintext
        with self.svc.db.session() as s:
            u = s.scalar(select(User).where(User.username == "admin"))
            self.assertTrue(u.password_hash.startswith("$argon2id$"))
            self.assertNotIn("AdminPass123", u.password_hash)

    def test_rbac_backend_enforcement_and_disabled_account(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        prof_role_id = self._ensure_staff_role("Professor")
        roles = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}
        prof = self.svc.users.create_user("Dr. Ahmed", "ahmed", "ProfPass123", prof_role_id)

        # Duplicate username must fail
        with self.assertRaises(ConflictError):
            self.svc.users.create_user("Other", "ahmed", "ProfPass123", roles["Professor"])

        # Login as Professor -> cannot create users or manage settings
        self.svc.auth.logout()
        self.svc.auth.login("ahmed", "ProfPass123")
        with self.assertRaises(PermissionDeniedError):
            self.svc.users.create_user("X", "userx", "Pass12345", roles["Student"])
        with self.assertRaises(PermissionDeniedError):
            self.svc.settings.update({"university_name": "Hacked"})

        # Disable Professor as Admin -> login must be blocked
        self.svc.auth.logout()
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.users.set_active(prof["id"], False)
        self.svc.auth.logout()
        with self.assertRaises(AuthenticationError):
            self.svc.auth.login("ahmed", "ProfPass123")

        # Re-enable Professor, reset password from Primary Admin, and verify login with new password
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.users.set_active(prof["id"], True)
        self.svc.users.set_password(prof["id"], "NewProfPass99", "NewProfPass99")
        admin2 = self.svc.users.create_user("Second Admin", "admin2", "SecondAdm99", roles["Administrator"])
        primary_id = self.svc.users.list_users()[0]["id"]

        self.svc.auth.logout()
        self.svc.auth.login("ahmed", "NewProfPass99")
        self.svc.auth.logout()

        # Secondary admin cannot delete, disable, or reset the Primary Administrator's password
        self.svc.auth.login("admin2", "SecondAdm99")
        with self.assertRaises(PermissionDeniedError):
            self.svc.users.set_password(primary_id, "HackPass99", "HackPass99")
        with self.assertRaises(PermissionDeniedError):
            self.svc.users.set_active(primary_id, False)
        with self.assertRaises(PermissionDeniedError):
            self.svc.users.delete_user(primary_id)
        # Primary admin CAN reset secondary admin's password
        self.svc.auth.logout()
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.users.update_user(admin2["id"], "Second Admin", "admin2", roles["Administrator"],
                                   new_password="ResetByRoot99")

    def test_biometric_attendance_rules_reports_excel_and_backup(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")

        sec_a = self.svc.sections.save_section(None, "الشعبة أ", "علوم الحاسوب", [])
        sec_b = self.svc.sections.save_section(None, "الشعبة ب", "علوم الحاسوب", [])
        sub_id = self.svc.subjects.save_subject(None, "CS301", "هندسة البرمجيات", "د. علي", None, [sec_a])

        fp1 = self.svc.biometric.enroll("s1")
        fp2 = self.svc.biometric.enroll("s2")
        self.svc.students.save_student(None, {"student_number": "2026101", "full_name": "محمد حسن",
                                              "section_id": sec_a, "fingerprint_id": fp1})
        self.svc.students.save_student(None, {"student_number": "2026102", "full_name": "سارة خالد",
                                              "section_id": sec_b, "fingerprint_id": fp2})

        lec_id = self.svc.lectures.save_lecture(None, {
            "subject_id": sub_id, "section_id": sec_a, "date": date.today(),
            "start_time": time(9, 0), "end_time": time(10, 30), "room": "قاعة 1",
        })
        self.svc.lectures.start_session(lec_id)

        # 1. Valid scan -> SUCCESS
        r_ok = self.svc.attendance.record_by_fingerprint(lec_id, fp1)
        self.assertEqual(r_ok.outcome, ScanOutcome.SUCCESS)

        # 2. Duplicate scan -> DUPLICATE
        r_dup = self.svc.attendance.record_by_fingerprint(lec_id, fp1)
        self.assertEqual(r_dup.outcome, ScanOutcome.DUPLICATE)

        # 3. Wrong section -> NOT_ASSIGNED
        r_sec = self.svc.attendance.record_by_fingerprint(lec_id, fp2)
        self.assertEqual(r_sec.outcome, ScanOutcome.NOT_ASSIGNED)

        # 4. Unknown fingerprint -> NOT_FOUND
        r_unk = self.svc.attendance.record_by_fingerprint(lec_id, "FP-UNKNOWN")
        self.assertEqual(r_unk.outcome, ScanOutcome.NOT_FOUND)

        # 4b. Student QR ID Card generation + QR attendance auto-detecting active lecture
        st3_id = self.svc.students.save_student(None, {"student_number": "2026103", "full_name": "زيد كريم",
                                                       "section_id": sec_a})
        card = self.svc.students.id_card(st3_id)
        self.assertIn("<svg", card["qr_svg"])
        r_qr = self.svc.attendance.record_by_qr(None, card["qr_payload"])
        self.assertEqual(r_qr.outcome, ScanOutcome.SUCCESS)
        r_qr_dup = self.svc.attendance.record_by_qr(None, card["qr_payload"])
        self.assertEqual(r_qr_dup.outcome, ScanOutcome.DUPLICATE)
        r_qr_bad = self.svc.attendance.record_by_qr(None, "VAI:STU:2026103:FAKE0000")
        self.assertEqual(r_qr_bad.outcome, ScanOutcome.NOT_FOUND)

        # 4c. Attendance timing = "end" disables late threshold (even for past start_time)
        self.svc.settings.update({"attendance_timing": "end", "late_threshold_minutes": 1})
        st4_id = self.svc.students.save_student(None, {"student_number": "2026104", "full_name": "نور علي",
                                                       "section_id": sec_a})
        lec_early = self.svc.lectures.save_lecture(None, {
            "subject_id": sub_id, "section_id": sec_a, "date": date.today(),
            "start_time": time(0, 1), "end_time": time(0, 30), "room": "قاعة 2",
        })
        self.svc.lectures.start_session(lec_early)
        r_exit = self.svc.attendance.record_by_qr(lec_early, self.svc.students.id_card(st4_id)["qr_payload"])
        self.assertEqual(r_exit.outcome, ScanOutcome.SUCCESS)
        self.assertEqual(r_exit.status, "present")

        # 5. All 7 report types + Arabic Excel export
        for key in ("student", "section", "subject", "daily", "monthly", "absence", "percentage"):
            rep = self.svc.reports.generate(key)
            self.assertIsNotNone(rep.columns)
        xlsx = export_report_to_excel(self.svc.reports.generate("student"), self.tmp_dir / "arabic.xlsx",
                                      university_name="جامعة بغداد")
        wb = load_workbook(str(xlsx))
        vals = [cell.value for row in wb.active.iter_rows() for cell in row if cell.value]
        self.assertTrue(any("محمد حسن" in str(v) for v in vals))

        # 5b. Bulk Section A4 Attendance Cards + Excel Student Import
        sec_cards = self.svc.students.section_id_cards(sec_a)
        self.assertGreaterEqual(len(sec_cards["cards"]), 2)
        from io import BytesIO
        from openpyxl import Workbook
        wb_in = Workbook()
        ws_in = wb_in.active
        ws_in.append(["الرقم الجامعي", "الاسم الكامل", "القسم", "الشعبة"])
        ws_in.append(["2026999", "حسين كريم", "علوم الحاسوب", "1"])
        buf = BytesIO()
        wb_in.save(buf)
        imp = self.svc.students.import_from_excel(buf.getvalue())
        self.assertEqual(imp["added"], 1)

        # 5c. Per-lecture Arabic RTL Excel (green ✔ حاضر / red ✖ غائب) + Full multi-sheet Excel export
        from app.reports import export_full_workbook
        lec_rep = self.svc.reports.lecture_report(lec_id)
        self.assertGreaterEqual(len(lec_rep.rows), 2)
        lec_xlsx = export_report_to_excel(lec_rep, self.tmp_dir / "lecture.xlsx")
        self.assertTrue(lec_xlsx.is_file())
        wb_lec = load_workbook(str(lec_xlsx))
        ws_lec = wb_lec.active
        self.assertTrue(ws_lec.views.sheetView[0].rightToLeft)
        all_txt = " ".join(str(c.value or "") for row in ws_lec.iter_rows() for c in row)
        self.assertIn("اسم الطالب", all_txt)
        self.assertIn("الحضور", all_txt)
        self.assertIn("طريقة التسجيل", all_txt)
        self.assertNotIn("Student ID", all_txt)
        self.assertNotIn("Period:", all_txt)
        self.assertNotIn("Generated:", all_txt)
        present_cells = [c for row in ws_lec.iter_rows() for c in row if c.value == "✔ حاضر"]
        absent_cells = [c for row in ws_lec.iter_rows() for c in row if c.value == "✖ غائب"]
        self.assertTrue(present_cells, "Expected at least one ✔ حاضر cell in lecture Excel")
        self.assertTrue(absent_cells, "Expected at least one ✖ غائب cell in lecture Excel")
        self.assertEqual(present_cells[0].fill.fgColor.rgb, "FFDCFCE7")
        self.assertEqual(present_cells[0].font.color.rgb, "FF15803D")
        self.assertEqual(absent_cells[0].fill.fgColor.rgb, "FFFEE2E2")
        self.assertEqual(absent_cells[0].font.color.rgb, "FFB91C1C")
        full_xlsx = export_full_workbook([
            ("الطلبة", ["الرقم الجامعي", "الاسم"], [["2026101", "محمد حسن"]]),
            ("سجل الحضور", ["الرقم الجامعي", "الحضور"], [["2026101", "present"], ["2026104", "absent"]]),
        ], self.tmp_dir / "all_data.xlsx")
        wb_full = load_workbook(str(full_xlsx))
        self.assertEqual(len(wb_full.sheetnames), 2)
        ws_att = wb_full["سجل الحضور"]
        self.assertEqual(ws_att["B4"].value, "✔ حاضر")
        self.assertEqual(ws_att["B4"].fill.fgColor.rgb, "FFDCFCE7")
        self.assertEqual(ws_att["B5"].value, "✖ غائب")
        self.assertEqual(ws_att["B5"].fill.fgColor.rgb, "FFFEE2E2")

        # 6. SQLite Backup + JSON Export/Import
        bak = self.svc.backup.backup_database()
        self.assertTrue(bak.is_file())
        jpath = self.svc.backup.export_json(self.tmp_dir / "export.json")
        counts = self.svc.backup.import_json(jpath)
        self.assertEqual(counts["students"], 0)  # idempotent merge, zero duplicates

        # 7. Audit logs recorded
        logs = self.svc.audit.list_logs()
        self.assertGreaterEqual(len(logs), 8)

    def test_security_hardening_http_csrf_headers_and_formula_injection(self) -> None:
        import json
        import threading
        from http.server import ThreadingHTTPServer
        from urllib.error import HTTPError
        from urllib.request import Request, urlopen

        from app.core.config import _normalise_db_url
        from app.reports import ReportData
        from app.services.base import ContextTokenStore
        from app.web.server import make_handler, make_wsgi_app

        self.assertEqual(_normalise_db_url("postgres://u:p@h/db"), "postgresql+psycopg://u:p@h/db")
        self.assertEqual(_normalise_db_url("postgresql://u:p@h/db"), "postgresql+psycopg://u:p@h/db")

        # 1. Excel formula injection neutralization
        rep = ReportData("sec", "Test/:*?[Sheet]", "Now", ["Col"], [["=CMD|' /C calc'!A0"]])
        fx = export_report_to_excel(rep, self.tmp_dir / "safe.xlsx")
        wb = load_workbook(str(fx))
        self.assertNotIn("/", wb.active.title)
        self.assertEqual(wb.active["A5"].value, "'=CMD|' /C calc'!A0")

        # 2. HTTP security headers, CSRF enforcement, cookie flags & path traversal
        web_svc = ServiceContainer(self.svc.config, tokens=ContextTokenStore())
        web_svc.auth.create_initial_administrator("Admin", "admin", "AdminPass123", "AdminPass123")
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(web_svc))
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            base = f"http://127.0.0.1:{port}"
            # Security headers on GET
            with urlopen(f"{base}/api/auth/status") as r:
                self.assertEqual(r.headers.get("X-Frame-Options"), "DENY")
                self.assertEqual(r.headers.get("X-Content-Type-Options"), "nosniff")
                self.assertIn("default-src 'self'", r.headers.get("Content-Security-Policy", ""))

            # Path traversal blocked
            req_trav = Request(f"{base}/static/..%2fserver.py")
            with self.assertRaises(HTTPError) as ctx_trav:
                urlopen(req_trav)
            self.assertEqual(ctx_trav.exception.code, 404)
            ctx_trav.exception.close()

            # POST without CSRF header rejected with 403
            body = json.dumps({"username": "admin", "password": "AdminPass123"}).encode("utf-8")
            req_no_csrf = Request(f"{base}/api/auth/login", data=body,
                                  headers={"Content-Type": "application/json"}, method="POST")
            with self.assertRaises(HTTPError) as ctx_csrf:
                urlopen(req_no_csrf)
            self.assertEqual(ctx_csrf.exception.code, 403)
            ctx_csrf.exception.close()

            # POST with cross-site Origin rejected with 403
            req_bad_origin = Request(
                f"{base}/api/auth/login", data=body,
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1", "Origin": "https://evil.example"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as ctx_orig:
                urlopen(req_bad_origin)
            self.assertEqual(ctx_orig.exception.code, 403)
            ctx_orig.exception.close()

            # Legitimate POST with X-VAI-CSRF succeeds & issues HttpOnly SameSite=Strict cookie
            req_ok = Request(f"{base}/api/auth/login", data=body,
                             headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST")
            with urlopen(req_ok) as r_login:
                cookie = r_login.headers.get("Set-Cookie", "")
                self.assertIn("HttpOnly", cookie)
                self.assertIn("SameSite=Strict", cookie)

            # 3. Verify PEP-3333 WSGI entrypoint (used by Vercel)
            import io
            wsgi_fn = make_wsgi_app(web_svc)
            captured: dict = {}
            out_chunks = wsgi_fn(
                {"REQUEST_METHOD": "GET", "PATH_INFO": "/api/auth/status", "QUERY_STRING": "", "wsgi.input": io.BytesIO(b"")},
                lambda status, headers: captured.update(status=status, headers=dict(headers)),
            )
            self.assertTrue(captured["status"].startswith("200"))
            self.assertIn(b"has_administrator", b"".join(out_chunks))
        finally:
            httpd.shutdown()
            httpd.server_close()
            web_svc.shutdown()

    def test_offline_first_two_way_sync(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")

        # Seed local DB with Student 1, Lecture 1, Attendance 1
        sec1 = self.svc.sections.save_section(None, "1", "CS", [])
        sub1 = self.svc.subjects.save_subject(None, "CS101", "Intro CS", "Dr. Local", None, [sec1])
        self.svc.students.save_student(None, {
            "student_number": "2026101", "full_name": "Local Student",
            "section_id": sec1, "fingerprint_id": "FP-L1",
        })
        lec1 = self.svc.lectures.save_lecture(None, {
            "subject_id": sub1, "section_id": sec1, "date": date.today(),
            "start_time": time(9, 0), "end_time": time(10, 0), "room": "Hall L1",
        })
        self.svc.lectures.start_session(lec1)
        self.assertEqual(self.svc.attendance.record_by_fingerprint(lec1, "FP-L1").outcome, ScanOutcome.SUCCESS)

        # Create a second independent DB representing Cloud (Neon/PostgreSQL)
        cloud_dir = self.tmp_dir / "cloud"
        cloud_cfg = AppConfig(
            data_dir=cloud_dir,
            database_url="sqlite:///" + (cloud_dir / "cloud.db").as_posix(),
        )
        cloud_cfg.ensure_dirs()
        cloud_svc = ServiceContainer(cloud_cfg)
        try:
            cloud_svc.auth.create_initial_administrator("Admin", "admin", "AdminPass123", "AdminPass123")
            cloud_svc.auth.login("admin", "AdminPass123")
            sec2 = cloud_svc.sections.save_section(None, "2", "CS", [])
            sub2 = cloud_svc.subjects.save_subject(None, "CS202", "Cloud Systems", "Dr. Cloud", None, [sec2])
            cloud_svc.students.save_student(None, {
                "student_number": "2026202", "full_name": "Cloud Student",
                "section_id": sec2, "fingerprint_id": "FP-C1",
            })
            lec2 = cloud_svc.lectures.save_lecture(None, {
                "subject_id": sub2, "section_id": sec2, "date": date.today(),
                "start_time": time(11, 0), "end_time": time(12, 0), "room": "Hall C1",
            })
            cloud_svc.lectures.start_session(lec2)
            self.assertEqual(cloud_svc.attendance.record_by_fingerprint(lec2, "FP-C1").outcome, ScanOutcome.SUCCESS)

            # First two-way sync: local <-> cloud
            res1 = self.svc.sync.sync_now(remote_url=cloud_svc.db.url)
            self.assertTrue(res1["online"])
            self.assertEqual(res1["status"], "synced")
            self.assertEqual(res1["pushed"]["students"], 1)
            self.assertEqual(res1["pushed"]["attendance"], 1)
            self.assertEqual(res1["pulled"]["students"], 1)
            self.assertEqual(res1["pulled"]["attendance"], 1)

            # Both databases now have both students and both attendance records
            self.assertEqual(len(self.svc.students.list_students()), 2)
            self.assertEqual(len(cloud_svc.students.list_students()), 2)

            # Second sync must be 100% idempotent (zero duplicates)
            res2 = self.svc.sync.sync_now(remote_url=cloud_svc.db.url)
            self.assertTrue(res2["online"])
            self.assertEqual(sum(res2["pushed"].values()), 0)
            self.assertEqual(sum(res2["pulled"].values()), 0)

            # Unreachable remote returns clean offline status without crashing
            res_off = self.svc.sync.sync_now(remote_url="sqlite:///:invalid:/nonexistent/dir/x.db")
            self.assertFalse(res_off["online"])
            self.assertEqual(res_off["status"], "offline")
        finally:
            cloud_svc.shutdown()

    def test_master_oversight_primary_admin_only(self) -> None:
        self._setup_admin()
        p_primary = self.svc.auth.login("admin", "AdminPass123")
        self.assertTrue(p_primary.is_primary)

        # Create secondary Administrator + Professor
        prof_role_id = self._ensure_staff_role("Professor")
        roles = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}
        self.svc.users.create_user("Second Admin", "admin2", "AdminPass123", roles["Administrator"])
        prof = self.svc.users.create_user("Dr. Ali", "drali", "ProfPass123", prof_role_id)

        sec_id = self.svc.sections.save_section(None, "A1", "Computer Science", [])
        sub_id = self.svc.subjects.save_subject(None, "CS401", "AI Systems", "Dr. Ali", prof["id"], [sec_id])
        self.svc.students.save_student(None, {
            "student_number": "2026901", "full_name": "Ali Hassan", "section_id": sec_id, "fingerprint_id": "FP-M1",
        })
        self.svc.students.save_student(None, {
            "student_number": "2026902", "full_name": "Noor Karim", "section_id": sec_id, "fingerprint_id": "FP-M2",
        })
        lec_id = self.svc.lectures.save_lecture(None, {
            "subject_id": sub_id, "section_id": sec_id, "date": date.today(),
            "start_time": time(8, 30), "end_time": time(10, 0), "room": "Hall 3",
        })
        self.svc.lectures.start_session(lec_id)
        self.svc.attendance.record_by_fingerprint(lec_id, "FP-M1")
        self.svc.lectures.close_session(lec_id)

        # Primary Administrator sees everything across all departments, sections, professors, lectures & accounts
        ov = self.svc.dashboard.master_overview()
        self.assertEqual(ov["kpis"]["departments"], 1)
        self.assertEqual(ov["kpis"]["sections"], 1)
        self.assertEqual(ov["kpis"]["students"], 2)
        self.assertEqual(ov["kpis"]["lectures"], 1)
        self.assertEqual(ov["kpis"]["present"] + ov["kpis"]["late"], 1)
        self.assertEqual(ov["kpis"]["absent"], 1)
        self.assertEqual(ov["departments"][0]["sections"][0]["lectures"][0]["instructor"], "Dr. Ali")
        self.assertGreaterEqual(len(ov["accounts"]), 3)

        # Secondary Administrator MUST be denied (strictly Primary Admin only)
        self.svc.auth.logout()
        p_sec = self.svc.auth.login("admin2", "AdminPass123")
        self.assertFalse(p_sec.is_primary)
        with self.assertRaises(PermissionDeniedError):
            self.svc.dashboard.master_overview()

        # Professor MUST be denied
        self.svc.auth.logout()
        p_prof = self.svc.auth.login("drali", "ProfPass123")
        self.assertFalse(p_prof.is_primary)
        with self.assertRaises(PermissionDeniedError):
            self.svc.dashboard.master_overview()

    def test_centralized_departments_and_professor_lecture_workflow(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        prof_role_id = self._ensure_staff_role("Professor")
        doc_role_id = self._ensure_staff_role("Doctor")
        self.svc.users.create_user("Prof A", "profa", "ProfPass123", prof_role_id)
        self.svc.users.create_user("Dr. B", "docb", "ProfPass123", doc_role_id)

        # Admin creates Departments -> Sections -> Students centrally
        d_cs = self.svc.sections.create_department("CS")
        self.assertEqual(d_cs["name"], "CS")
        sec_a = self.svc.sections.save_section(None, "Sec-A", "CS", [])
        st_a = self.svc.students.save_student(None, {
            "student_number": "2026A01", "full_name": "Student A", "section_id": sec_a, "fingerprint_id": "FP-A1",
        })
        self.svc.auth.logout()

        # Professor A logs in: sees ready sections/students, cannot add/delete students/sections
        pa = self.svc.auth.login("profa", "ProfPass123")
        self.assertTrue(pa.is_instructor_scoped)
        self.assertEqual(len(self.svc.sections.list_departments()), 1)
        self.assertEqual(len(self.svc.sections.list_sections()), 1)
        self.assertEqual(len(self.svc.students.list_students()), 1)
        with self.assertRaises(PermissionDeniedError):
            self.svc.students.delete_student(st_a)
        with self.assertRaises(PermissionDeniedError):
            self.svc.sections.delete_section(sec_a)

        # Professor A creates subject & lecture for ready Section A and records attendance
        sub_a = self.svc.subjects.save_subject(None, "CSA1", "Algorithms A", "", None, [])
        lec_a = self.svc.lectures.save_lecture(None, {
            "subject_id": sub_a, "section_id": sec_a, "date": date.today(),
            "start_time": time(9, 0), "end_time": time(10, 0), "room": "H1",
        })
        self.svc.lectures.start_session(lec_a)
        self.assertEqual(self.svc.attendance.record_by_fingerprint(lec_a, "FP-A1").outcome, ScanOutcome.SUCCESS)
        self.svc.auth.logout()

        # Doctor B logs in: also sees ready Section A & students, cannot touch Prof A's subject
        self.svc.auth.login("docb", "ProfPass123")
        self.assertEqual(len(self.svc.sections.list_sections()), 1)
        self.assertEqual(len(self.svc.students.list_students()), 1)
        with self.assertRaises(PermissionDeniedError):
            self.svc.subjects.delete_subject(sub_a)
        self.svc.auth.logout()

        # Primary Admin sees everything in Master Oversight
        self.svc.auth.login("admin", "AdminPass123")
        ov = self.svc.dashboard.master_overview()
        self.assertEqual(ov["kpis"]["departments"], 1)
        self.assertEqual(ov["kpis"]["sections"], 1)
        self.assertEqual(ov["kpis"]["students"], 1)
        self.assertEqual(ov["kpis"]["present"] + ov["kpis"]["late"], 1)

    def test_excused_quick_rollcall_pwa_and_student_portal(self) -> None:
        import io
        from app.services.base import ContextTokenStore
        from app.web.server import make_wsgi_app

        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        roles = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}

        sec_id = self.svc.sections.save_section(None, "S1", "Engineering", [])
        sub_id = self.svc.subjects.save_subject(None, "ENG101", "Physics", "Dr. Omar", None, [sec_id])
        st_id = self.svc.students.save_student(None, {
            "student_number": "2026555", "full_name": "Zaid Ali", "section_id": sec_id,
        })
        st_qr = self.svc.students.id_card(st_id)["qr_payload"]

        lec1 = self.svc.lectures.save_lecture(None, {
            "subject_id": sub_id, "section_id": sec_id, "date": date.today(),
            "start_time": time(9, 0), "end_time": time(10, 0), "room": "H1",
        })
        lec2 = self.svc.lectures.save_lecture(None, {
            "subject_id": sub_id, "section_id": sec_id, "date": date.today(),
            "start_time": time(11, 0), "end_time": time(12, 0), "room": "H1",
        })
        self.svc.lectures.start_session(lec1)
        self.svc.lectures.start_session(lec2)

        # Quick Roll-Call: mark present on lec1, excused on lec2
        r0 = self.svc.attendance.roster(lec1)
        self.assertEqual(len(r0["students"]), 1)
        self.assertEqual(r0["students"][0]["status"], "unmarked")

        self.svc.attendance.mark_student(lec1, st_id, "present")
        self.svc.attendance.mark_student(lec2, st_id, "excused")
        r2 = self.svc.attendance.roster(lec2)
        self.assertEqual(r2["counts"]["excused"], 1)

        # Student Portal: excused must NOT count as absent; QR ID Card works for own student
        self.svc.auth.logout()
        self.svc.auth.login_by_qr(st_qr)
        prof = self.svc.students.profile(None)
        self.assertEqual(prof["stats"]["present"], 1)
        self.assertEqual(prof["stats"]["excused"], 1)
        self.assertEqual(prof["stats"]["absent"], 0)
        self.assertEqual(prof["stats"]["rate"], 100.0)
        card = self.svc.students.id_card(prof["student"]["id"])
        self.assertIn("<svg", card["qr_svg"])

        # PWA assets served cleanly over WSGI
        web_svc = ServiceContainer(self.svc.config, tokens=ContextTokenStore())
        try:
            wsgi_fn = make_wsgi_app(web_svc)
            for pth in ("/manifest.json", "/sw.js", "/static/vai-icon.svg"):
                cap: dict = {}
                chunks = wsgi_fn(
                    {"REQUEST_METHOD": "GET", "PATH_INFO": pth, "QUERY_STRING": "", "wsgi.input": io.BytesIO(b"")},
                    lambda st, hdrs: cap.update(status=st),
                )
                self.assertTrue(cap["status"].startswith("200"), f"{pth} failed: {cap}")
                self.assertTrue(len(b"".join(chunks)) > 50)
        finally:
            web_svc.shutdown()

    def test_auto_student_account_and_qr_login(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        sec_id = self.svc.sections.save_section(None, "Q1", "Computer Science", [])
        # Adding a student must AUTOMATICALLY create their Student account (zero manual work)
        st_id = self.svc.students.save_student(None, {
            "student_number": "2026888", "full_name": "Mariam Saad", "section_id": sec_id,
        })
        # Staff Accounts list stays clean (no Student accounts), while Student account exists in DB
        self.assertNotIn("2026888", [u["username"] for u in self.svc.users.list_users()])
        self.assertIn("2026888", [u["username"] for u in self.svc.users.list_users(include_students=True)])

        card = self.svc.students.id_card(st_id)
        qr_payload = card["qr_payload"]
        self.svc.auth.logout()

        # Unsigned or forged QR MUST be rejected
        with self.assertRaises(AuthenticationError):
            self.svc.auth.login_by_qr("2026888")
        with self.assertRaises(AuthenticationError):
            self.svc.auth.login_by_qr("VAI:STU:2026888:BADTAG00")

        # Valid signed Attendance QR logs the student straight into their portal!
        p_stu = self.svc.auth.login_by_qr(qr_payload)
        self.assertEqual(p_stu.role, "Student")
        self.assertEqual(p_stu.username, "2026888")
        prof = self.svc.students.profile(None)
        self.assertEqual(prof["student"]["full_name"], "Mariam Saad")

    def test_stage_student_transfer_and_quick_start_lecture(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        prof_role_id = self._ensure_staff_role("Professor")
        prof = self.svc.users.create_user("Dr. Tariq", "dtariq", "ProfPass123", prof_role_id)

        sec1 = self.svc.sections.save_section(None, "1", "هندسة تقنيات البرمجيات والذكاء الاصطناعي", [], stage="المرحلة الأولى")
        sec2 = self.svc.sections.save_section(None, "2", "هندسة تقنيات البرمجيات والذكاء الاصطناعي", [], stage="المرحلة الثانية")
        sub = self.svc.subjects.save_subject(None, "AI101", "Foundations of AI", "Dr. Tariq", prof["id"], [sec1, sec2])

        st1 = self.svc.students.save_student(None, {
            "student_number": "2026701", "full_name": "Hassan Ali", "section_id": sec1, "fingerprint_id": "FP-T1",
        })
        st_row = [s for s in self.svc.students.list_students(section_id=sec1) if s["id"] == st1][0]
        self.assertEqual(st_row["stage"], "المرحلة الأولى")

        # Quick Start Lecture from Dashboard with Professor + Subject + Section + "end" timing
        ql = self.svc.lectures.quick_start({
            "instructor_user_id": prof["id"],
            "subject_id": sub,
            "section_id": sec1,
            "attendance_timing": "end",
            "room": "Lab 2",
        })
        self.assertEqual(ql["status"], "active")
        self.assertEqual(ql["attendance_timing"], "end")
        self.assertEqual(self.svc.attendance.record_by_fingerprint(ql["id"], "FP-T1").status, "present")

        # Transfer student to Section 2 (المرحلة الثانية) — attendance history stays intact!
        moved = self.svc.sections.transfer_students(sec2, from_section_id=sec1, student_ids=[st1])
        self.assertEqual(moved, 1)
        st_after = [s for s in self.svc.students.list_students(section_id=sec2) if s["id"] == st1][0]
        self.assertEqual(st_after["stage"], "المرحلة الثانية")
        self.assertEqual(len(self.svc.attendance.list_records(student_id=st1)), 1)

    def test_nfc_attendance_uid_and_ndef_signed_payload(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        sec = self.svc.sections.save_section(None, "N1", "Computer Science", [], stage="المرحلة الثالثة")
        sub = self.svc.subjects.save_subject(None, "NFC1", "IoT Systems", "Dr. Ali", None, [sec])
        st_uid = self.svc.students.save_student(None, {
            "student_number": "2026301", "full_name": "Noor NFC", "section_id": sec, "nfc_uid": "04:AA:BB:CC:11",
        })
        st_ndef = self.svc.students.save_student(None, {
            "student_number": "2026302", "full_name": "Ali NDEF", "section_id": sec,
        })
        lec = self.svc.lectures.save_lecture(None, {
            "subject_id": sub, "section_id": sec, "instant": True,
        })
        self.svc.lectures.start_session(lec)

        # 1. Hardware NFC UID tap
        r1 = self.svc.attendance.record_by_nfc(lec, nfc_uid="04:AA:BB:CC:11")
        self.assertTrue(r1.ok)
        self.assertEqual(r1.student["id"], st_uid)

        # 2. Signed NDEF VAI payload on NFC
        ndef_payload = self.svc.students.id_card(st_ndef)["qr_payload"]
        r2 = self.svc.attendance.record_by_nfc(lec, qr_payload=ndef_payload)
        self.assertTrue(r2.ok)
        self.assertEqual(r2.student["id"], st_ndef)

        # 3. Unknown NFC UID rejected cleanly
        r_unk = self.svc.attendance.record_by_nfc(lec, nfc_uid="FF:FF:FF:FF")
        self.assertFalse(r_unk.ok)
        self.assertEqual(r_unk.outcome, ScanOutcome.NOT_FOUND)

    def test_telegram_bot_and_auto_excel_on_lecture_close(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        doc_role_id = self._ensure_staff_role("Doctor")
        inst = self.svc.users.create_user("Dr. Tariq", "drtariq", "TariqPass123", doc_role_id)

        sec = self.svc.sections.save_section(None, "T1", "Software", [], stage="المرحلة الأولى")
        sub = self.svc.subjects.save_subject(None, "TG101", "Telegram Ops", "Dr. Tariq", inst["id"], [sec])
        st = self.svc.students.save_student(None, {
            "student_number": "2026401", "full_name": "Zaid Student", "section_id": sec,
        })

        # Configure fake bot token & capture outgoing Telegram calls
        self.svc.settings.update({"telegram_bot_token": "123456:FAKE_TOKEN", "telegram_auto_send_excel": True})
        sent_messages: list[tuple[str, str]] = []
        sent_docs: list[tuple[str, str, bytes, str]] = []
        self.svc.telegram._api = lambda method, payload=None, **kw: (  # type: ignore[method-assign]
            sent_messages.append((str((payload or {}).get("chat_id", "")), str((payload or {}).get("text", ""))))
            if method in ("sendMessage", "editMessageText") else None
        ) or {"ok": True, "result": {}}
        self.svc.telegram._send_document = lambda cid, fname, data, caption="", **kw: (  # type: ignore[method-assign]
            sent_docs.append((str(cid), fname, data, caption)) or {"ok": True}
        )

        # 1. Link Primary Admin (chat 1001) & Instructor (chat 2002) via /login
        self.svc.telegram.handle_update({
            "message": {"message_id": 1, "chat": {"id": 1001}, "from": {"username": "admin_tg"},
                        "text": "/login admin AdminPass123"}
        })
        self.svc.telegram.handle_update({
            "message": {"message_id": 2, "chat": {"id": 2002}, "from": {"username": "tariq_tg"},
                        "text": "/login drtariq TariqPass123"}
        })
        self.assertTrue(any("تم تسجيل الدخول" in m[1] for m in sent_messages if m[0] == "1001"))
        self.assertTrue(any("تم تسجيل الدخول" in m[1] for m in sent_messages if m[0] == "2002"))

        # 2. Instructor quick-starts a lecture via Telegram callback, marks attendance, and closes it
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb1", "from": {"id": 2002},
                               "message": {"message_id": 10, "chat": {"id": 2002}},
                               "data": f"quick:go:{sub}:{sec}:start"}
        })
        lecs = self.svc.lectures.list_lectures()
        self.assertEqual(len(lecs), 1)
        lid = lecs[0]["id"]

        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb2", "from": {"id": 2002},
                               "message": {"message_id": 10, "chat": {"id": 2002}},
                               "data": f"att:mark:{lid}:{st}:present:0"}
        })
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb3", "from": {"id": 2002},
                               "message": {"message_id": 10, "chat": {"id": 2002}},
                               "data": f"lec:close:{lid}"}
        })

        # 3. Exercise every Admin menu button to guarantee zero KeyErrors / broken callbacks
        for cb_data in (
            "nav:menu", "nav:dashboard", "nav:master",
            "quick:start", f"quick:subj:{sub}", f"quick:sec:{sub}:{sec}",
            "lec:list:0", f"lec:view:{lid}", f"att:roster:{lid}:0",
            "dept:list", f"sec:view:{sec}",
            "stu:menu", f"stu:view:{st}",
            "subj:list",
            "rep:menu", "rep:gen:daily", "rep:gen:percentage", "rep:workbook",
            "acc:list", "set:menu", "set:toggle:auto_mark_absent",
        ):
            self.svc.telegram.handle_update({
                "callback_query": {"id": f"cb_{cb_data}", "from": {"id": 1001},
                                   "message": {"message_id": 20, "chat": {"id": 1001}},
                                   "data": cb_data}
            })

        # 4. Both Primary Admin (1001) and Instructor (2002) received the .xlsx Excel report, with zero errors!
        self.assertFalse(any("حدث خطأ" in m[1] or "⚠️" in m[1] for m in sent_messages),
                         f"Unexpected bot error message: {[m for m in sent_messages if 'حدث خطأ' in m[1] or '⚠️' in m[1]]}")
        doc_cids = [d[0] for d in sent_docs]
        self.assertIn("1001", doc_cids)
        self.assertIn("2002", doc_cids)
        self.assertTrue(all(d[1].endswith(".xlsx") and len(d[2]) > 500 for d in sent_docs))

    def test_department_materials_upload_download_and_telegram(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        d_sw = self.svc.sections.create_department("Software & AI")
        d_net = self.svc.sections.create_department("Networks")
        sec_sw = self.svc.sections.save_section(None, "S1", "Software & AI", [], stage="المرحلة الأولى")
        st_sw = self.svc.students.save_student(None, {
            "student_number": "2026501", "full_name": "Ali SW", "section_id": sec_sw,
        })

        pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
        m_sw = self.svc.materials.upload_material(d_sw["id"], "AI Lecture 1", "ai_lec1.pdf", pdf_bytes)
        m_net = self.svc.materials.upload_material(d_net["id"], "Net Lecture 1", "net_lec1.pdf", pdf_bytes)
        self.assertEqual(len(self.svc.materials.list_materials(department_id=d_sw["id"])), 1)

        # Student in Software & AI sees ONLY Software & AI files and cannot upload/delete
        stu_qr = self.svc.students.id_card(st_sw)["qr_payload"]
        self.svc.auth.logout()
        self.svc.auth.login_by_qr(stu_qr)
        stu_mats = self.svc.materials.list_materials()
        self.assertEqual([m["id"] for m in stu_mats], [m_sw["id"]])
        fname, mime, raw = self.svc.materials.download_material(m_sw["id"])
        self.assertEqual(fname, "ai_lec1.pdf")
        self.assertEqual(raw, pdf_bytes)
        with self.assertRaises(PermissionDeniedError):
            self.svc.materials.download_material(m_net["id"])
        with self.assertRaises(PermissionDeniedError):
            self.svc.materials.upload_material(d_sw["id"], "Hack", "hack.pdf", pdf_bytes)

        # Telegram Bot: admin uploads PDF via document message and downloads it
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.settings.update({"telegram_bot_token": "123456:FAKE_TOKEN"})
        sent_docs: list[tuple[str, str, bytes]] = []
        self.svc.telegram._api = lambda *a, **kw: {"ok": True, "result": {}}  # type: ignore[method-assign]
        self.svc.telegram._send_document = lambda cid, fn, data, *a, **kw: (  # type: ignore[method-assign]
            sent_docs.append((str(cid), fn, data)) or {"ok": True}
        )
        self.svc.telegram._download_tg_file = lambda fid: pdf_bytes  # type: ignore[method-assign]

        self.svc.telegram.handle_update({
            "message": {"message_id": 1, "chat": {"id": 5001}, "from": {"username": "admin"},
                        "text": "/login admin AdminPass123"}
        })
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb_up", "from": {"id": 5001},
                               "message": {"message_id": 5, "chat": {"id": 5001}},
                               "data": f"mat:up:{d_sw['id']}"}
        })
        self.svc.telegram.handle_update({
            "message": {"message_id": 6, "chat": {"id": 5001}, "from": {"username": "admin"},
                        "text": "AI Lecture 2"}
        })
        self.svc.telegram.handle_update({
            "message": {"message_id": 7, "chat": {"id": 5001}, "from": {"username": "admin"},
                        "text": "ملزمة الفصل الثاني مع الأمثلة"}
        })
        self.svc.telegram.handle_update({
            "message": {"message_id": 8, "chat": {"id": 5001}, "from": {"username": "admin"},
                        "document": {"file_id": "tg_doc_1", "file_name": "ai_lec2.pdf", "mime_type": "application/pdf"}}
        })
        sw_mats = self.svc.materials.list_materials(department_id=d_sw["id"])
        self.assertEqual(len(sw_mats), 2)
        self.assertEqual(sw_mats[0]["description"], "ملزمة الفصل الثاني مع الأمثلة")
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb_dl", "from": {"id": 5001},
                               "message": {"message_id": 7, "chat": {"id": 5001}},
                               "data": f"mat:dl:{sw_mats[0]['id']}"}
        })
        self.assertTrue(any(d[2] == pdf_bytes for d in sent_docs))

        # Student logs in to Telegram Bot using their signed QR code and downloads their department PDF
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb_stu_auth", "from": {"id": 6001},
                               "message": {"message_id": 10, "chat": {"id": 6001}},
                               "data": "auth:stu_login"}
        })
        self.svc.telegram.handle_update({
            "message": {"message_id": 11, "chat": {"id": 6001}, "from": {"username": "ali_stu"},
                        "text": stu_qr}
        })
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb_stu_mats", "from": {"id": 6001},
                               "message": {"message_id": 12, "chat": {"id": 6001}},
                               "data": "mat:menu"}
        })
        self.svc.telegram.handle_update({
            "callback_query": {"id": "cb_stu_dl", "from": {"id": 6001},
                               "message": {"message_id": 13, "chat": {"id": 6001}},
                               "data": f"mat:dl:{m_sw['id']}"}
        })
        self.assertIn("6001", [d[0] for d in sent_docs])

    def test_dual_study_mode_complete_isolation(self) -> None:
        import json
        import os
        import threading
        from http.server import ThreadingHTTPServer
        from urllib.error import HTTPError
        from urllib.request import Request, urlopen
        from app.core.config import load_config
        from app.services.base import ContextTokenStore
        from app.web.server import StudyModeRegistry, make_handler

        # Verify config resolution for morning vs evening (both SQLite and Postgres schema)
        old_db = os.environ.get("DATABASE_URL")
        try:
            os.environ.pop("DATABASE_URL", None)
            os.environ["VAI_DATA_DIR"] = self._tmp.name
            cfg_m = load_config("morning")
            cfg_e = load_config("evening")
            self.assertTrue(cfg_m.database_url.endswith("vai.db"))
            self.assertTrue(cfg_e.database_url.endswith("vai_evening.db"))
            self.assertIsNone(cfg_e.db_schema)

            os.environ["DATABASE_URL"] = "postgresql://u:p@localhost:5432/vai"
            cfg_pg_m = load_config("morning")
            cfg_pg_e = load_config("evening")
            self.assertIsNone(cfg_pg_m.db_schema)
            self.assertEqual(cfg_pg_e.db_schema, "evening")
        finally:
            os.environ.pop("VAI_DATA_DIR", None)
            if old_db is not None:
                os.environ["DATABASE_URL"] = old_db
            else:
                os.environ.pop("DATABASE_URL", None)

        # Build isolated Morning & Evening containers
        svc_m = ServiceContainer(AppConfig(
            data_dir=Path(self._tmp.name),
            database_url=f"sqlite:///{(Path(self._tmp.name) / 'm.db').as_posix()}",
            auth_secret="DualModeSecretKey1234567890!", study_mode="morning",
        ), tokens=ContextTokenStore())
        svc_e = ServiceContainer(AppConfig(
            data_dir=Path(self._tmp.name),
            database_url=f"sqlite:///{(Path(self._tmp.name) / 'e.db').as_posix()}",
            auth_secret="DualModeSecretKey1234567890!", study_mode="evening",
        ), tokens=ContextTokenStore())
        registry = StudyModeRegistry(morning=svc_m, evening=svc_e)
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(registry))
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            base = f"http://127.0.0.1:{port}"
            svc_m.auth.create_initial_administrator("Morning Admin", "madmin", "MorningPass123", "MorningPass123")
            svc_m.auth.login("madmin", "MorningPass123")
            svc_m.sections.create_department("Morning Software Dept")
            svc_m.auth.logout()

            # Evening is completely clean & uninitialized
            self.assertFalse(svc_e.auth.has_administrator())
            svc_e.auth.create_initial_administrator("Evening Admin", "eadmin", "EveningPass123", "EveningPass123")
            svc_e.auth.login("eadmin", "EveningPass123")
            e_sec = svc_e.sections.save_section(None, "E1", "Evening Software Dept", [])
            e_stu = svc_e.students.save_student(None, {
                "student_number": "2026999", "full_name": "Evening Student", "section_id": e_sec,
            })
            e_qr = svc_e.students.id_card(e_stu)["qr_payload"]
            svc_e.auth.logout()

            # Login to Morning via HTTP -> gets Morning cookie, rejected on Evening!
            r_m = urlopen(Request(
                f"{base}/api/auth/login",
                data=json.dumps({"username": "madmin", "password": "MorningPass123", "study_mode": "morning"}).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            ))
            m_cookie = r_m.headers.get("Set-Cookie", "").split(";")[0]
            with urlopen(Request(f"{base}/api/departments", headers={"Cookie": m_cookie, "X-VAI-Study": "morning"})) as r_md:
                m_depts = json.loads(r_md.read().decode())
                self.assertEqual([d["name"] for d in m_depts], ["Morning Software Dept"])

            with self.assertRaises(HTTPError) as ctx_cross:
                urlopen(Request(f"{base}/api/departments", headers={"Cookie": m_cookie, "X-VAI-Study": "evening"}))
            self.assertEqual(ctx_cross.exception.code, 401)
            ctx_cross.exception.close()

            # Student QR from Evening auto-resolves to Evening even if study_mode='morning'
            with urlopen(Request(
                f"{base}/api/auth/login-qr",
                data=json.dumps({"qr_payload": e_qr, "study_mode": "morning"}).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            )) as r_qr:
                qr_data = json.loads(r_qr.read().decode())
                self.assertEqual(qr_data["study_mode"], "evening")
                self.assertEqual(qr_data["user"]["username"], "2026999")
        finally:
            httpd.shutdown()
            httpd.server_close()
            registry.shutdown()

    def test_multi_college_saas_isolation(self) -> None:
        self._setup_admin()
        p_dev = self.svc.auth.login("admin", "AdminPass123")
        self.assertTrue(p_dev.is_platform_developer)
        self.svc.settings.update({"university_name": "Root Global Uni", "college_name": "Root Global Col"})

        # 1. Developer creates two isolated College Accounts directly
        col_1 = self.svc.platform.create_college(
            "College of Engineering",
            admin_name="Eng Admin", admin_username="eng_admin", admin_password="EngPass123",
        )
        col_2 = self.svc.platform.create_college(
            "College of Science",
            admin_name="Sci Admin", admin_username="sci_admin", admin_password="SciPass123",
        )
        self.assertEqual(len(self.svc.platform.list_colleges()), 2)
        self.svc.auth.logout()

        # 2. College 1 creates CS dept + CS101 + student; sees ONLY its own College name (no global leakage)
        self.svc.auth.login("eng_admin", "EngPass123")
        ov_col1 = self.svc.dashboard.overview()
        self.assertEqual(ov_col1["university_name"], "")
        self.assertEqual(ov_col1["college_name"], "College of Engineering")
        sec1 = self.svc.sections.save_section(None, "A", "Computer Science", [])
        self.svc.subjects.save_subject(None, "CS101", "Intro CS", "Dr. One", None, [sec1])
        self.svc.students.save_student(None, {"student_number": "2026701", "full_name": "Eng Student", "section_id": sec1})
        with self.assertRaises(PermissionDeniedError):
            self.svc.platform.list_colleges()
        self.svc.auth.logout()

        # 3. College 2 can use SAME dept name & subject code, sees ZERO data from College 1
        self.svc.auth.login("sci_admin", "SciPass123")
        self.assertEqual(self.svc.sections.list_departments(), [])
        self.assertEqual(self.svc.students.list_students(), [])
        sec2 = self.svc.sections.save_section(None, "A", "Computer Science", [])
        self.svc.subjects.save_subject(None, "CS101", "Science CS", "Dr. Two", None, [sec2])
        self.assertEqual(len(self.svc.sections.list_departments()), 1)
        self.svc.auth.logout()

        # 4. Developer overview shows global counts & suspends College 1 -> College 1 Admin blocked
        self.svc.auth.login("admin", "AdminPass123")
        ov = self.svc.platform.developer_overview()
        self.assertEqual(ov["totals"]["colleges"], 2)
        self.assertEqual(ov["totals"]["students"], 1)
        self.svc.platform.set_college_active(col_1["id"], False)
        self.svc.auth.logout()
        with self.assertRaises(AuthenticationError):
            self.svc.auth.login("eng_admin", "EngPass123")

        # 5. Deleting College 1 cascades cleanly across departments, sections, subjects, students, lectures
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.platform.delete_college(col_1["id"])
        self.assertEqual(len(self.svc.platform.list_colleges()), 1)
        self.assertEqual(self.svc.platform.developer_overview()["totals"]["students"], 0)

    def test_full_http_api_smoke_all_functions(self) -> None:
        import base64
        import json
        import threading
        from http.cookiejar import CookieJar
        from http.server import ThreadingHTTPServer
        from urllib.request import HTTPCookieProcessor, Request, build_opener
        from app.services.base import ContextTokenStore
        from app.web.server import make_handler

        web_svc = ServiceContainer(AppConfig(
            data_dir=Path(self._tmp.name),
            database_url=f"sqlite:///{(Path(self._tmp.name) / 'e2e.db').as_posix()}",
            auth_secret="E2ESmokeSecretKey1234567890!",
        ), tokens=ContextTokenStore())
        web_svc.auth.create_initial_administrator("Dev Admin", "admin", "AdminPass123", "AdminPass123")
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(web_svc))
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()

        def new_client():
            return build_opener(HTTPCookieProcessor(CookieJar()))

        def req_json(opener, method: str, path: str, body: dict | None = None):
            data = json.dumps(body).encode("utf-8") if body is not None else None
            hdrs = {"X-VAI-CSRF": "1"} if method != "GET" else {}
            if data is not None:
                hdrs["Content-Type"] = "application/json"
            with opener.open(Request(f"http://127.0.0.1:{port}{path}", data=data, headers=hdrs, method=method)) as r:
                raw = r.read()
                return json.loads(raw.decode("utf-8")) if raw else {}

        def req_bytes(opener, path: str) -> bytes:
            with opener.open(Request(f"http://127.0.0.1:{port}{path}", method="GET")) as r:
                return r.read()

        try:
            # 1. Developer creates College Accounts directly (Morning & Evening) -> toggles -> activates
            c_dev = new_client()
            st = req_json(c_dev, "GET", "/api/auth/status")
            self.assertTrue(st["has_administrator"])
            me = req_json(c_dev, "POST", "/api/auth/login", {"username": "admin", "password": "AdminPass123"})
            self.assertTrue(me["user"]["is_platform_developer"])
            req_json(c_dev, "POST", "/api/roles", {
                "name": "Doctor", "description": "Instructor",
                "permissions": [
                    "view_assigned_subjects", "manage_assigned_lectures", "manage_subjects",
                    "view_students", "record_attendance", "view_attendance", "view_reports",
                ],
            })
            col = req_json(c_dev, "POST", "/api/platform/colleges", {
                "name": "", "admin_name": "Col Admin",
                "admin_username": "col_mgr", "admin_password": "ColPass1234",
            })
            col_ev = req_json(c_dev, "POST", "/api/platform/colleges", {
                "name": "Engineering Evening", "admin_name": "Ev Admin",
                "admin_username": "col_ev", "admin_password": "ColPass1234",
            })
            req_json(c_dev, "POST", f"/api/platform/colleges/{col['id']}/toggle", {"active": False})
            req_json(c_dev, "POST", f"/api/platform/colleges/{col['id']}/toggle", {"active": True})
            self.assertEqual(len(req_json(c_dev, "GET", "/api/platform/colleges")), 2)

            # 2. College Admin logs in, names their own College & University, and exercises EVERY endpoint
            c_col = new_client()
            req_json(c_col, "POST", "/api/auth/login", {"username": "col_mgr", "password": "ColPass1234"})
            dash0 = req_json(c_col, "GET", "/api/dashboard")
            self.assertFalse(dash0["college_named"])
            req_json(c_col, "PUT", "/api/settings", {
                "college_name": "Engineering Morning",
                "university_name": "Baghdad Tech Uni",
            })
            dash = req_json(c_col, "GET", "/api/dashboard")
            self.assertTrue(dash["college_named"])
            self.assertEqual(dash["university_name"], "Baghdad Tech Uni")
            self.assertEqual(dash["college_name"], "Engineering Morning")
            req_json(c_col, "GET", "/api/master-overview")

            dept = req_json(c_col, "POST", "/api/departments", {"name": "Software AI"})
            sec = req_json(c_col, "POST", "/api/sections", {
                "name": "5", "department": "Software AI", "stage": "المرحلة الثانية", "subject_ids": [],
            })
            roles = {r["name"]: r["id"] for r in req_json(c_col, "GET", "/api/roles")["roles"]}
            doc = req_json(c_col, "POST", "/api/users", {
                "name": "Dr. Zaid", "username": "drzaid", "password": "DoctorPass123", "role_id": roles["Doctor"],
            })
            self.assertTrue(any(u["username"] == "drzaid" for u in req_json(c_col, "GET", "/api/instructors")))
            subj = req_json(c_col, "POST", "/api/subjects", {
                "code": "AI202", "name": "Neural Nets", "instructor_name": "Dr. Zaid",
                "instructor_user_id": doc["id"], "section_ids": [sec["id"]],
            })
            stu = req_json(c_col, "POST", "/api/students", {
                "student_number": "2026901", "full_name": "Ali Sami", "section_id": sec["id"],
            })
            card = req_json(c_col, "GET", f"/api/students/{stu['id']}/id-card")
            req_json(c_col, "GET", f"/api/sections/{sec['id']}/id-cards")

            pdf_bytes = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
            mat = req_json(c_col, "POST", "/api/materials", {
                "department_id": dept["id"], "title": "Lecture 1", "description": "Intro PDF",
                "filename": "lec1.pdf", "mime_type": "application/pdf",
                "file_b64": base64.b64encode(pdf_bytes).decode("ascii"),
            })
            self.assertEqual(req_bytes(c_col, f"/api/materials/{mat['id']}/download"), pdf_bytes)

            lec = req_json(c_col, "POST", "/api/lectures/quick-start", {
                "subject_id": subj["id"], "section_id": sec["id"], "instructor_user_id": doc["id"],
                "attendance_timing": "start",
            })
            req_json(c_col, "GET", f"/api/attendance/roster/{lec['id']}")
            req_json(c_col, "POST", "/api/attendance/mark", {"lecture_id": lec["id"], "student_id": stu["id"], "status": "present"})
            req_json(c_col, "POST", f"/api/lectures/{lec['id']}/close", {})
            self.assertGreater(len(req_bytes(c_col, f"/api/lectures/{lec['id']}/excel")), 500)
            self.assertIn(b"Neural Nets", req_bytes(c_col, f"/api/lectures/{lec['id']}/print"))
            self.assertEqual(len(req_json(c_col, "GET", "/api/attendance")), 1)
            req_json(c_col, "GET", "/api/reports?type=daily")
            self.assertGreater(len(req_bytes(c_col, "/api/reports/excel?type=daily")), 500)
            self.assertGreater(len(req_bytes(c_col, "/api/reports/excel-all")), 500)
            self.assertEqual(len(req_json(c_col, "GET", f"/api/students?department_id={dept['id']}")), 1)
            stu_xlsx = req_bytes(c_col, "/api/students/export-excel")
            self.assertTrue(stu_xlsx.startswith(b"PK\x03\x04") and len(stu_xlsx) > 500)
            student_portal_html = req_bytes(new_client(), "/student")
            self.assertIn(b"auth-screen", student_portal_html)
            req_json(c_col, "GET", "/api/settings")
            self.assertIn(b"students", req_bytes(c_col, "/api/backup/json"))

            # 3. Doctor & Student QR logins over HTTP
            from urllib.error import HTTPError
            c_doc = new_client()
            req_json(c_doc, "POST", "/api/auth/login", {"username": "drzaid", "password": "DoctorPass123"})
            self.assertEqual(len(req_json(c_doc, "GET", "/api/lectures")), 1)
            with self.assertRaises(HTTPError) as ctx_doc_exp:
                req_bytes(c_doc, "/api/students/export-excel")
            self.assertEqual(ctx_doc_exp.exception.code, 403)
            ctx_doc_exp.exception.close()

            c_stu = new_client()
            req_json(c_stu, "POST", "/api/auth/login-qr", {"qr_payload": card["qr_payload"]})
            req_json(c_stu, "GET", "/api/students/me/profile")
            self.assertEqual(len(req_json(c_stu, "GET", "/api/materials")), 1)
            with self.assertRaises(HTTPError) as ctx_stu_exp:
                req_bytes(c_stu, "/api/students/export-excel")
            self.assertEqual(ctx_stu_exp.exception.code, 403)
            ctx_stu_exp.exception.close()

            # 4. Cascade delete both College Accounts cleanly -> all developer totals zero
            req_json(c_dev, "DELETE", f"/api/platform/colleges/{col['id']}")
            req_json(c_dev, "DELETE", f"/api/platform/colleges/{col_ev['id']}")
            dev_tot = req_json(c_dev, "GET", "/api/platform/overview")["totals"]
            for k_stat in ("colleges", "departments", "sections", "subjects", "students", "users", "lectures", "attendance", "materials"):
                self.assertEqual(dev_tot[k_stat], 0, f"Expected {k_stat}==0 after deletion, got {dev_tot[k_stat]}")
        finally:
            httpd.shutdown()
            httpd.server_close()
            web_svc.shutdown()

    def test_edit_college_and_isolated_telegram_bots(self) -> None:
        self.svc.auth.create_initial_administrator("Dev Admin", "admin", "AdminPass123", "AdminPass123")
        self.svc.auth.login("admin", "AdminPass123")
        col1 = self.svc.platform.create_college(
            "College A", admin_name="Admin A", admin_username="col_a", admin_password="ColAPass123"
        )
        col2 = self.svc.platform.create_college(
            "College B", admin_name="Admin B", admin_username="col_b", admin_password="ColBPass123"
        )
        updated_col = self.svc.platform.update_college(
            col1["id"], name="College A Updated", admin_username="col_a2", new_password="ColA2Pass123"
        )
        self.assertEqual(updated_col["name"], "College A Updated")

        # Developer configures ONE single unified platform bot and custom Doctor role
        self._ensure_staff_role("Doctor")
        self.svc.settings.update({
            "telegram_bot_token": "999:UNIFIED_ROOT_TOKEN",
            "telegram_webhook_secret": "unified_secret",
            "telegram_admin_chat_id": "9000",
        })
        self.svc.auth.logout()

        with self.assertRaises(AuthenticationError):
            self.svc.auth.login("col_a", "ColAPass123")

        # College A cannot view or modify platform bot credentials
        self.svc.auth.login("col_a2", "ColA2Pass123")
        cfg_a = self.svc.settings.get_all()
        self.assertEqual(cfg_a["telegram_bot_token"], "")
        self.assertEqual(cfg_a["telegram_webhook_secret"], "")
        self.assertEqual(cfg_a["telegram_admin_chat_id"], "")
        for key, val in (
            ("telegram_bot_token", "111:TOKEN_A"),
            ("telegram_webhook_secret", "secret_a"),
            ("telegram_admin_chat_id", "1001"),
        ):
            with self.assertRaises(PermissionDeniedError):
                self.svc.settings.update({key: val})
        with self.assertRaises(PermissionDeniedError):
            self.svc.telegram.setup_webhook("https://example.com")
        # Unified bot token resolves to Developer's bot regardless of active user
        self.assertEqual(self.svc.telegram.bot_token(), "999:UNIFIED_ROOT_TOKEN")
        self.assertEqual(self.svc.telegram.webhook_secret(), "unified_secret")

        # College A creates a doctor, section, subject, student and enables auto Excel
        self.svc.settings.update({"telegram_auto_send_excel": True})
        roles = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}
        doc_a = self.svc.users.create_user("Dr. A", "doc_a", "DocAPass123", roles["Doctor"])
        self.svc.sections.create_department("CS")
        sec_a = self.svc.sections.save_section(None, "A1", "CS", [])
        sub_a = self.svc.subjects.save_subject(None, "CS101", "Intro CS", "Dr. A", doc_a["id"], [sec_a])
        self.svc.students.save_student(None, {"student_number": "2026101", "full_name": "Student A", "section_id": sec_a})
        self.svc.auth.logout()

        # College B also cannot view or modify platform bot credentials
        self.svc.auth.login("col_b", "ColBPass123")
        self.assertEqual(self.svc.settings.get_all()["telegram_bot_token"], "")
        with self.assertRaises(PermissionDeniedError):
            self.svc.settings.update({"telegram_bot_token": "222:TOKEN_B"})
        self.assertEqual(self.svc.telegram.bot_token(), "999:UNIFIED_ROOT_TOKEN")
        self.svc.auth.logout()

        # All accounts link to the ONE unified bot; verify strict per-college Excel dispatch isolation
        sent_docs: list[str] = []
        orig_api = self.svc.telegram._api
        orig_doc = self.svc.telegram._send_document
        self.svc.telegram._api = lambda m, payload=None, **kw: {"ok": True, "result": {}}  # type: ignore[method-assign]
        self.svc.telegram._send_document = lambda cid, fn, data, *a, **kw: (sent_docs.append(str(cid)) or {"ok": True})  # type: ignore[method-assign]
        try:
            self.svc.telegram.handle_update({"message": {"chat": {"id": 1001}, "text": "/login col_a2 ColA2Pass123", "from": {"first_name": "A"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 1002}, "text": "/login doc_a DocAPass123", "from": {"first_name": "DrA"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 2001}, "text": "/login col_b ColBPass123", "from": {"first_name": "B"}}})

            # Doctor in College A creates and closes a lecture (triggers automatic Excel dispatch)
            self.svc.auth.login("doc_a", "DocAPass123")
            lec_a = self.svc.lectures.quick_start({"subject_id": sub_a, "section_id": sec_a, "attendance_timing": "start"})
            self.svc.lectures.close_session(lec_a["id"])
            # Sent ONLY to College A Admin (1001) and College A Doctor (1002) — NEVER to College B (2001) or Developer (9000)
            self.assertEqual(set(sent_docs), {"1001", "1002"})
            self.assertNotIn("2001", sent_docs)
            self.assertNotIn("9000", sent_docs)
            self.svc.auth.logout()

            # When College A disables auto_send_excel, closing sends 0 Excel documents
            sent_docs.clear()
            self.svc.auth.login("col_a2", "ColA2Pass123")
            self.svc.settings.update({"telegram_auto_send_excel": False})
            self.svc.auth.logout()
            res2 = self.svc.telegram.notify_lecture_closed(lec_a["id"], closed_by_user_id=doc_a["id"])
            self.assertTrue(res2.get("skipped"))
            self.assertEqual(sent_docs, [])
        finally:
            self.svc.telegram._api = orig_api
            self.svc.telegram._send_document = orig_doc

        # Context manager remains a safe no-op returning the unified root bot
        with self.svc.telegram.run_for_college(col1["id"]):
            self.assertEqual(self.svc.telegram.bot_token(), "999:UNIFIED_ROOT_TOKEN")
        with self.svc.telegram.run_for_college(col2["id"]):
            self.assertEqual(self.svc.telegram.bot_token(), "999:UNIFIED_ROOT_TOKEN")

    def test_developer_oversight_and_telegram_bot_full_flow(self) -> None:
        self.svc.auth.create_initial_administrator("Dev Admin", "admin", "AdminPass123", "AdminPass123")
        self.svc.auth.login("admin", "AdminPass123")
        col_a = self.svc.platform.create_college(
            "", admin_name="Col A Mgr", admin_username="col_a", admin_password="ColAPass123"
        )
        self.svc.auth.logout()

        self.svc.auth.login("col_a", "ColAPass123")
        self.svc.sections.create_department("AI Dept")
        sec_id = self.svc.sections.save_section(None, "1", "AI Dept", [])
        self.svc.students.save_student(None, {"student_number": "2026555", "full_name": "Zaid", "section_id": sec_id})
        self.svc.auth.logout()

        # Developer can inspect college_details, non-developer is forbidden
        self.svc.auth.login("admin", "AdminPass123")
        c_det = self.svc.platform.college_details(col_a["id"])
        self.assertEqual(c_det["counts"]["departments"], 1)
        self.assertEqual(c_det["counts"]["students"], 1)
        self.assertEqual(c_det["users"][0]["username"], "col_a")
        self.svc.auth.logout()

        self.svc.auth.login("col_a", "ColAPass123")
        with self.assertRaises(PermissionDeniedError):
            self.svc.platform.college_details(col_a["id"])
        self.svc.auth.logout()

        # Telegram Bot: College Admin names their college & university via Bot Settings; Developer inspects, exports Excel & deletes
        sent_msgs: list[tuple[str, dict]] = []
        sent_docs: list[tuple[str, str, bytes]] = []
        orig_api = self.svc.telegram._api
        orig_doc = self.svc.telegram._send_document
        self.svc.telegram._api = lambda m, payload=None, **kw: (sent_msgs.append((m, payload or {})) or {"ok": True, "result": {}})
        self.svc.telegram._send_document = lambda cid, fn, data, *a, **kw: (sent_docs.append((str(cid), fn, data)) or {"ok": True})
        try:
            # College Admin logs in -> sees naming button -> renames college & university in Bot
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9002}, "text": "/login col_a ColAPass123", "from": {"first_name": "Col"}}})
            self.assertIn("تسمية كليتك", sent_msgs[-1][1]["text"])
            self.svc.telegram.handle_update({"callback_query": {"id": "c1", "data": "set:college_name", "message": {"chat": {"id": 9002}, "message_id": 11}, "from": {"first_name": "Col"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9002}, "text": "كلية التقنيات الذكية", "from": {"first_name": "Col"}}})
            self.svc.telegram.handle_update({"callback_query": {"id": "c2", "data": "set:university_name", "message": {"chat": {"id": 9002}, "message_id": 12}, "from": {"first_name": "Col"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9002}, "text": "جامعة بابل", "from": {"first_name": "Col"}}})

            # Developer logs in -> inspects college details, students, exports Excel, deletes account
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9001}, "text": "/login admin AdminPass123", "from": {"first_name": "Dev"}}})
            self.assertIn("لوحة مطور المنصة", sent_msgs[-1][1]["text"])
            self.svc.telegram.handle_update({"callback_query": {"id": "1", "data": f"plat:col:{col_a['id']}", "message": {"chat": {"id": 9001}, "message_id": 10}, "from": {"first_name": "Dev"}}})
            self.assertIn("كلية التقنيات الذكية", sent_msgs[-1][1]["text"])
            self.assertIn("جامعة بابل", sent_msgs[-1][1]["text"])
            self.svc.telegram.handle_update({"callback_query": {"id": "2", "data": f"plat:col_students:{col_a['id']}", "message": {"chat": {"id": 9001}, "message_id": 10}, "from": {"first_name": "Dev"}}})
            self.assertIn("Zaid", sent_msgs[-1][1]["text"])
            self.svc.telegram.handle_update({"callback_query": {"id": "3", "data": f"plat:col_excel:{col_a['id']}", "message": {"chat": {"id": 9001}, "message_id": 10}, "from": {"first_name": "Dev"}}})
            self.assertTrue(any(d[2].startswith(b"PK\x03\x04") for d in sent_docs))
            self.svc.telegram.handle_update({"callback_query": {"id": "4", "data": f"plat:col_del_ok:{col_a['id']}", "message": {"chat": {"id": 9001}, "message_id": 10}, "from": {"first_name": "Dev"}}})
            self.assertIn("تم حذف الحساب", sent_msgs[-1][1]["text"])
        finally:
            self.svc.telegram._api = orig_api
            self.svc.telegram._send_document = orig_doc

        self.svc.auth.login("admin", "AdminPass123")
        self.assertEqual(self.svc.platform.list_colleges(), [])
        self.svc.auth.logout()

    def test_security_audit_and_hardening_regressions(self) -> None:
        import json
        from urllib.error import HTTPError
        from urllib.request import HTTPCookieProcessor, Request, build_opener
        from http.cookiejar import CookieJar
        from http.server import ThreadingHTTPServer
        import threading
        from app.services.base import ContextTokenStore
        from app.utils.qrcode_svg import student_qr_payload
        from app.web.server import make_handler

        # 1. Setup Developer + unified platform bot + 2 Isolated Colleges directly
        self.svc.auth.create_initial_administrator("Dev Admin", "admin", "AdminPass123", "AdminPass123")
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.settings.update({
            "telegram_bot_token": "999:ROOT_BOT_TOKEN",
            "telegram_webhook_secret": "root_wh_secret",
            "telegram_admin_chat_id": "99900",
        })
        col1 = self.svc.platform.create_college("Col 1", admin_name="C1", admin_username="col1", admin_password="Col1Pass123")
        col2 = self.svc.platform.create_college("Col 2", admin_name="C2", admin_username="col2", admin_password="Col2Pass123")
        self.svc.auth.logout()

        # 2. Col1 populates dept, 2 sections, student, subject, active+closed lecture & Telegram auto-Excel
        self.svc.auth.login("col1", "Col1Pass123")
        self.svc.settings.update({"telegram_auto_send_excel": True})
        sec1 = self.svc.sections.save_section(None, "A", "AI Dept", [])
        sec2 = self.svc.sections.save_section(None, "B", "AI Dept", [])
        # Student ID colliding with staff username must be rejected (prevents QR admin takeover)
        with self.assertRaises(ConflictError):
            self.svc.students.save_student(None, {"student_number": "admin", "full_name": "Evil", "section_id": sec1})
        st1 = self.svc.students.save_student(None, {"student_number": "2026111", "full_name": "Noor", "section_id": sec1})
        # SectionService.assign_students must succeed without NameError
        moved = self.svc.sections.assign_students(sec2, [st1])
        self.assertEqual(moved, 1)
        subj1 = self.svc.subjects.save_subject(None, "AI101", "AI Basics", "Dr. Noor", None, [sec2])
        lec = self.svc.lectures.quick_start({"subject_id": subj1, "section_id": sec2, "attendance_timing": "start"})
        self.svc.attendance.mark_student(lec["id"], st1, "present")
        # Backup export must be scoped and strip secrets
        jpath = self.svc.backup.export_json(self.tmp_dir / "col1_backup.json")
        exported = json.loads(jpath.read_text(encoding="utf-8"))
        self.assertEqual(len(exported["students"]), 1)
        self.assertNotIn("telegram_bot_token", json.dumps(exported))
        # Link col1 to the unified bot; auto-Excel caption on lecture close must report 1 present (not 0/0)
        sent_docs: list[dict] = []
        orig_api = self.svc.telegram._api
        orig_doc = self.svc.telegram._send_document
        self.svc.telegram._api = lambda m, payload=None, **kw: {"ok": True, "result": {}}  # type: ignore[method-assign]
        self.svc.telegram._send_document = lambda cid, fn, data, cap="": (sent_docs.append({"cid": str(cid), "caption": cap}) or {"ok": True})  # type: ignore[method-assign]
        try:
            self.svc.telegram.handle_update({"message": {"chat": {"id": 77701}, "text": "/login col1 Col1Pass123", "from": {"first_name": "C1"}}})
            self.svc.lectures.close_session(lec["id"])
        finally:
            self.svc.telegram._api = orig_api
            self.svc.telegram._send_document = orig_doc
        self.assertEqual(len(sent_docs), 1)
        self.assertEqual(sent_docs[0]["cid"], "77701")
        self.assertIn("حاضر: <b>1</b>", sent_docs[0]["caption"])
        self.assertIn("100.0%", sent_docs[0]["caption"])
        self.svc.auth.logout()

        # 3. Col2 sees ZERO Col1 students/audit logs and cannot edit global roles
        self.svc.auth.login("col2", "Col2Pass123")
        jpath2 = self.svc.backup.export_json(self.tmp_dir / "col2_backup.json")
        self.assertEqual(len(json.loads(jpath2.read_text(encoding="utf-8"))["students"]), 0)
        self.assertFalse(any(l["actor"] == "col1" for l in self.svc.audit.list_logs()))
        with self.assertRaises(PermissionDeniedError):
            self.svc.roles.save_role(None, "HackedRole", "bad", ["manage_users"])
        self.svc.auth.logout()

        # 4. Platform Developer can inspect college_details WITH lectures, toggle & delete college (cleaning col:<id>:* settings)
        self.svc.auth.login("admin", "AdminPass123")
        det = self.svc.platform.college_details(col1["id"])
        self.assertEqual(det["counts"]["lectures"], 1)
        self.assertEqual(det["lectures"][0]["instructor"], "Dr. Noor")
        self.svc.platform.set_college_active(col1["id"], False)
        self.svc.platform.set_college_active(col1["id"], True)
        self.svc.platform.delete_college(col1["id"])
        self.assertIsNone(self.svc.settings.raw_college_value(col1["id"], "telegram_auto_send_excel"))
        self.assertEqual(self.svc.telegram.bot_token(), "999:ROOT_BOT_TOKEN")
        self.svc.auth.logout()

        # 5. HTTP checks: Arabic PDF download, non-numeric PUT -> 404, fail-closed webhook -> 403, College Excel RBAC
        web_svc = ServiceContainer(AppConfig(
            data_dir=Path(self._tmp.name),
            database_url=f"sqlite:///{(Path(self._tmp.name) / 'sec_reg.db').as_posix()}",
            auth_secret="SecRegSecretKey1234567890!",
        ), tokens=ContextTokenStore())
        web_svc.auth.create_initial_administrator("Dev Admin", "admin", "AdminPass123", "AdminPass123")
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(web_svc))
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            op = build_opener(HTTPCookieProcessor(CookieJar()))
            op.open(Request(
                f"http://127.0.0.1:{port}/api/auth/login",
                data=json.dumps({"username": "admin", "password": "AdminPass123"}).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            )).read()
            # Forged QR login using hardcoded "VAI-QR-KEY" must be rejected when auth_secret is configured!
            web_svc.auth.login("admin", "AdminPass123")
            sec_w = web_svc.sections.save_section(None, "S1", "CS", [])
            st_w = web_svc.students.save_student(None, {"student_number": "2026881", "full_name": "Sara", "section_id": sec_w})
            real_qr = web_svc.students.id_card(st_w)["qr_payload"]
            web_svc.auth.logout()
            forged_qr = student_qr_payload("2026881", secret="VAI-QR-KEY")
            with self.assertRaises(AuthenticationError):
                web_svc.auth.login_by_qr(forged_qr)
            p_stu = web_svc.auth.login_by_qr(real_qr)
            self.assertEqual(p_stu.role, "Student")
            web_svc.auth.logout()
            # Fail-closed unconfigured webhook -> 403
            with self.assertRaises(HTTPError) as ctx_wh:
                op.open(Request(
                    f"http://127.0.0.1:{port}/api/telegram/webhook/college/99999",
                    data=b"{}", headers={"Content-Type": "application/json"}, method="POST",
                ))
            self.assertEqual(ctx_wh.exception.code, 403)
            # Non-numeric PUT /api/students/abc -> 404 (not creating a new student)
            with self.assertRaises(HTTPError) as ctx_id:
                op.open(Request(
                    f"http://127.0.0.1:{port}/api/students/abc",
                    data=json.dumps({"student_number": "999", "full_name": "Bad"}).encode(),
                    headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="PUT",
                ))
            self.assertEqual(ctx_id.exception.code, 404)
            # Arabic PDF upload & download -> 200 with RFC 5987 Content-Disposition
            dept_resp = json.loads(op.open(Request(
                f"http://127.0.0.1:{port}/api/departments",
                data=json.dumps({"name": "برمجيات"}).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            )).read())
            import base64
            pdf = b"%PDF-1.4\n%%EOF"
            mat_resp = json.loads(op.open(Request(
                f"http://127.0.0.1:{port}/api/materials",
                data=json.dumps({
                    "department_id": dept_resp["id"], "title": "ملزمة 1",
                    "filename": "محاضرة_الذكاء.pdf",
                    "file_b64": base64.b64encode(pdf).decode("ascii"),
                }).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            )).read())
            with op.open(Request(f"http://127.0.0.1:{port}/api/materials/{mat_resp['id']}/download")) as dl:
                self.assertEqual(dl.read(), pdf)
                self.assertIn("filename*=UTF-8''", dl.headers.get("Content-Disposition", ""))
            # Auth status should not expose legacy biometric hardware keys
            st_payload = json.loads(op.open(Request(f"http://127.0.0.1:{port}/api/auth/status")).read())
            self.assertNotIn("biometric_device", st_payload)
            self.assertNotIn("is_mock_biometric", st_payload)
            # College Details Excel export: allowed for Developer (200), forbidden for College Admin (403)
            col_a = json.loads(op.open(Request(
                f"http://127.0.0.1:{port}/api/platform/colleges",
                data=json.dumps({"name": "Col A", "admin_name": "CA", "admin_username": "col_a", "admin_password": "ColAPass123"}).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            )).read())
            dev_xlsx = op.open(Request(f"http://127.0.0.1:{port}/api/platform/colleges/{col_a['id']}/excel")).read()
            self.assertTrue(dev_xlsx.startswith(b"PK\x03\x04"))
            self.assertGreater(len(dev_xlsx), 500)
            op_ca = build_opener(HTTPCookieProcessor(CookieJar()))
            op_ca.open(Request(
                f"http://127.0.0.1:{port}/api/auth/login",
                data=json.dumps({"username": "col_a", "password": "ColAPass123"}).encode(),
                headers={"Content-Type": "application/json", "X-VAI-CSRF": "1"}, method="POST",
            )).read()
            with self.assertRaises(HTTPError) as ctx_xls:
                op_ca.open(Request(f"http://127.0.0.1:{port}/api/platform/colleges/{col_a['id']}/excel"))
            self.assertEqual(ctx_xls.exception.code, 403)
        finally:
            httpd.shutdown()
            httpd.server_close()
            web_svc.shutdown()

    def test_direct_college_account_creation_and_self_naming(self) -> None:
        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        acc1 = self.svc.platform.create_college(
            "",
            admin_name="Dr. Ali",
            admin_username="ali_col",
            admin_password="AliColPass123",
        )
        acc2 = self.svc.platform.create_college(
            "College of Medicine",
            admin_name="Dr. Mona",
            admin_username="mona_col",
            admin_password="MonaColPass123",
        )
        ov_dev = self.svc.platform.developer_overview()
        self.assertEqual(ov_dev["totals"]["colleges"], 2)
        self.svc.auth.logout()

        # Account 1 logs in -> no default university leakage, college_named is False until they name it
        self.svc.auth.login("ali_col", "AliColPass123")
        dash1 = self.svc.dashboard.overview()
        self.assertEqual(dash1["university_name"], "")
        self.assertEqual(dash1["college_name"], "Dr. Ali")
        self.assertFalse(dash1["college_named"])

        # Account 1 names their own College & optional University inside Settings
        cfg1 = self.svc.settings.update({
            "college_name": "كلية هندسة التقنيات",
            "university_name": "جامعة الفرات الأوسط",
        })
        self.assertEqual(cfg1["college_name"], "كلية هندسة التقنيات")
        self.assertEqual(cfg1["university_name"], "جامعة الفرات الأوسط")
        dash1_after = self.svc.dashboard.overview()
        self.assertTrue(dash1_after["college_named"])
        self.assertEqual(dash1_after["college_name"], "كلية هندسة التقنيات")
        self.assertEqual(dash1_after["university_name"], "جامعة الفرات الأوسط")

        # Account 1 manages its own departments/sections/students cleanly
        self.svc.sections.create_department("قسم البرمجيات")
        sec1 = self.svc.sections.save_section(None, "1", "قسم البرمجيات", [])
        self.svc.students.save_student(None, {"student_number": "2026901", "full_name": "Hassan", "section_id": sec1})
        self.svc.auth.logout()

        # Account 2 is completely isolated & pre-named
        self.svc.auth.login("mona_col", "MonaColPass123")
        dash2 = self.svc.dashboard.overview()
        self.assertTrue(dash2["college_named"])
        self.assertEqual(dash2["college_name"], "College of Medicine")
        self.assertEqual(dash2["university_name"], "")
        self.assertEqual(self.svc.sections.list_departments(), [])
        self.svc.auth.logout()

        # Developer console immediately sees Account 1's self-chosen College & University names
        self.svc.auth.login("admin", "AdminPass123")
        det1 = self.svc.platform.college_details(acc1["id"])
        self.assertEqual(det1["college"]["name"], "كلية هندسة التقنيات")
        self.assertEqual(det1["college"]["university_name"], "جامعة الفرات الأوسط")
        self.assertEqual(det1["counts"]["students"], 1)

        # Telegram Developer Bot: creates an account directly in 3 steps
        sent: list[tuple[str, dict]] = []
        orig_api = self.svc.telegram._api
        self.svc.telegram._api = lambda m, payload=None, **kw: (sent.append((m, payload or {})) or {"ok": True, "result": {}})
        try:
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9501}, "text": "/login admin AdminPass123", "from": {"first_name": "Dev"}}})
            self.assertIn("إنشاء وإدارة حسابات الكليات", sent[-1][1]["text"])
            self.svc.telegram.handle_update({"callback_query": {"id": "cb1", "data": "plat:add_col", "message": {"chat": {"id": 9501}, "message_id": 20}, "from": {"first_name": "Dev"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9501}, "text": "Dr. Kareem", "from": {"first_name": "Dev"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9501}, "text": "kareem_col", "from": {"first_name": "Dev"}}})
            self.svc.telegram.handle_update({"message": {"chat": {"id": 9501}, "text": "KareemPass123", "from": {"first_name": "Dev"}}})
            self.assertIn("kareem_col", sent[-1][1]["text"])
        finally:
            self.svc.telegram._api = orig_api
        self.assertEqual(len(self.svc.platform.list_colleges()), 3)
        self.svc.auth.logout()

    def test_smart_arabic_excel_import_with_serial_gender_and_sections(self) -> None:
        from io import BytesIO
        from openpyxl import Workbook

        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.sections.create_department("هندسة البرمجيات")

        wb = Workbook()
        ws = wb.active
        # Title rows above the actual table header (very common in Iraqi university sheets)
        ws.append(["جامعة التقنيات — قائمة الطلبة"])
        ws.append(["العام الدراسي 2026-2027"])
        ws.append(["التسلسل", "اسم الطالب", "ذكر أم أنثى", "رقم الشعبة"])
        ws.append([1, "علي محمد حسن", "ذكر", 1])
        ws.append([2, "زهراء كريم عبد", "انثى", 1])
        ws.append([3, "مصطفى سعد علي", "ذكر", 2])
        ws.append([4, "مريم جاسم رضا", "أنثى", 2])
        buf = BytesIO()
        wb.save(buf)

        res = self.svc.students.import_from_excel(buf.getvalue(), default_department="هندسة البرمجيات")
        self.assertEqual(res["added"], 4)
        self.assertEqual(res["skipped"], 0)
        self.assertIn("serial", res["detected_columns"])
        self.assertIn("full_name", res["detected_columns"])
        self.assertIn("gender", res["detected_columns"])
        self.assertIn("section", res["detected_columns"])

        students = self.svc.students.list_students()
        self.assertEqual(len(students), 4)
        by_name = {s["full_name"]: s for s in students}
        self.assertEqual(by_name["علي محمد حسن"]["gender"], "ذكر")
        self.assertEqual(by_name["علي محمد حسن"]["section"], "1")
        self.assertEqual(by_name["زهراء كريم عبد"]["gender"], "أنثى")
        self.assertEqual(by_name["زهراء كريم عبد"]["section"], "1")
        self.assertEqual(by_name["مصطفى سعد علي"]["gender"], "ذكر")
        self.assertEqual(by_name["مصطفى سعد علي"]["section"], "2")
        self.assertEqual(by_name["مريم جاسم رضا"]["gender"], "أنثى")
        self.assertEqual(by_name["مريم جاسم رضا"]["section"], "2")
        # Verify portal QR accounts were auto-created with unique generated IDs
        self.assertEqual(len({s["student_number"] for s in students}), 4)

        # Re-importing the exact same file skips all 4 duplicates cleanly
        res2 = self.svc.students.import_from_excel(buf.getvalue(), default_department="هندسة البرمجيات")
        self.assertEqual(res2["added"], 0)
        self.assertEqual(res2["skipped"], 4)

        # Single Excel file across 6 existing sections (Arabic ordinals + Arabic-Indic digits + Western digits)
        # MUST route every student STRICTLY to their exact existing section without creating duplicates!
        dept2 = "تقنيات الذكاء"
        self.svc.sections.create_department(dept2)
        for sec_label in ("الشعبة الأولى", "الشعبة الثانية", "الشعبة الثالثة", "4", "5", "6"):
            self.svc.sections.save_section(None, sec_label, dept2, [])
        wb6 = Workbook()
        ws6 = wb6.active
        ws6.append(["التسلسل", "اسم الطالب", "الجنس", "الشعب"])
        ws6.append([1, "طالب 1", "ذكر", 1])
        ws6.append([2, "طالبة 2", "أنثى", "٢"])
        ws6.append([3, "طالب 3", "ذكر", "شعبة 3"])
        ws6.append([4, "طالبة 4", "أنثى", "الرابعة"])
        ws6.append([5, "طالب 5", "ذكر", "الشعبة الخامسة"])
        ws6.append([6, "طالبة 6", "أنثى", "6"])
        buf6 = BytesIO()
        wb6.save(buf6)
        r6 = self.svc.students.import_from_excel(buf6.getvalue(), default_department=dept2)
        self.assertEqual(r6["added"], 6)
        secs_after = [x for x in self.svc.sections.list_sections() if x["department"] == dept2]
        # Must remain EXACTLY 6 sections — zero duplicate sections created!
        self.assertEqual(len(secs_after), 6)
        for sc in secs_after:
            self.assertEqual(sc["students"], 1, f"Expected 1 student in {sc['name']}, got {sc['students']}")
        self.assertEqual(sum(r6["by_section"].values()), 6)

    def test_face_recognition_enrollment_matching_and_http_api(self) -> None:
        import json
        import math
        import threading
        from http.cookiejar import CookieJar
        from http.server import ThreadingHTTPServer
        from urllib.error import HTTPError
        from urllib.request import HTTPCookieProcessor, Request, build_opener
        from app.services.base import ContextTokenStore
        from app.web.server import make_handler

        web_svc = ServiceContainer(AppConfig(
            data_dir=Path(self._tmp.name),
            database_url=f"sqlite:///{(Path(self._tmp.name) / 'face.db').as_posix()}",
            auth_secret="FaceTestSecretKey1234567890!",
        ), tokens=ContextTokenStore())
        web_svc.auth.create_initial_administrator("Admin", "admin", "AdminPass123", "AdminPass123")
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(web_svc))
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()

        opener = build_opener(HTTPCookieProcessor(CookieJar()))

        def req(method: str, path: str, body: dict | None = None):
            data = json.dumps(body).encode("utf-8") if body is not None else None
            hdrs = {"X-VAI-CSRF": "1"} if method != "GET" else {}
            if data is not None:
                hdrs["Content-Type"] = "application/json"
            with opener.open(Request(f"http://127.0.0.1:{port}{path}", data=data, headers=hdrs, method=method)) as r:
                raw = r.read()
                return r, (json.loads(raw.decode("utf-8")) if raw else {})

        try:
            r_home, _ = opener.open(Request(f"http://127.0.0.1:{port}/")), None
            csp = r_home.headers.get("Content-Security-Policy", "")
            self.assertIn("default-src 'self'", csp)
            self.assertIn("https://cdn.jsdelivr.net", csp)
            self.assertIn("'wasm-unsafe-eval'", csp)

            req("POST", "/api/auth/login", {"username": "admin", "password": "AdminPass123"})
            col = req("POST", "/api/platform/colleges", {
                "name": "Face College", "admin_name": "FA", "admin_username": "fadmin", "admin_password": "FacePass1234",
            })[1]
            self.assertTrue(col["id"])
            req("POST", "/api/auth/logout", {})
            req("POST", "/api/auth/login", {"username": "fadmin", "password": "FacePass1234"})

            sec = req("POST", "/api/sections", {"name": "A", "department": "AI", "subject_ids": []})[1]
            subj = req("POST", "/api/subjects", {"code": "AI101", "name": "Vision", "instructor_name": "Dr. Ali", "section_ids": [sec["id"]]})[1]
            stu = req("POST", "/api/students", {"student_number": "2026881", "full_name": "Hassan Ali", "section_id": sec["id"]})[1]
            lec = req("POST", "/api/lectures/quick-start", {"subject_id": subj["id"], "section_id": sec["id"]})[1]

            # Invalid descriptor length rejected (HTTP 400)
            with self.assertRaises(HTTPError) as ctx_bad:
                req("PUT", f"/api/students/{stu['id']}/face", {"descriptor": [0.1] * 10})
            self.assertEqual(ctx_bad.exception.code, 400)
            ctx_bad.exception.close()

            # Enroll valid 128-D vector
            base_vec = [round(math.sin(i * 0.17) * 0.25, 5) for i in range(128)]
            enr = req("PUT", f"/api/students/{stu['id']}/face", {"descriptor": base_vec})[1]
            self.assertTrue(enr["has_face"])

            # Verify list endpoint exposes has_face=True without leaking raw descriptor
            stu_rows = req("GET", f"/api/students?section_id={sec['id']}")[1]
            self.assertTrue(stu_rows[0]["has_face"])
            self.assertNotIn("face_descriptor", stu_rows[0])

            # Verify lecture faces endpoint
            faces_res = req("GET", f"/api/attendance/faces/{lec['id']}")[1]
            self.assertEqual(faces_res["enrolled_faces"], 1)
            self.assertEqual(faces_res["enrolled_total"], 1)
            self.assertEqual(len(faces_res["faces"][0]["descriptor"]), 128)

            # Close match (~0.11 Euclidean distance) succeeds
            close_vec = [round(v + (0.01 if idx % 2 == 0 else -0.01), 5) for idx, v in enumerate(base_vec)]
            scan1 = req("POST", "/api/attendance/scan-face", {"lecture_id": lec["id"], "descriptor": close_vec})[1]
            self.assertEqual(scan1["outcome"], "success")
            self.assertTrue(scan1["ok"])
            self.assertEqual(scan1["student"]["id"], stu["id"])

            # Second scan reports duplicate
            scan2 = req("POST", "/api/attendance/scan-face", {"lecture_id": lec["id"], "descriptor": close_vec})[1]
            self.assertEqual(scan2["outcome"], "duplicate")

            # Unrelated vector (>0.8 distance) reports not_found
            far_vec = [round(-v * 2.5, 5) for v in base_vec]
            scan3 = req("POST", "/api/attendance/scan-face", {"lecture_id": lec["id"], "descriptor": far_vec})[1]
            self.assertEqual(scan3["outcome"], "not_found")

            # Student Portal Face ID login (isolated student cookie + 30-day remember_me)
            stu_opener = build_opener(HTTPCookieProcessor(CookieJar()))
            def stu_req(method: str, path: str, body: dict | None = None):
                data = json.dumps(body).encode("utf-8") if body is not None else None
                hdrs = {"X-VAI-Portal": "student"}
                if method != "GET":
                    hdrs["X-VAI-CSRF"] = "1"
                if data is not None:
                    hdrs["Content-Type"] = "application/json"
                with stu_opener.open(Request(f"http://127.0.0.1:{port}{path}", data=data, headers=hdrs, method=method)) as r:
                    raw = r.read()
                    return r, (json.loads(raw.decode("utf-8")) if raw else {})

            with self.assertRaises(HTTPError) as ctx_fbad:
                stu_req("POST", "/api/auth/login-face", {"descriptor": [0.1] * 5})
            self.assertEqual(ctx_fbad.exception.code, 400)
            ctx_fbad.exception.close()

            with self.assertRaises(HTTPError) as ctx_ffar:
                stu_req("POST", "/api/auth/login-face", {"descriptor": far_vec})
            self.assertEqual(ctx_ffar.exception.code, 401)
            ctx_ffar.exception.close()

            r_flogin, fdata = stu_req("POST", "/api/auth/login-face", {"descriptor": close_vec, "remember_me": True})
            self.assertEqual(fdata["user"]["role"], "Student")
            self.assertEqual(fdata["user"]["username"], "2026881")
            set_cookie = r_flogin.headers.get("Set-Cookie", "")
            self.assertIn("vai_student_session=", set_cookie)
            self.assertIn("Max-Age=2592000", set_cookie)
            _, prof_f = stu_req("GET", "/api/students/me/profile")
            self.assertEqual(prof_f["student"]["id"], stu["id"])

            # Multi-angle template enrollment (3 descriptors) + lecture faces & Face login near angle #2
            vec2 = [round(v + (0.04 if idx % 3 == 0 else -0.02), 5) for idx, v in enumerate(base_vec)]
            vec3 = [round(v + (0.03 if idx % 5 == 0 else 0.01), 5) for idx, v in enumerate(base_vec)]
            enr_m = req("PUT", f"/api/students/{stu['id']}/face", {"descriptors": [base_vec, vec2, vec3]})[1]
            self.assertTrue(enr_m["has_face"])
            self.assertEqual(enr_m["templates"], 3)
            faces_m = req("GET", f"/api/attendance/faces/{lec['id']}")[1]
            self.assertEqual(len(faces_m["faces"][0]["descriptors"]), 3)
            probe_near_vec2 = [round(v + (0.008 if idx % 2 == 0 else -0.008), 5) for idx, v in enumerate(vec2)]
            _, fdata_m = stu_req("POST", "/api/auth/login-face", {"descriptor": probe_near_vec2})
            self.assertEqual(fdata_m["user"]["user_id"], fdata["user"]["user_id"])

            # Delete descriptor clears has_face
            clr = req("DELETE", f"/api/students/{stu['id']}/face")[1]
            self.assertFalse(clr["has_face"])
            faces_after = req("GET", f"/api/attendance/faces/{lec['id']}")[1]
            self.assertEqual(faces_after["enrolled_faces"], 0)
        finally:
            httpd.shutdown()
            httpd.server_close()
            web_svc.shutdown()

    def test_tenant_isolated_data_cleanup(self) -> None:
        import math
        self.svc.auth.create_initial_administrator("Dev Admin", "admin", "AdminPass123", "AdminPass123")
        self.svc.auth.login("admin", "AdminPass123")
        self._ensure_staff_role("Doctor")
        self.svc.platform.create_college("College A", admin_name="AA", admin_username="clean_a", admin_password="CleanAPass123")
        self.svc.platform.create_college("College B", admin_name="BB", admin_username="clean_b", admin_password="CleanBPass123")
        self.svc.auth.logout()

        vec = [round(math.sin(i * 0.13) * 0.25, 5) for i in range(128)]

        # Populate College A
        self.svc.auth.login("clean_a", "CleanAPass123")
        roles_a = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}
        self.svc.users.create_user("Dr. A", "clean_doc_a", "DocAPass1234", roles_a["Doctor"])
        self.svc.sections.create_department("Dept A")
        sec_a = self.svc.sections.save_section(None, "A1", "Dept A", [])
        sub_a = self.svc.subjects.save_subject(None, "A101", "Sub A", "Dr. A", None, [sec_a])
        st_a = self.svc.students.save_student(None, {"student_number": "2026901", "full_name": "Ali A", "section_id": sec_a})
        self.svc.students.save_face_descriptor(st_a, vec)
        lec_a = self.svc.lectures.quick_start({"subject_id": sub_a, "section_id": sec_a, "attendance_timing": "start"})
        self.svc.attendance.mark_student(lec_a["id"], st_a, "present")
        self.svc.auth.logout()

        # Populate College B (must remain 100% untouched!)
        self.svc.auth.login("clean_b", "CleanBPass123")
        self.svc.sections.create_department("Dept B")
        sec_b = self.svc.sections.save_section(None, "B1", "Dept B", [])
        sub_b = self.svc.subjects.save_subject(None, "B101", "Sub B", "Dr. B", None, [sec_b])
        st_b = self.svc.students.save_student(None, {"student_number": "2026902", "full_name": "Omar B", "section_id": sec_b})
        self.svc.students.save_face_descriptor(st_b, vec)
        lec_b = self.svc.lectures.quick_start({"subject_id": sub_b, "section_id": sec_b, "attendance_timing": "start"})
        self.svc.attendance.mark_student(lec_b["id"], st_b, "present")
        self.svc.auth.logout()

        # Non-admin Doctor cannot run cleanup
        self.svc.auth.login("clean_doc_a", "DocAPass1234")
        with self.assertRaises(PermissionDeniedError):
            self.svc.settings.cleanup_data("lectures")
        self.svc.auth.logout()

        # College A runs selective cleanups sequentially
        self.svc.auth.login("clean_a", "CleanAPass123")
        d_faces = self.svc.settings.cleanup_data("faces")
        self.assertEqual(d_faces["faces"], 1)
        self.assertFalse(self.svc.students.list_students()[0]["has_face"])

        d_lecs = self.svc.settings.cleanup_data("lectures")
        self.assertEqual(d_lecs["lectures"], 1)
        self.assertEqual(d_lecs["attendance"], 1)
        self.assertEqual(len(self.svc.lectures.list_lectures()), 0)
        self.assertEqual(len(self.svc.students.list_students()), 1)

        d_aud = self.svc.settings.cleanup_data("notifications_audit")
        self.assertGreaterEqual(d_aud["audit_logs"], 1)

        d_reset = self.svc.settings.cleanup_data("reset_college")
        self.assertEqual(d_reset["students"], 1)
        self.assertEqual(d_reset["departments"], 1)
        self.assertEqual(d_reset["sections"], 1)
        self.assertEqual(d_reset["subjects"], 1)
        self.assertEqual(self.svc.students.list_students(), [])
        self.svc.auth.logout()

        # College A admin account remains active and able to log in
        self.svc.auth.login("clean_a", "CleanAPass123")
        self.svc.auth.logout()

        # College B data is 100% untouched
        self.svc.auth.login("clean_b", "CleanBPass123")
        b_students = self.svc.students.list_students()
        self.assertEqual(len(b_students), 1)
        self.assertTrue(b_students[0]["has_face"])
        self.assertEqual(len(self.svc.lectures.list_lectures()), 1)
        self.assertEqual(len(self.svc.attendance.list_records()), 1)
        self.assertGreaterEqual(len(self.svc.audit.list_logs()), 1)
        self.svc.auth.logout()

    def test_developer_accounts_isolation_and_custom_roles(self) -> None:
        from app.core.exceptions import NotFoundError
        from app.core.permissions import P
        from app.database.bootstrap import bootstrap
        from app.models import Role, Setting, User

        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")

        # 1. Fresh DB seeds ONLY core structural roles (Administrator & Student)
        role_names = {r["name"] for r in self.svc.roles.list_roles()}
        self.assertEqual(role_names, {"Administrator", "Student"})

        # 2. Legacy preset roles are auto-removed on bootstrap when unused
        with self.svc.db.session() as s:
            s.add(Role(name="LegacyPreset", description="old", is_system=True, permissions=[]))
            s.add(Role(name="Supervisor", description="old preset", is_system=True, permissions=[]))
            old_flag = s.get(Setting, "custom_roles_clean_v1")
            if old_flag is not None:
                s.delete(old_flag)
        bootstrap(self.svc.db)
        roles_after = {r["name"]: r for r in self.svc.roles.list_roles()}
        self.assertNotIn("Supervisor", roles_after)
        self.assertIn("LegacyPreset", roles_after)
        self.assertFalse(roles_after["LegacyPreset"]["locked"])
        self.svc.roles.delete_role(roles_after["LegacyPreset"]["id"])

        # 3. Developer creates a custom role, assigns it to a platform account, then deletes both cleanly
        self.svc.roles.save_role(None, "مشرف تدقيق", "مراقبة التقارير فقط", [P.VIEW_REPORTS, P.VIEW_ATTENDANCE])
        custom_id = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}["مشرف تدقيق"]
        dev_helper = self.svc.users.create_user("Audit Helper", "aud_helper", "HelperPass123", custom_id)
        with self.assertRaises(ConflictError):
            self.svc.roles.delete_role(custom_id)
        self.svc.users.delete_user(dev_helper["id"])
        self.svc.roles.delete_role(custom_id)
        self.assertNotIn("مشرف تدقيق", {r["name"] for r in self.svc.roles.list_roles()})

        # 4. College accounts NEVER appear in Developer's Account Management and cannot be deleted by Developer
        col = self.svc.platform.create_college("College X", admin_name="CX", admin_username="col_x_mgr", admin_password="ColXPass123")
        with self.svc.db.session() as s:
            col_admin_id = s.scalar(select(User.id).where(User.username == "col_x_mgr"))
        dev_usernames = {u["username"] for u in self.svc.users.list_users()}
        self.assertIn("admin", dev_usernames)
        self.assertNotIn("col_x_mgr", dev_usernames)
        with self.assertRaises(NotFoundError):
            self.svc.users.delete_user(col_admin_id)
        self.assertEqual(col["admin_username"], "col_x_mgr")

    def test_instructor_account_inline_subjects_and_strict_lecture_lock(self) -> None:
        from app.core.permissions import P

        self._setup_admin()
        self.svc.auth.login("admin", "AdminPass123")
        self.svc.roles.save_role(None, "تدريسي", "أستاذ مادة", [
            P.VIEW_ASSIGNED_SUBJECTS, P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE, P.VIEW_REPORTS,
        ])
        # Custom teacher role even WITH manage_lectures (no manage_users) must still be locked once assigned subjects
        self.svc.roles.save_role(None, "تدريسي مخصص", "دور مخصص", [
            P.MANAGE_LECTURES, P.RECORD_ATTENDANCE, P.VIEW_ATTENDANCE,
        ])
        self.svc.platform.create_college("College S", admin_name="Admin S", admin_username="col_s", admin_password="ColSPass1234")
        self.svc.auth.logout()

        self.svc.auth.login("col_s", "ColSPass1234")
        roles = {r["name"]: r["id"] for r in self.svc.roles.list_roles()}
        self.svc.sections.create_department("CS")
        sec_s = self.svc.sections.save_section(None, "S1", "CS", [])
        existing_sub_b = self.svc.subjects.save_subject(None, "NET101", "Networks", "", None, [sec_s])

        # 1. Create Instructor A with TWO inline new subjects (auto-generated code + explicit code)
        inst_a = self.svc.users.create_user(
            "Dr. A", "inst_a", "InstAPass123", roles["تدريسي"],
            new_subjects=[
                {"name": "هياكل البيانات", "code": "", "section_ids": [sec_s]},
                {"name": "ذكاء اصطناعي", "code": "AI301", "section_ids": [sec_s]},
            ],
        )
        self.assertEqual(len(inst_a["subjects"]), 2)
        sub_a_codes = {x["code"] for x in inst_a["subjects"]}
        self.assertIn("AI301", sub_a_codes)
        self.assertTrue(any(c.startswith("SUB-") for c in sub_a_codes))
        sub_a_id = inst_a["subject_ids"][0]

        # 2. Create Instructor B linking existing subject NET101
        inst_b = self.svc.users.create_user(
            "Dr. B", "inst_b", "InstBPass123", roles["تدريسي مخصص"],
            subject_ids=[existing_sub_b],
        )
        self.assertEqual(inst_b["subject_ids"], [existing_sub_b])

        # Verify list_users returns linked subjects and list_instructors includes custom roles
        u_map = {u["username"]: u for u in self.svc.users.list_users()}
        self.assertEqual(len(u_map["inst_a"]["subjects"]), 2)
        inst_names = {u["username"] for u in self.svc.users.list_instructors()}
        self.assertTrue({"inst_a", "inst_b"}.issubset(inst_names))
        self.svc.auth.logout()

        # 3. Instructor A sees ONLY their own subjects and CANNOT start lectures for Instructor B's subject
        self.svc.auth.login("inst_a", "InstAPass123")
        seen_a = {s["id"] for s in self.svc.subjects.list_subjects()}
        self.assertEqual(seen_a, set(inst_a["subject_ids"]))
        self.assertNotIn(existing_sub_b, seen_a)

        # Own subject works
        lec_a = self.svc.lectures.quick_start({"subject_id": sub_a_id, "section_id": sec_s, "attendance_timing": "start"})
        self.assertEqual(lec_a["subject_id"], sub_a_id)

        # Other instructor's subject MUST be rejected even when spoofing instructor_user_id
        with self.assertRaises(PermissionDeniedError):
            self.svc.lectures.quick_start({
                "subject_id": existing_sub_b, "section_id": sec_s, "instructor_user_id": inst_a["id"],
            })
        with self.assertRaises(PermissionDeniedError):
            self.svc.lectures.save_lecture(None, {
                "subject_id": existing_sub_b, "section_id": sec_s, "instant": True, "instructor_user_id": inst_a["id"],
            })
        self.svc.auth.logout()

        # 4. Custom teacher role WITH manage_lectures is STILL strictly locked to assigned subject NET101
        self.svc.auth.login("inst_b", "InstBPass123")
        seen_b = {s["id"] for s in self.svc.subjects.list_subjects()}
        self.assertEqual(seen_b, {existing_sub_b})
        lec_b = self.svc.lectures.quick_start({"subject_id": existing_sub_b, "section_id": sec_s})
        self.assertEqual(lec_b["subject_id"], existing_sub_b)
        with self.assertRaises(PermissionDeniedError):
            self.svc.lectures.quick_start({"subject_id": sub_a_id, "section_id": sec_s})
        with self.assertRaises(PermissionDeniedError):
            self.svc.lectures.save_lecture(None, {"subject_id": sub_a_id, "section_id": sec_s, "instant": True})
        self.svc.auth.logout()


if __name__ == "__main__":
    unittest.main()
