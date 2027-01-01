"""End-to-end tests for the Exams (الامتحانات) section."""
from __future__ import annotations

import base64
import json
import tempfile
import threading
import unittest
from datetime import timedelta
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

from app.core.config import AppConfig
from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.services.container import ServiceContainer
from app.utils.formatting import iraq_now
from app.web.server import make_handler


class TestExams(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        p = Path(self._tmp.name)
        cfg = AppConfig(data_dir=p, database_url="sqlite:///" + (p / "vai_exams.db").as_posix())
        cfg.ensure_dirs()
        self.svc = ServiceContainer(cfg)
        self.svc.auth.create_initial_administrator("College Admin", "admin", "AdminPass123", "AdminPass123")
        self.svc.auth.login("admin", "AdminPass123")

        self.svc.roles.save_role(
            None,
            "Teacher",
            "Assigned subjects instructor",
            [P.VIEW_ASSIGNED_SUBJECTS, P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE],
        )
        self.teacher_role_id = next(r["id"] for r in self.svc.roles.list_roles() if r["name"] == "Teacher")

        self.dept_id = self.svc.sections.create_department("Computer Science")["id"]
        self.sec_a = self.svc.sections.save_section(None, "A", "Computer Science", [], "Stage 1")
        self.sec_b = self.svc.sections.save_section(None, "B", "Computer Science", [], "Stage 1")

        self.t1 = self.svc.users.create_user("Dr. Ali", "ali_t", "TeacherPass123", self.teacher_role_id)
        self.t2 = self.svc.users.create_user("Dr. Sara", "sara_t", "TeacherPass123", self.teacher_role_id)

        self.subj_ai = self.svc.subjects.save_subject(
            None, "CS101", "Artificial Intelligence", "Dr. Ali", self.t1["id"], [self.sec_a]
        )
        self.subj_db = self.svc.subjects.save_subject(
            None, "CS102", "Databases", "Dr. Sara", self.t2["id"], [self.sec_b]
        )

        self.stu_a = self.svc.students.save_student(None, {
            "student_number": "S1001", "full_name": "Student One", "section_id": self.sec_a,
        })
        self.stu_b = self.svc.students.save_student(None, {
            "student_number": "S1002", "full_name": "Student Two", "section_id": self.sec_b,
        })
        existing_users = {u["username"].lower(): u["id"] for u in self.svc.users.list_users(include_students=True)}
        stu_role_id = next(r["id"] for r in self.svc.roles.list_roles() if r["name"] == "Student")
        for uname, full in (("S1001", "Student One"), ("S1002", "Student Two")):
            uid = existing_users.get(uname.lower())
            if uid is None:
                self.svc.users.create_user(full, uname, "StudentPass123", stu_role_id)
            else:
                self.svc.users.set_password(uid, "StudentPass123", "StudentPass123")

    def tearDown(self) -> None:
        self.svc.shutdown()
        self._tmp.cleanup()

    def _as(self, username: str, password: str) -> None:
        try:
            self.svc.auth.logout()
        except Exception:
            pass
        self.svc.auth.login(username, password)

    def test_teacher_and_admin_exam_flows_and_scoping(self) -> None:
        tomorrow = (iraq_now().date() + timedelta(days=1)).isoformat()
        next_week = (iraq_now().date() + timedelta(days=7)).isoformat()
        fake_pdf = b"%PDF-1.4\n%test exam material\n"

        # 1. Teacher 1 creates midterm exam for their own linked subject with PDF
        self._as("ali_t", "TeacherPass123")
        opts_t1 = self.svc.exams.form_options()
        self.assertTrue(opts_t1["can_create"])
        self.assertTrue(opts_t1["is_instructor_locked"])
        self.assertEqual([s["id"] for s in opts_t1["subjects"]], [self.subj_ai])

        ex1 = self.svc.exams.save_exam(
            None,
            {
                "subject_id": self.subj_ai,
                "section_id": self.sec_a,
                "title": "امتحان نصف الفصل",
                "exam_type": "midterm",
                "exam_date": tomorrow,
                "start_time": "09:30",
                "end_time": "11:00",
                "room": "قاعة 3",
                "scope_from": "المحاضرة 1",
                "scope_to": "المحاضرة 5",
                "caption": "الامتحان يشمل جميع المواضيع النظرية مع سؤال عملي.",
            },
            attachment=("midterm_material.pdf", fake_pdf),
        )
        self.assertEqual(ex1["instructor_user_id"], self.t1["id"])
        self.assertEqual(ex1["exam_type"], "midterm")
        self.assertEqual(ex1["exam_type_label_ar"], "مد")
        self.assertEqual(ex1["effective_status"], "scheduled")
        self.assertTrue(ex1["has_attachment"])
        self.assertEqual(ex1["days_until"], 1)

        # 2. Teacher 1 cannot create an exam for Teacher 2's subject
        with self.assertRaises(PermissionDeniedError):
            self.svc.exams.save_exam(None, {
                "subject_id": self.subj_db,
                "title": "اختبار غير مصرح",
                "exam_date": tomorrow,
                "start_time": "10:00",
            })

        # 3. Custom exam type requires custom name
        with self.assertRaises(ValidationError):
            self.svc.exams.save_exam(None, {
                "subject_id": self.subj_ai,
                "title": "اختبار بدون اسم نوع",
                "exam_type": "custom",
                "exam_type_custom": "",
                "exam_date": tomorrow,
                "start_time": "12:00",
            })

        # 4. College Admin creates a custom-type exam assigned to Teacher 2 (no file yet)
        self._as("admin", "AdminPass123")
        ex2 = self.svc.exams.save_exam(None, {
            "subject_id": self.subj_db,
            "section_id": self.sec_b,
            "instructor_user_id": self.t2["id"],
            "title": "تقييم المختبر الأول",
            "exam_type": "custom",
            "exam_type_custom": "عملي مختبر",
            "exam_date": next_week,
            "start_time": "10:00",
            "scope_from": "الفصل الأول",
            "scope_to": "الفصل الثالث",
            "caption": "موعد محدد من إدارة الكلية.",
        })
        self.assertFalse(ex2["has_attachment"])
        self.assertEqual(ex2["exam_type_label_ar"], "عملي مختبر")
        self.assertEqual(ex2["instructor_user_id"], self.t2["id"])

        # 5. Teacher 2 uploads optional PDF material to the admin-created exam
        self._as("sara_t", "TeacherPass123")
        ex2_updated = self.svc.exams.upload_attachment(ex2["id"], "db_summary.pdf", fake_pdf)
        self.assertTrue(ex2_updated["has_attachment"])

        # 6. Teacher 1 cannot upload file or change status on Teacher 2's exam
        self._as("ali_t", "TeacherPass123")
        with self.assertRaises(PermissionDeniedError):
            self.svc.exams.upload_attachment(ex2["id"], "hack.pdf", fake_pdf)
        with self.assertRaises(PermissionDeniedError):
            self.svc.exams.set_exam_status(ex2["id"], "cancelled", "غير مصرح")

        # 7. Reject invalid extension and fake PDF bytes
        with self.assertRaises(ValidationError):
            self.svc.exams.upload_attachment(ex1["id"], "virus.exe", b"MZ123")
        with self.assertRaises(ValidationError):
            self.svc.exams.upload_attachment(ex1["id"], "broken.pdf", b"NOTAPDF")

        # 8. Filter by exam_type works
        self._as("admin", "AdminPass123")
        self.assertEqual([e["id"] for e in self.svc.exams.list_exams(exam_type="midterm")], [ex1["id"]])
        self.assertEqual([e["id"] for e in self.svc.exams.list_exams(exam_type="custom")], [ex2["id"]])

        # 9. Student A sees only Section A's exam and can download its attachment
        self._as("S1001", "StudentPass123")
        stu_a_exams = self.svc.exams.list_exams(time_scope="upcoming")
        self.assertEqual([e["id"] for e in stu_a_exams], [ex1["id"]])
        fname, mime, raw = self.svc.exams.download_attachment(ex1["id"])
        self.assertEqual(fname, "midterm_material.pdf")
        self.assertEqual(mime, "application/pdf")
        self.assertEqual(raw, fake_pdf)
        with self.assertRaises(NotFoundError):
            self.svc.exams.download_attachment(ex2["id"])

        # 10. Subject delete protection & cleanup
        self._as("admin", "AdminPass123")
        with self.assertRaises(ConflictError):
            self.svc.subjects.delete_subject(self.subj_ai)
        self.svc.exams.delete_exam(ex1["id"])
        self.svc.exams.delete_exam(ex2["id"])
        self.assertEqual(self.svc.exams.list_exams(), [])

    def test_auto_lifecycle_and_cancel_postpone_override(self) -> None:
        from unittest.mock import patch
        from datetime import datetime

        self._as("ali_t", "TeacherPass123")
        fixed_now = datetime(2027, 3, 15, 9, 0, 0)  # before 10:00
        with patch("app.services.exam_service.iraq_now", return_value=fixed_now):
            ex = self.svc.exams.save_exam(None, {
                "subject_id": self.subj_ai,
                "section_id": self.sec_a,
                "title": "كوز الذكاء",
                "exam_type": "quiz",
                "exam_date": "2027-03-15",
                "start_time": "10:00",
                "end_time": "11:00",
            })
            self.assertEqual(ex["effective_status"], "scheduled")
            self.assertEqual(ex["exam_type_label_ar"], "كوز")

        # When start time arrives -> automatically in_progress ("جاري الآن")
        with patch("app.services.exam_service.iraq_now", return_value=datetime(2027, 3, 15, 10, 15, 0)):
            rows = self.svc.exams.list_exams(time_scope="active")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["effective_status"], "in_progress")
            self.assertTrue(rows[0]["is_in_progress"])
            up = self.svc.exams.list_exams(time_scope="upcoming")
            self.assertEqual([r["id"] for r in up], [ex["id"]])

        # When end time passes -> automatically ended ("امتحان منتهي")
        with patch("app.services.exam_service.iraq_now", return_value=datetime(2027, 3, 15, 11, 5, 0)):
            self.assertEqual(self.svc.exams.list_exams(time_scope="upcoming"), [])
            past = self.svc.exams.list_exams(time_scope="past")
            self.assertEqual(len(past), 1)
            self.assertEqual(past[0]["effective_status"], "ended")
            self.assertTrue(past[0]["is_past"])

        # Teacher marks as postponed with note -> stays visible in upcoming as postponed
        with patch("app.services.exam_service.iraq_now", return_value=datetime(2027, 3, 15, 10, 30, 0)):
            postponed = self.svc.exams.set_exam_status(ex["id"], "postponed", "مؤجل للأسبوع القادم")
            self.assertEqual(postponed["effective_status"], "postponed")
            self.assertEqual(postponed["status_note"], "مؤجل للأسبوع القادم")
            self.assertEqual([r["id"] for r in self.svc.exams.list_exams(time_scope="upcoming")], [ex["id"]])

            # Teacher marks as cancelled -> moves to past/cancelled list with note
            cancelled = self.svc.exams.set_exam_status(ex["id"], "cancelled", "عطلة رسمية")
            self.assertEqual(cancelled["effective_status"], "cancelled")
            self.assertEqual(cancelled["status_note"], "عطلة رسمية")
            self.assertEqual(self.svc.exams.list_exams(time_scope="upcoming"), [])
            self.assertEqual([r["id"] for r in self.svc.exams.list_exams(time_scope="past")], [ex["id"]])

            # Restoring back to automatic flips it straight back to in_progress at 10:30
            restored = self.svc.exams.set_exam_status(ex["id"], "scheduled", "")
            self.assertEqual(restored["effective_status"], "in_progress")
            self.assertEqual(restored["status_note"], "")

    def test_http_api_exams_roundtrip(self) -> None:
        from app.web.server import CSRF_HEADER
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(self.svc))
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{port}"
        try:
            def req(path: str, method: str = "GET", body=None, cookie: str | None = None):
                headers = {CSRF_HEADER: "1"}
                data = None
                if body is not None:
                    data = json.dumps(body).encode("utf-8")
                    headers["Content-Type"] = "application/json"
                if cookie:
                    headers["Cookie"] = cookie
                r = Request(base + path, data=data, headers=headers, method=method)
                with urlopen(r, timeout=10) as resp:
                    return resp.status, resp.read(), resp.headers

            st, _, hdrs = req("/api/auth/login", "POST", {"username": "admin", "password": "AdminPass123"})
            self.assertEqual(st, 200)
            admin_cookie = hdrs.get("Set-Cookie", "").split(";", 1)[0]

            tomorrow = (iraq_now().date() + timedelta(days=1)).isoformat()
            pdf_bytes = b"%PDF-1.4\n%http exam test\n"
            st, raw, _ = req("/api/exams", "POST", {
                "subject_id": self.subj_ai,
                "section_id": self.sec_a,
                "instructor_user_id": self.t1["id"],
                "title": "كويز API",
                "exam_type": "quiz",
                "exam_date": tomorrow,
                "start_time": "10:00",
                "end_time": "10:45",
                "room": "مختبر 1",
                "scope_from": "ص 1",
                "scope_to": "ص 20",
                "caption": "اختبار قصير عبر المنصة.",
                "filename": "quiz1.pdf",
                "file_b64": "data:application/pdf;base64," + base64.b64encode(pdf_bytes).decode("ascii"),
            }, cookie=admin_cookie)
            self.assertEqual(st, 201)
            created = json.loads(raw.decode("utf-8"))
            self.assertTrue(created["has_attachment"])
            self.assertEqual(created["exam_type"], "quiz")
            eid = created["id"]

            # Postpone via HTTP status endpoint
            st, raw, _ = req(f"/api/exams/{eid}/status", "POST", {
                "status": "postponed", "note": "تأجيل ليوم الخميس",
            }, cookie=admin_cookie)
            self.assertEqual(st, 200)
            self.assertEqual(json.loads(raw.decode("utf-8"))["effective_status"], "postponed")

            # Student A sees postponed exam and downloads attachment
            st, _, hdrs = req("/api/auth/login", "POST", {"username": "S1001", "password": "StudentPass123"})
            self.assertEqual(st, 200)
            stu_cookie = hdrs.get("Set-Cookie", "").split(";", 1)[0]

            st, raw, _ = req("/api/exams?scope=upcoming&exam_type=quiz", "GET", cookie=stu_cookie)
            self.assertEqual(st, 200)
            items = json.loads(raw.decode("utf-8"))
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["title"], "كويز API")
            self.assertEqual(items[0]["effective_status"], "postponed")
            self.assertEqual(items[0]["status_note"], "تأجيل ليوم الخميس")

            st, dl_bytes, dl_hdrs = req(f"/api/exams/{eid}/attachment", "GET", cookie=stu_cookie)
            self.assertEqual(st, 200)
            self.assertEqual(dl_bytes, pdf_bytes)
            self.assertIn("application/pdf", dl_hdrs.get("Content-Type", ""))

            st, raw, _ = req(f"/api/exams/{eid}/attachment", "DELETE", cookie=admin_cookie)
            self.assertEqual(st, 200)
            self.assertFalse(json.loads(raw.decode("utf-8"))["has_attachment"])

            st, _, _ = req(f"/api/exams/{eid}", "DELETE", cookie=admin_cookie)
            self.assertEqual(st, 200)
        finally:
            server.shutdown()
            server.server_close()

    def test_conflict_detector_and_auto_notifications_and_reminders(self) -> None:
        from datetime import datetime

        self._as("admin", "AdminPass123")
        day = "2027-04-10"
        # First exam for Section A: 09:00 - 11:00
        ex1 = self.svc.exams.save_exam(None, {
            "subject_id": self.subj_ai,
            "section_id": self.sec_a,
            "title": "امتحان الذكاء",
            "exam_type": "midterm",
            "exam_date": day,
            "start_time": "09:00",
            "end_time": "11:00",
        })
        self.assertTrue(ex1["notification"]["sent"])
        self.assertGreaterEqual(ex1["notification"]["in_app"], 1)

        # Overlapping exam for same Section A (10:00 - 11:30) -> severity=time_overlap
        ov = self.svc.exams.check_conflicts({
            "subject_id": self.subj_ai,
            "section_id": self.sec_a,
            "exam_date": day,
            "start_time": "10:00",
            "end_time": "11:30",
        })
        self.assertTrue(ov["has_overlap"])
        self.assertEqual(ov["conflicts"][0]["severity"], "time_overlap")
        self.assertEqual(ov["conflicts"][0]["id"], ex1["id"])

        # Same day, non-overlapping time (12:00 - 13:00) -> severity=same_day
        sd = self.svc.exams.check_conflicts({
            "subject_id": self.subj_ai,
            "section_id": self.sec_a,
            "exam_date": day,
            "start_time": "12:00",
            "end_time": "13:00",
        })
        self.assertFalse(sd["has_overlap"])
        self.assertTrue(sd["has_same_day"])
        self.assertEqual(sd["conflicts"][0]["severity"], "same_day")

        # Editing itself (exclude_exam_id) reports zero conflicts
        self_chk = self.svc.exams.check_conflicts({
            "subject_id": self.subj_ai,
            "section_id": self.sec_a,
            "exam_date": day,
            "start_time": "09:00",
            "end_time": "11:00",
            "exclude_exam_id": ex1["id"],
        })
        self.assertEqual(self_chk["conflicts"], [])

        # Different section B has NO conflict at the same time
        other_sec = self.svc.exams.check_conflicts({
            "subject_id": self.subj_db,
            "section_id": self.sec_b,
            "exam_date": day,
            "start_time": "09:00",
            "end_time": "11:00",
        })
        self.assertEqual(other_sec["conflicts"], [])

        # Cancelling ex1 removes it from conflicts and pushes urgent notification
        self.svc.exams.set_exam_status(ex1["id"], "cancelled", "إلغاء مؤقت")
        after_cancel = self.svc.exams.check_conflicts({
            "subject_id": self.subj_ai,
            "section_id": self.sec_a,
            "exam_date": day,
            "start_time": "09:00",
            "end_time": "11:00",
        })
        self.assertEqual(after_cancel["conflicts"], [])

        # Restore exam and verify idempotent 24h & started reminders
        self.svc.exams.set_exam_status(ex1["id"], "scheduled", "")
        fired_24_1 = self.svc.notifications.process_exam_reminders(now_dt=datetime(2027, 4, 9, 12, 0, 0))
        fired_24_2 = self.svc.notifications.process_exam_reminders(now_dt=datetime(2027, 4, 9, 13, 0, 0))
        self.assertEqual(fired_24_1, 1)
        self.assertEqual(fired_24_2, 0)

        fired_st_1 = self.svc.notifications.process_exam_reminders(now_dt=datetime(2027, 4, 10, 9, 15, 0))
        fired_st_2 = self.svc.notifications.process_exam_reminders(now_dt=datetime(2027, 4, 10, 9, 30, 0))
        self.assertEqual(fired_st_1, 1)
        self.assertEqual(fired_st_2, 0)

        # Student A inbox has the automatic exam notifications (with /student#exams URL)
        self._as("S1001", "StudentPass123")
        inbox = self.svc.notifications.inbox()
        titles = [n["title"] for n in inbox["items"]]
        self.assertTrue(any("مد جديد" in t for t in titles))
        self.assertTrue(any("امتحان ملغي" in t for t in titles))
        self.assertTrue(any("تذكير" in t for t in titles))
        self.assertTrue(any("بدأ الامتحان الآن" in t for t in titles))
        self.assertTrue(all(n.get("url") == "/student#exams" for n in inbox["items"]))

        # Student B (different section) received NONE of Section A's exam alerts
        self._as("S1002", "StudentPass123")
        inbox_b = self.svc.notifications.inbox()
        self.assertEqual(inbox_b["items"], [])


if __name__ == "__main__":
    unittest.main()
