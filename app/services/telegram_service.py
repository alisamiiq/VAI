"""Telegram Bot integration: webhook controller, RBAC-scoped actions, and auto Excel dispatch."""
from __future__ import annotations

import contextlib
import html
import json
import logging
import os
import secrets
import tempfile
import urllib.error
import urllib.request
import uuid
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import TYPE_CHECKING, Any

from sqlalchemy import select

from app.core import security
from app.core.exceptions import AuthenticationError, PermissionDeniedError, VAIError, ValidationError
from app.core.permissions import ADMIN_ROLE, P
from app.models import College, Lecture, Role, Student, TelegramLink, User
from app.reports import (
    ar_attendance_status, ar_entity_status, ar_lecture_status, ar_method,
    export_full_workbook, export_report_to_excel, safe_xlsx_filename,
)
from app.services import scope
from app.services.base import BaseService, clean
from app.utils.formatting import fmt_date, fmt_datetime, fmt_time, iraq_now

if TYPE_CHECKING:
    from app.services.container import ServiceContainer

_log = logging.getLogger("vai.telegram")

_COMMANDS = [
    {"command": "start", "description": "القائمة الرئيسية / تسجيل الدخول"},
    {"command": "menu", "description": "عرض القائمة الرئيسية"},
    {"command": "dashboard", "description": "لوحة التحكم والإحصائيات"},
    {"command": "quick", "description": "بدء محاضرة سريعة"},
    {"command": "lectures", "description": "إدارة المحاضرات والحضور"},
    {"command": "departments", "description": "الأقسام والشعب"},
    {"command": "materials", "description": "الملفات والملازم (PDF)"},
    {"command": "students", "description": "البحث وإدارة الطلاب"},
    {"command": "reports", "description": "التقارير وملفات Excel"},
    {"command": "logout", "description": "تسجيل الخروج من البوت"},
]


_DEV_CREDIT_TG = "\n\n<b>علي سامي Developed by Ali Sami</b>"


def _esc(val: Any) -> str:
    return html.escape("" if val is None else str(val), quote=False)


class TelegramService(BaseService):
    """Controls the entire VAI system via Telegram Bot & dispatches Excel reports."""

    def __init__(self, ctx, container: "ServiceContainer") -> None:
        super().__init__(ctx)
        self._app = container

    # ---- configuration helpers (single unified platform bot) -----------
    @contextlib.contextmanager
    def run_for_college(self, college_id: int | None):
        """Kept for backwards compatibility; all colleges share the unified platform bot."""
        yield

    def _root_bot_token(self) -> str:
        tok = clean(self.ctx.settings.value_for_college(None, "telegram_bot_token"))
        return tok or clean(os.environ.get("TELEGRAM_BOT_TOKEN"))

    def bot_token(self) -> str:
        return self._root_bot_token()

    def webhook_secret(self) -> str:
        sec = clean(self.ctx.settings.value_for_college(None, "telegram_webhook_secret"))
        return sec or clean(os.environ.get("TELEGRAM_WEBHOOK_SECRET"))

    def admin_chat_id(self) -> str:
        cid = clean(self.ctx.settings.value_for_college(None, "telegram_admin_chat_id"))
        return cid or clean(os.environ.get("TELEGRAM_ADMIN_CHAT_ID"))

    def is_configured(self) -> bool:
        return bool(self.bot_token())

    # ---- Telegram HTTP API (stdlib only) -------------------------------
    def _api(self, method: str, payload: dict[str, Any] | None = None, *, timeout: float = 10.0) -> dict[str, Any]:
        token = self.bot_token()
        if not token:
            return {"ok": False, "description": "Telegram bot token is not configured."}
        url = f"https://api.telegram.org/bot{token}/{method}"
        data = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            url, data=data, method="POST",
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                return json.loads(raw)
            except Exception:
                return {"ok": False, "description": f"HTTP {exc.code}: {raw[:200]}"}
        except Exception as exc:
            return {"ok": False, "description": str(exc)}

    def _download_tg_file(self, file_id: str, *, timeout: float = 25.0) -> bytes:
        token = self.bot_token()
        if not token:
            raise VAIError("بوت التليجرام غير مُعدّ.")
        info = self._api("getFile", {"file_id": file_id}, timeout=10.0)
        file_path = ((info.get("result") or {}).get("file_path") or "") if info.get("ok") else ""
        if not file_path:
            raise VAIError("تعذر جلب الملف من تليجرام.")
        url = f"https://api.telegram.org/file/bot{token}/{file_path}"
        _max_bytes = 12 * 1024 * 1024
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            data = resp.read(_max_bytes + 1)
            if len(data) > _max_bytes:
                raise VAIError("حجم الملف أكبر من الحد المسموح به (12 MB).")
            return data

    @staticmethod
    def _safe_multipart_filename(filename: str, fallback: str = "file.bin") -> str:
        s = "".join(c for c in str(filename or "") if c not in '\r\n"\\/')
        return s.strip()[:160] or fallback

    def _send_document(self, chat_id: str, filename: str, file_bytes: bytes,
                       caption: str = "", *, mime_type: str = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                       timeout: float = 20.0) -> dict[str, Any]:
        token = self.bot_token()
        if not token:
            return {"ok": False, "description": "Telegram bot token is not configured."}
        safe_fn = self._safe_multipart_filename(filename, "document.xlsx")
        boundary = f"----VAIBoundary{uuid.uuid4().hex}"
        parts: list[bytes] = []

        def add_field(name: str, val: str) -> None:
            parts.append(
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode("utf-8")
            )

        add_field("chat_id", str(chat_id))
        if caption:
            add_field("caption", caption[:1024])
            add_field("parse_mode", "HTML")

        parts.append(
            (
                f"--{boundary}\r\n"
                f"Content-Disposition: form-data; name=\"document\"; filename=\"{safe_fn}\"\r\n"
                f"Content-Type: {mime_type}\r\n\r\n"
            ).encode("utf-8")
            + file_bytes
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        url = f"https://api.telegram.org/bot{token}/sendDocument"
        req = urllib.request.Request(
            url, data=body, method="POST",
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                     "Content-Length": str(len(body))},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                return json.loads(raw)
            except Exception:
                return {"ok": False, "description": f"HTTP {exc.code}: {raw[:200]}"}
        except Exception as exc:
            return {"ok": False, "description": str(exc)}

    def _send_photo(self, chat_id: str, filename: str, png_bytes: bytes,
                    caption: str = "", buttons: list[list[dict[str, str]]] | None = None,
                    *, mime_type: str = "image/png", timeout: float = 20.0) -> dict[str, Any]:
        token = self.bot_token()
        if not token:
            return {"ok": False, "description": "Telegram bot token is not configured."}
        safe_fn = self._safe_multipart_filename(filename, "image.png")
        safe_mime = mime_type if mime_type in ("image/png", "image/jpeg", "image/webp") else "image/png"
        boundary = f"----VAIBoundary{uuid.uuid4().hex}"
        parts: list[bytes] = []

        def add_field(name: str, val: str) -> None:
            parts.append(
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{val}\r\n".encode("utf-8")
            )

        add_field("chat_id", str(chat_id))
        if caption:
            add_field("caption", caption[:1024])
            add_field("parse_mode", "HTML")
        if buttons:
            add_field("reply_markup", json.dumps({"inline_keyboard": buttons}, ensure_ascii=False))

        parts.append(
            (
                f"--{boundary}\r\n"
                f"Content-Disposition: form-data; name=\"photo\"; filename=\"{safe_fn}\"\r\n"
                f"Content-Type: {safe_mime}\r\n\r\n"
            ).encode("utf-8")
            + png_bytes
            + b"\r\n"
        )
        parts.append(f"--{boundary}--\r\n".encode("utf-8"))
        body = b"".join(parts)

        url = f"https://api.telegram.org/bot{token}/sendPhoto"
        req = urllib.request.Request(
            url, data=body, method="POST",
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}",
                     "Content-Length": str(len(body))},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8", "replace")
            try:
                return json.loads(raw)
            except Exception:
                return {"ok": False, "description": f"HTTP {exc.code}: {raw[:200]}"}
        except Exception as exc:
            return {"ok": False, "description": str(exc)}

    def _send_student_qr_card(self, chat_id: str, user_id: int) -> None:
        """Render the student's signed VAI QR card as a crisp PNG and send it as a Telegram photo."""
        def _do(p) -> None:
            if p is None or p.role != "Student":
                return
            from app.utils.qrcode_svg import student_card_png, student_qr_payload
            prof = self._app.students.profile()
            st = prof["student"]
            cfg = self.ctx.settings.get_all()
            inst_line = " — ".join(x for x in (cfg.get("university_name"), cfg.get("college_name")) if x)
            secret = self.ctx.config.auth_secret or "VAI-QR-KEY"
            payload = student_qr_payload(st["student_number"], secret=secret)
            png_bytes = student_card_png(payload, st["student_number"])
            caption = (
                f"🪪 <b>بطاقة حضور المحاضرات — VAI</b>\n"
                + (f"🏛️ {_esc(inst_line)}\n" if inst_line else "")
                + f"━━━━━━━━━━━━\n"
                f"👤 <b>{_esc(st['full_name'])}</b>\n"
                f"🆔 الرقم الجامعي: <code>{_esc(st['student_number'])}</code>\n"
                f"🏢 القسم: {_esc(st['department'])}\n"
                f"🏫 الشعبة: {_esc(st['section'])}"
                + (f" · {_esc(st.get('stage'))}" if st.get("stage") else "")
                + "\n━━━━━━━━━━━━\n"
                "💡 وجّه هذه البطاقة لكاميرا الأستاذ لتسجيل حضورك فوراً.\n"
                "⚠️ مخصصة لتسجيل حضور المحاضرات فقط."
            )
            self._send_photo(
                chat_id, f"VAI_Card_{st['student_number']}.png", png_bytes, caption
            )

        try:
            self._run_authed(chat_id, 0, user_id, _do)
        except Exception as exc:
            _log.warning("Could not send student QR card photo: %s", exc)

    def _send(self, chat_id: str, text: str, buttons: list[list[dict[str, str]]] | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "chat_id": str(chat_id),
            "text": text[:4096],
            "parse_mode": "HTML",
        }
        if buttons is not None:
            payload["reply_markup"] = {"inline_keyboard": buttons}
        return self._api("sendMessage", payload)

    def _edit(self, chat_id: str, message_id: int, text: str,
              buttons: list[list[dict[str, str]]] | None = None) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "chat_id": str(chat_id),
            "message_id": message_id,
            "text": text[:4096],
            "parse_mode": "HTML",
        }
        if buttons is not None:
            payload["reply_markup"] = {"inline_keyboard": buttons}
        res = self._api("editMessageText", payload)
        if not res.get("ok") and "message is not modified" not in str(res.get("description", "")).lower():
            return self._send(chat_id, text, buttons)
        return res

    def _answer_cb(self, cb_id: str, text: str = "", *, alert: bool = False) -> None:
        if not cb_id:
            return
        self._api("answerCallbackQuery", {
            "callback_query_id": cb_id,
            "text": text[:200],
            "show_alert": alert,
        })

    # ---- Admin management API (called from Web Settings) ---------------
    def status(self) -> dict[str, Any]:
        p = self.authorize(P.MANAGE_SETTINGS)
        configured = self.is_configured()
        bot_info: dict[str, Any] = {}
        webhook_info: dict[str, Any] = {}
        if configured:
            me = self._api("getMe", timeout=6.0)
            if me.get("ok"):
                bot_info = me.get("result") or {}
            if p.is_platform_developer:
                wh = self._api("getWebhookInfo", timeout=6.0)
                if wh.get("ok"):
                    webhook_info = wh.get("result") or {}
        with self.db.session() as s:
            rows = s.execute(
                select(TelegramLink, User)
                .outerjoin(User, TelegramLink.user_id == User.id)
                .where(TelegramLink.user_id.is_not(None), scope.user_tenant_filter(s, p))
                .order_by(TelegramLink.last_interaction_at.desc())
            ).all()
            linked = [
                {
                    "chat_id": link.chat_id,
                    "user_id": link.user_id,
                    "user_name": user.name if user else "",
                    "username": user.username if user else "",
                    "role": user.role.name if user and user.role else "",
                    "telegram_username": link.telegram_username,
                    "telegram_name": link.telegram_name,
                    "last_interaction_at": link.last_interaction_at,
                }
                for link, user in rows
            ]
        return {
            "configured": configured,
            "bot": bot_info,
            "webhook": webhook_info,
            "linked_users": linked,
            "auto_send_excel": bool(self.ctx.settings.value("telegram_auto_send_excel")),
        }

    def setup_webhook(self, base_url: str) -> dict[str, Any]:
        p = self.authorize(P.MANAGE_SETTINGS)
        if not p.is_platform_developer:
            raise PermissionDeniedError("platform_developer_only")
        if not self.is_configured():
            raise VAIError("أدخل توكن بوت التليجرام (Bot Token) أولاً ثم احفظ الإعدادات.")
        base = clean(base_url).rstrip("/")
        if not base.startswith("https://"):
            raise VAIError("تفعيل الويب هوك يتطلب رابط HTTPS عام (مثل رابط Vercel).")
        secret = self.webhook_secret()
        if not secret:
            secret = secrets.token_hex(24)
            self.ctx.settings.update({"telegram_webhook_secret": secret})
        study_mode = getattr(self.ctx.config, "study_mode", "morning")
        webhook_url = f"{base}/api/telegram/webhook/{study_mode}"
        res = self._api("setWebhook", {
            "url": webhook_url,
            "secret_token": secret,
            "allowed_updates": ["message", "callback_query"],
        })
        if not res.get("ok"):
            raise VAIError(f"فشل تفعيل الويب هوك: {res.get('description', 'Unknown error')}")
        self._api("setMyCommands", {"commands": _COMMANDS})
        with self.db.session() as s:
            self.audit(s, "telegram.webhook_configured", principal=p, details={"url": webhook_url})
        return {"ok": True, "url": webhook_url, "bot": self._api("getMe").get("result") or {}}

    def send_test_message(self) -> dict[str, Any]:
        p = self.principal()
        if p.role == "Student":
            raise PermissionDeniedError("Staff access required.")
        if not self.is_configured():
            raise VAIError("بوت التليجرام غير مُعدّ بعد.")
        targets: list[str] = []
        if p.is_platform_developer and self.admin_chat_id():
            targets.append(self.admin_chat_id())
        with self.db.session() as s:
            for cid in s.scalars(select(TelegramLink.chat_id).where(TelegramLink.user_id == p.user_id)):
                if cid not in targets:
                    targets.append(cid)
        if not targets:
            raise VAIError("لا يوجد حساب تليجرام مرتبط بعد. اضغط على «ربط حسابي ببوت تيليجرام» أو افتح البوت وسجّل الدخول.")
        sent = 0
        last_err = ""
        for cid in targets:
            res = self._send(
                cid,
                f"✅ <b>تم ربط بوت VAI بنجاح!</b>\n"
                f"👤 الحساب: {_esc(p.name)} (<code>{_esc(p.username)}</code>)\n"
                f"🕒 جاهز لإرسال تقارير Excel والتحكم بالنظام.",
            )
            if res.get("ok"):
                sent += 1
            else:
                last_err = str(res.get("description") or "")
        if not sent:
            raise VAIError(f"تعذر إرسال رسالة الاختبار: {last_err}")
        return {"ok": True, "sent_to": sent}

    def unlink_chat(self, chat_id: str) -> None:
        p = self.authorize(P.MANAGE_SETTINGS)
        with self.db.session() as s:
            link = s.get(TelegramLink, str(chat_id))
            if link is not None and link.user_id is not None:
                allowed_user = s.scalar(
                    select(User.id).where(User.id == link.user_id, scope.user_tenant_filter(s, p))
                )
                if allowed_user is None:
                    raise AuthenticationError("You cannot unlink a chat from another tenant.")
                link.user_id = None
                link.state = ""
                link.state_data = "{}"
                self.audit(s, "telegram.unlinked", principal=p, entity_type="telegram",
                           entity_id=str(chat_id))

    # ---- Automatic Absent Student Notification (via MAIN VAI Bot) ------
    def _notify_absent_students(self, lecture_id: int) -> int:
        """Send an instant Arabic absence alert via the MAIN VAI System bot to each absent student."""
        if not self._root_bot_token():
            return 0
        from sqlalchemy import func
        from app.models import Attendance, AttendanceStatus, Student
        alerts: list[tuple[str, str]] = []
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None or lec.subject is None:
                return 0
            subj_lbl = f"{lec.subject.code} — {lec.subject.name}"
            inst_user = s.get(User, lec.instructor_user_id) if lec.instructor_user_id else None
            inst_name = (
                (inst_user.name if inst_user else "")
                or (lec.subject.instructor_name or "")
                or "—"
            )
            sec_name = lec.section.name if lec.section else "—"
            lec_date = fmt_date(lec.date)
            lec_time = fmt_time(lec.start_time)

            abs_recs = list(s.scalars(
                select(Attendance).where(
                    Attendance.lecture_id == lecture_id,
                    Attendance.status == AttendanceStatus.ABSENT,
                )
            ))
            if not abs_recs:
                return 0
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            if stu_role_id is None:
                return 0
            st_map = {
                st.id: st
                for st in s.scalars(select(Student).where(Student.id.in_([r.student_id for r in abs_recs])))
            }
            usernames = [st.student_number.strip().lower() for st in st_map.values() if st.student_number]
            if not usernames:
                return 0
            uq = select(User).where(func.lower(User.username).in_(usernames), User.role_id == stu_role_id)
            if lec.section and lec.section.department and lec.section.department.college_id is not None:
                uq = uq.where(User.college_id == lec.section.department.college_id)
            user_by_uname = {u.username.lower(): u.id for u in s.scalars(uq)}
            uids = list(user_by_uname.values())
            if not uids:
                return 0
            cids_by_uid: dict[int, list[str]] = {}
            for lk in s.scalars(select(TelegramLink).where(TelegramLink.user_id.in_(uids))):
                if lk.user_id and lk.chat_id:
                    cids_by_uid.setdefault(lk.user_id, []).append(str(lk.chat_id))
            for st in st_map.values():
                uid = user_by_uname.get((st.student_number or "").strip().lower())
                if not uid:
                    continue
                for cid in cids_by_uid.get(uid, []):
                    msg = (
                        f"⚠️ <b>إشعار غياب — VAI System</b>\n\n"
                        f"عزيزي الطالب <b>{_esc(st.full_name)}</b>،\n"
                        f"نود إعلامك بأنه تم تسجيلك <b>غائباً</b> في المحاضرة التالية:\n\n"
                        f"📚 <b>المادة:</b> {_esc(subj_lbl)}\n"
                        f"👨‍🏫 <b>التدريسي:</b> {_esc(inst_name)}\n"
                        f"🏫 <b>الشعبة:</b> {_esc(sec_name)}\n"
                        f"📅 <b>التاريخ:</b> {lec_date}\n"
                        f"⏰ <b>الوقت:</b> {lec_time}\n\n"
                        "يرجى متابعة سجل حضورك عبر بوابة الطالب."
                    )
                    alerts.append((cid, msg))

        sent = 0
        for cid, msg in alerts:
            res = self._send(cid, msg)
            if res.get("ok"):
                sent += 1
        return sent

    # ---- Automatic Excel Dispatch when Lecture Closes ------------------
    def notify_lecture_closed(self, lecture_id: int, *, closed_by_user_id: int | None = None) -> dict[str, Any]:
        """Notify absent students via unified bot AND send lecture Excel strictly to that college's Admin / Doctor."""
        try:
            absent_notified = 0
            try:
                absent_notified = self._notify_absent_students(lecture_id)
            except Exception as exc:
                _log.warning("_notify_absent_students(%s) failed: %s", lecture_id, exc)
            with self.db.session() as s:
                lec = s.get(Lecture, lecture_id)
                if lec is None:
                    return {"sent": 0, "absent_notified": absent_notified, "error": "lecture_not_found"}
                lec_col_id = lec.subject.college_id if lec.subject else None
            if not self.is_configured() or not bool(self.ctx.settings.value_for_college(lec_col_id, "telegram_auto_send_excel")):
                return {"sent": 0, "absent_notified": absent_notified, "skipped": True}
            with self.db.session() as s:
                lec = s.get(Lecture, lecture_id)
                if lec is None:
                    return {"sent": 0, "absent_notified": absent_notified, "error": "lecture_not_found"}
                if lec_col_id is not None:
                    col_pred = User.college_id == lec_col_id
                else:
                    col_pred = (User.college_id.is_(None)) & (User.university_id.is_(None))
                primary_admin_id = s.scalar(
                    select(User.id).join(Role)
                    .where(Role.name == ADMIN_ROLE, User.is_active.is_(True), col_pred)
                    .order_by(User.id.asc()).limit(1)
                )
                target_user_ids: list[int] = []
                for uid in (primary_admin_id, lec.instructor_user_id, closed_by_user_id):
                    if uid and uid not in target_user_ids:
                        target_user_ids.append(uid)

                chat_ids: list[str] = []
                # Only fall back to platform developer's admin_chat_id for root (non-college) lectures
                if lec_col_id is None:
                    fallback_admin_cid = self.admin_chat_id()
                    if fallback_admin_cid:
                        chat_ids.append(fallback_admin_cid)
                if target_user_ids:
                    q = (
                        select(TelegramLink.chat_id)
                        .join(User, TelegramLink.user_id == User.id)
                        .where(TelegramLink.user_id.in_(target_user_ids), User.is_active.is_(True))
                    )
                    if lec_col_id is not None:
                        q = q.where(User.college_id == lec_col_id)
                    for cid in s.scalars(q):
                        if cid and cid not in chat_ids:
                            chat_ids.append(cid)

                exec_uid = closed_by_user_id or primary_admin_id or lec.instructor_user_id

            if not chat_ids or not exec_uid:
                return {"sent": 0, "absent_notified": absent_notified, "reason": "no_recipients"}

            with self.ctx.auth.run_as_user(exec_uid):
                rep = self._app.reports.lecture_report(lecture_id)
                lec_info = self._app.lectures.get(lecture_id)
                cfg = self.ctx.settings.get_all()
                uni = str(cfg.get("university_name") or "VAI")
                col = str(cfg.get("college_name") or "")
                banner = f"{uni} — {col}" if col else uni

            with tempfile.TemporaryDirectory() as td:
                fname = safe_xlsx_filename(f"حضور_{lec_info['subject']}_{lec_info['section']}_{lec_info['date']}")
                out = export_report_to_excel(rep, Path(td) / fname, university_name=banner)
                xlsx_bytes = out.read_bytes()

            if rep.summary and "حاضر" in rep.summary:
                counts = {
                    "present": int(rep.summary.get("حاضر") or 0),
                    "late": int(rep.summary.get("متأخر") or 0),
                    "absent": int(rep.summary.get("غائب") or 0),
                    "excused": int(rep.summary.get("مجاز") or 0),
                }
            else:
                counts = {"present": 0, "late": 0, "absent": 0, "excused": 0}
                for row in rep.rows:
                    cell_txt = " ".join(str(x).lower() for x in row)
                    if "حاضر" in cell_txt or "present" in cell_txt:
                        counts["present"] += 1
                    elif "متأخر" in cell_txt or "late" in cell_txt:
                        counts["late"] += 1
                    elif "مجاز" in cell_txt or "excused" in cell_txt:
                        counts["excused"] += 1
                    elif "غائب" in cell_txt or "absent" in cell_txt:
                        counts["absent"] += 1
            total = sum(counts.values())
            attended = counts["present"] + counts["late"]
            eff_total = max(0, total - counts["excused"])
            rate = f"{(attended * 100 / eff_total):.1f}%" if eff_total else "0%"

            caption = (
                f"📊 <b>تقرير حضور المحاضرة (تلقائي)</b>\n"
                f"📚 <b>المادة:</b> {_esc(lec_info['subject_code'])} — {_esc(lec_info['subject'])}\n"
                f"🏫 <b>الشعبة:</b> {_esc(lec_info['section'])}\n"
                f"👨‍🏫 <b>الأستاذ:</b> {_esc(lec_info['instructor'] or '—')}\n"
                f"📅 <b>التاريخ:</b> {fmt_date(lec_info['date'])} ({fmt_time(lec_info['start_time'])})\n\n"
                f"✅ حاضر: <b>{counts['present']}</b> | ⏰ متأخر: <b>{counts['late']}</b>\n"
                f"❌ غائب: <b>{counts['absent']}</b> | 📝 مجاز: <b>{counts['excused']}</b>\n"
                f"📈 نسبة الحضور: <b>{rate}</b> ({attended}/{total})"
            )

            sent = 0
            for cid in chat_ids:
                res = self._send_document(cid, fname, xlsx_bytes, caption)
                if res.get("ok"):
                    sent += 1
                else:
                    _log.warning("Telegram sendDocument failed for %s: %s", cid, res.get("description"))
            return {"sent": sent, "recipients": len(chat_ids), "absent_notified": absent_notified}
        except Exception as exc:
            _log.warning("notify_lecture_closed(%s) failed: %s", lecture_id, exc)
            return {"sent": 0, "error": str(exc)}

    # ---- Webhook Entry Point -------------------------------------------
    def handle_update(self, update: dict[str, Any]) -> dict[str, Any]:
        """Process one Telegram Update (message or callback_query)."""
        if not isinstance(update, dict):
            return {"ok": True}
        if "callback_query" in update:
            cb = update["callback_query"] or {}
            msg = cb.get("message") or {}
            chat_id = str((msg.get("chat") or {}).get("id") or "")
            msg_id = int(msg.get("message_id") or 0)
            cb_id = str(cb.get("id") or "")
            data = str(cb.get("data") or "")
            from_user = cb.get("from") or {}
            if chat_id:
                self._dispatch_interaction(
                    chat_id=chat_id, msg_id=msg_id, cb_id=cb_id, data=data, text="",
                    from_user=from_user, user_msg_id=0,
                )
            return {"ok": True}

        if "message" in update:
            msg = update["message"] or {}
            chat_id = str((msg.get("chat") or {}).get("id") or "")
            text = clean(msg.get("text"))
            doc = msg.get("document")
            caption = clean(msg.get("caption"))
            user_msg_id = int(msg.get("message_id") or 0)
            from_user = msg.get("from") or {}
            if chat_id and (text or doc):
                self._dispatch_interaction(
                    chat_id=chat_id, msg_id=0, cb_id="", data="", text=text,
                    from_user=from_user, user_msg_id=user_msg_id, document=doc, caption=caption,
                )
        return {"ok": True}

    # ---- Link & State helpers ------------------------------------------
    def _ensure_link(self, chat_id: str, from_user: dict[str, Any]) -> TelegramLink:
        tg_uname = clean(from_user.get("username"))[:120]
        tg_name = clean(f"{from_user.get('first_name', '')} {from_user.get('last_name', '')}")[:160]
        with self.db.session() as s:
            link = s.get(TelegramLink, chat_id)
            if link is None:
                link = TelegramLink(chat_id=chat_id, telegram_username=tg_uname, telegram_name=tg_name)
                s.add(link)
            else:
                if tg_uname:
                    link.telegram_username = tg_uname
                if tg_name:
                    link.telegram_name = tg_name
                link.last_interaction_at = datetime.now()
            s.flush()
            s.expunge(link)
            return link

    def _set_state(self, chat_id: str, state: str = "", data: dict[str, Any] | None = None,
                   *, user_id: int | None | object = ...) -> None:
        with self.db.session() as s:
            link = s.get(TelegramLink, chat_id)
            if link is None:
                link = TelegramLink(chat_id=chat_id)
                s.add(link)
            link.state = state
            link.state_data = json.dumps(data or {}, ensure_ascii=False)
            if user_id is not ...:
                link.user_id = user_id  # type: ignore[assignment]
            link.last_interaction_at = datetime.now()

    def _reply(self, chat_id: str, msg_id: int, text: str,
               buttons: list[list[dict[str, str]]] | None = None) -> None:
        if msg_id:
            self._edit(chat_id, msg_id, text, buttons)
        else:
            self._send(chat_id, text, buttons)

    # ---- Main Router ---------------------------------------------------
    def _dispatch_interaction(self, *, chat_id: str, msg_id: int, cb_id: str, data: str,
                              text: str, from_user: dict[str, Any], user_msg_id: int,
                              document: dict[str, Any] | None = None, caption: str = "") -> None:
        link = self._ensure_link(chat_id, from_user)
        try:
            state_data = json.loads(link.state_data or "{}")
        except Exception:
            state_data = {}

        # Commands always reset conversational state
        if text.startswith("/"):
            cmd_parts = text.split(maxsplit=2)
            cmd = cmd_parts[0].lower().split("@")[0]
            arg1 = cmd_parts[1] if len(cmd_parts) > 1 else ""
            arg2 = cmd_parts[2] if len(cmd_parts) > 2 else ""

            if cmd == "/logout":
                self._set_state(chat_id, "", {}, user_id=None)
                self._send(chat_id, "👋 تم تسجيل الخروج من البوت بنجاح.",
                           [[{"text": "🔐 تسجيل الدخول", "callback_data": "auth:login"}]])
                return

            if cmd == "/login":
                if arg1 and arg2:
                    self._try_delete(chat_id, user_msg_id)
                    self._perform_login(chat_id, 0, arg1, arg2)
                else:
                    self._set_state(chat_id, "login_user", {})
                    self._send(chat_id, "🔐 أرسل <b>اسم المستخدم (Username)</b> الخاص بحسابك في VAI:")
                return

            if cmd in ("/start", "/menu"):
                self._set_state(chat_id, "", {})
                if cmd == "/start" and arg1 and arg1.startswith("stu_"):
                    self._consume_student_deeplink(chat_id, 0, arg1)
                    return
                # Auto-recognize platform developer by configured admin chat ID
                if self._is_root_admin_chat(chat_id):
                    dev_uid = self._find_root_dev_user_id()
                    if dev_uid:
                        if link.user_id != dev_uid:
                            self._set_state(chat_id, "", {}, user_id=dev_uid)
                        self._show_main_menu(chat_id, 0, dev_uid, banner="👑 <b>تم التعرف عليك تلقائياً كمطور المنصة الرئيسي!</b>\n\n")
                        return
                # Promoted bot admin/supervisor shortcut
                b_role = self._bot_role_for_chat(chat_id)
                if b_role and not link.user_id:
                    self._handle_bot_panel(chat_id, 0, None, ["menu"], {})
                    return
                if not link.user_id:
                    self._send_welcome_unlinked(chat_id, 0)
                    return
                self._show_main_menu(chat_id, 0, link.user_id)
                return

            if not link.user_id:
                self._send_welcome_unlinked(chat_id, 0)
                return

            self._set_state(chat_id, "", {})
            cmd_map = {
                "/dashboard": "nav:dashboard",
                "/quick": "quick:start",
                "/lectures": "lec:list:0",
                "/departments": "dept:list",
                "/materials": "mat:menu",
                "/students": "stu:menu",
                "/reports": "rep:menu",
                "/master": "nav:master",
            }
            if cmd == "/student" and arg1:
                self._run_authed(chat_id, 0, link.user_id,
                                 lambda p: self._render_student_search(chat_id, 0, p, text.split(maxsplit=1)[1]))
                return
            if cmd in cmd_map:
                data = cmd_map[cmd]
            else:
                self._show_main_menu(chat_id, 0, link.user_id)
                return

        # Callback login trigger
        if data == "auth:login":
            self._answer_cb(cb_id)
            if self._is_root_admin_chat(chat_id):
                dev_uid = self._find_root_dev_user_id()
                if dev_uid:
                    self._set_state(chat_id, "", {}, user_id=dev_uid)
                    self._show_main_menu(chat_id, msg_id, dev_uid, banner="👑 <b>تم تسجيل دخول المطور تلقائياً!</b>\n\n")
                    return
            self._set_state(chat_id, "login_user", {})
            self._reply(chat_id, msg_id, "🔐 أرسل <b>اسم المستخدم (Username)</b> الخاص بحسابك في VAI:")
            return

        if data == "auth:welcome":
            self._answer_cb(cb_id)
            self._set_state(chat_id, "", {})
            self._send_welcome_unlinked(chat_id, msg_id)
            return

        if data == "auth:logout":
            self._answer_cb(cb_id, "تم تسجيل الخروج")
            self._set_state(chat_id, "", {}, user_id=None)
            self._reply(
                chat_id, msg_id,
                "👋 <b>تم تسجيل الخروج من البوت بنجاح.</b>",
                [[{"text": "🔐 تسجيل الدخول", "callback_data": "auth:login"}]],
            )
            return

        # Stateful text input flows (login + forms)
        if text and not data:
            if link.state == "stu_qr_login" or (not link.user_id and text.strip().upper().startswith("VAI:STU:")):
                self._try_delete(chat_id, user_msg_id)
                self._perform_student_qr_login(chat_id, 0, text)
                return
            if link.state == "login_user":
                self._set_state(chat_id, "login_pass", {"username": text})
                self._send(chat_id, "🔑 الآن أرسل <b>كلمة المرور</b> (سيتم حذف رسالتك تلقائياً للأمان):")
                return
            if link.state == "login_pass":
                self._try_delete(chat_id, user_msg_id)
                uname = str(state_data.get("username") or "")
                self._perform_login(chat_id, 0, uname, text)
                return
            if link.state == "plat_col_apass":
                self._try_delete(chat_id, user_msg_id)

        # Allow promoted bot admins/supervisors to use bot:* panel even without a web account link
        if data.startswith("bot:") and self._bot_role_for_chat(chat_id):
            self._answer_cb(cb_id)
            if link.user_id:
                self._run_authed(chat_id, msg_id, link.user_id,
                                 lambda p: self._handle_bot_panel(chat_id, msg_id, p, data.split(":")[1:], state_data))
            else:
                self._handle_bot_panel(chat_id, msg_id, None, data.split(":")[1:], state_data)
            return

        if text and not data and link.state == "bot_bc_msg" and self._bot_role_for_chat(chat_id) in ("developer", "admin"):
            self._handle_bot_broadcast_preview(chat_id, state_data, text)
            return

        if not link.user_id:
            if cb_id:
                self._answer_cb(cb_id, "يرجى تسجيل الدخول أولاً", alert=True)
            self._send_welcome_unlinked(chat_id, msg_id)
            return

        if document and not data:
            self._run_authed(
                chat_id, 0, link.user_id,
                lambda p: self._handle_document_upload(chat_id, p, link.state, state_data, document, caption),
            )
            return

        if text and not data and link.state:
            self._run_authed(chat_id, 0, link.user_id,
                             lambda p: self._handle_text_state(chat_id, p, link.state, state_data, text))
            return

        if data:
            self._answer_cb(cb_id)
            self._run_authed(chat_id, msg_id, link.user_id,
                             lambda p: self._handle_callback(chat_id, msg_id, p, data, state_data))
            return

        self._show_main_menu(chat_id, msg_id, link.user_id)

    def _try_delete(self, chat_id: str, message_id: int) -> None:
        if message_id:
            self._api("deleteMessage", {"chat_id": str(chat_id), "message_id": message_id})

    def create_student_deeplink(self, user_id: int, *, college_id: int | None = None) -> dict:
        """Create a short, single-use, 15-minute Telegram deep link pointing to the MAIN VAI System bot."""
        import json as _json
        import secrets as _secrets
        import time as _time
        from app.models import Setting

        bot_token = self._root_bot_token()
        if not bot_token:
            raise ValidationError("لم يتم إعداد بوت VAI System الرئيسي بعد.")
        # Fetch & cache MAIN bot username globally
        bot_username = ""
        cache_key = "tg_bot_un:root"
        with self._app.db.session() as s:
            row = s.get(Setting, cache_key)
            if row is not None:
                try:
                    obj = _json.loads(row.value)
                    if obj.get("tok_tail") == bot_token[-8:] and obj.get("username"):
                        bot_username = str(obj["username"])
                except Exception:
                    pass
        if not bot_username:
            url = f"https://api.telegram.org/bot{bot_token}/getMe"
            try:
                with urllib.request.urlopen(urllib.request.Request(url, method="GET"), timeout=8.0) as resp:
                    me = _json.loads(resp.read().decode("utf-8"))
            except Exception:
                me = self._api("getMe", timeout=8.0)
            bot_username = str((me.get("result") or {}).get("username") or "").strip().lstrip("@")
            if not bot_username:
                raise VAIError("تعذّر الحصول على معرّف بوت VAI System الرئيسي. تأكد من صحة رمز البوت.")
            with self._app.db.session() as s:
                row = s.get(Setting, cache_key)
                val = _json.dumps({"username": bot_username, "tok_tail": bot_token[-8:]})
                if row is None:
                    s.add(Setting(key=cache_key, value=val))
                else:
                    row.value = val

        token = "stu_" + _secrets.token_urlsafe(18).replace("-", "").replace("_", "")[:24]
        payload = _json.dumps({
            "user_id": int(user_id),
            "college_id": college_id,
            "exp": int(_time.time()) + 900,
        })
        with self._app.db.session() as s:
            s.add(Setting(key=f"tg_dl:{token}", value=payload))
        return {
            "url": f"https://t.me/{bot_username}?start={token}",
            "tg_url": f"tg://resolve?domain={bot_username}&start={token}",
            "bot_username": bot_username,
        }

    def _consume_student_deeplink(self, chat_id: str, msg_id: int, token: str) -> None:
        import json as _json
        import time as _time
        from app.models import Setting

        key = f"tg_dl:{token.strip()}"
        data = None
        with self._app.db.session() as s:
            row = s.get(Setting, key)
            if row is not None:
                try:
                    data = _json.loads(row.value)
                except Exception:
                    data = None
                s.delete(row)
        if not data or int(data.get("exp") or 0) < int(_time.time()):
            self._reply(
                chat_id, msg_id,
                "⚠️ <b>انتهت صلاحية رابط الدخول أو تم استخدامه مسبقاً.</b>\n"
                "افتح حسابك في الموقع واضغط على زر «ربط حسابي ببوت تيليجرام» مجدداً.",
            )
            return
        uid = data.get("user_id")
        with self._app.db.session() as s:
            u = s.get(User, int(uid)) if uid else None
            if u is None or not u.is_active or not self._app.auth._is_tenant_active(s, u):
                self._reply(chat_id, msg_id, "❌ الحساب غير نشط أو غير موجود.")
                return
        self._set_state(chat_id, "", {}, user_id=int(uid))
        self._show_main_menu(
            chat_id, msg_id, int(uid),
            banner="✅ <b>تم ربط حسابك ببوت تيليجرام تلقائياً!</b>\n\n",
        )

    def _send_welcome_unlinked(self, chat_id: str, msg_id: int) -> None:
        self._reply(
            chat_id, msg_id,
            "👋 <b>أهلاً بك في بوت VAI System</b>\n\n"
            "لربط حسابك بالبوت تلقائياً، افتح حسابك في موقع النظام واضغط على <b>«ربط حسابي ببوت تيليجرام»</b>، "
            "أو أرسل الأمر <code>/login</code> لتسجيل الدخول بحساب الكلية أو التدريسي."
            f"{_DEV_CREDIT_TG}",
        )

    def _perform_student_qr_login(self, chat_id: str, msg_id: int, qr_payload: str) -> None:
        try:
            principal = self._app.auth.login_by_qr(qr_payload, client="telegram", create_session=False)
            self._set_state(chat_id, "", {}, user_id=principal.user_id)
            self._show_main_menu(chat_id, msg_id, principal.user_id, banner="✅ <b>تم تسجيل دخول الطالب بنجاح!</b>\n\n")
        except VAIError as exc:
            self._set_state(chat_id, "", {})
            self._reply(chat_id, msg_id, f"❌ {_esc(exc.message)}",
                        [[{"text": "🔄 إعادة المحاولة", "callback_data": "auth:login"}],
                         [{"text": "🔙 الرئيسية", "callback_data": "auth:welcome"}]])

    def _perform_login(self, chat_id: str, msg_id: int, username: str, password: str) -> None:
        try:
            principal = self._app.auth.verify_credentials(username, password, client="telegram")
            self._set_state(chat_id, "", {}, user_id=principal.user_id)
            self._show_main_menu(chat_id, msg_id, principal.user_id, banner="✅ <b>تم تسجيل الدخول بنجاح!</b>\n\n")
        except VAIError as exc:
            self._set_state(chat_id, "", {})
            self._reply(chat_id, msg_id, f"❌ {_esc(exc.message)}",
                        [[{"text": "🔄 إعادة المحاولة", "callback_data": "auth:login"}]])

    def _run_authed(self, chat_id: str, msg_id: int, user_id: int, fn) -> None:
        try:
            with self.ctx.auth.run_as_user(user_id) as principal:
                fn(principal)
        except AuthenticationError:
            self._set_state(chat_id, "", {}, user_id=None)
            self._reply(chat_id, msg_id, "⚠️ تم تعطيل الحساب أو حذفه أو تغيّرت صلاحياته. يرجى تسجيل الدخول مجدداً.",
                        [[{"text": "🔐 تسجيل الدخول", "callback_data": "auth:login"}]])
        except VAIError as exc:
            self._reply(chat_id, msg_id, f"⚠️ {_esc(exc.message)}",
                        [[{"text": "🏠 القائمة الرئيسية", "callback_data": "nav:menu"}]])
        except Exception:
            _log.exception("Telegram handler error")
            self._reply(chat_id, msg_id, "❌ حدث خطأ غير متوقع أثناء تنفيذ الطلب. يرجى المحاولة لاحقاً.",
                        [[{"text": "🏠 القائمة الرئيسية", "callback_data": "nav:menu"}]])

    # ---- Main Menu -----------------------------------------------------
    def _show_main_menu(self, chat_id: str, msg_id: int, user_id: int, *, banner: str = "") -> None:
        self._run_authed(chat_id, msg_id, user_id, lambda p: self._render_main_menu(chat_id, msg_id, p, banner=banner))

    def _render_main_menu(self, chat_id: str, msg_id: int, p, *, banner: str = "") -> None:
        if p.role == "Student":
            prof = self._app.students.profile()
            st = prof["student"]
            ov = prof["stats"]
            rate_val = ov.get("rate") or 0.0
            text = (
                f"{banner}🎓 <b>بوابة الطالب — VAI</b>\n"
                f"👤 {_esc(st['full_name'])} (<code>{_esc(st['student_number'])}</code>)\n"
                f"🏫 الشعبة: {_esc(st['section'])} | المرحلة: {_esc(st.get('stage') or '—')}\n"
                f"📊 نسبة الحضور: <b>{rate_val:.1f}%</b> ({ov.get('attended', 0)}/{ov.get('expected', 0)})"
                f"{_DEV_CREDIT_TG}"
            )
            btns = [
                [{"text": "🗓️ الجدول الأسبوعي", "callback_data": "stu:schedule"},
                 {"text": "📚 الملفات والملازم (PDF)", "callback_data": "mat:menu"}],
                [{"text": "🔄 تحديث", "callback_data": "nav:menu"},
                 {"text": "🚪 خروج", "callback_data": "auth:logout"}],
            ]
            self._reply(chat_id, msg_id, text, btns)
            return

        if p.is_platform_developer:
            text = (
                f"{banner}👑 <b>لوحة مطور المنصة الرئيسي — VAI</b>\n"
                f"👤 مرحباً <b>{_esc(p.name)}</b> (<code>{_esc(p.username)}</code>)\n"
                f"إنشاء وإدارة حسابات الكليات، البوت، المشتركين، والإذاعة:"
                f"{_DEV_CREDIT_TG}"
            )
            btns = [
                [{"text": "🤖 إدارة البوت والإحصائيات", "callback_data": "bot:menu"},
                 {"text": "📣 إذاعة للجميع", "callback_data": "bot:bc"}],
                [{"text": "📊 إحصائيات المنصة", "callback_data": "plat:overview"},
                 {"text": "🏫 الحسابات والكليات", "callback_data": "plat:cols"}],
                [{"text": "➕ إنشاء حساب جديد", "callback_data": "plat:add_col"},
                 {"text": "⚙️ الإعدادات", "callback_data": "set:menu"}],
                [{"text": "🚪 تسجيل الخروج", "callback_data": "auth:logout"}],
            ]
            self._reply(chat_id, msg_id, text, btns)
            return

        cfg = self.ctx.settings.get_all()
        inst_parts = [x for x in (cfg.get("university_name"), cfg.get("college_name")) if x]
        inst_line = f"🏫 <b>{_esc(' — '.join(inst_parts))}</b>\n" if inst_parts else ""
        needs_naming = (
            p.college_id is not None
            and p.has(P.MANAGE_SETTINGS)
            and not self.ctx.settings.raw_college_value(p.college_id, "college_name")
        )
        role_label = "المشرف الرئيسي" if p.is_primary else _esc(p.role)
        text = (
            f"{banner}🛡️ <b>لوحة تحكم VAI — {role_label}</b>\n"
            f"{inst_line}"
            f"👤 مرحباً <b>{_esc(p.name)}</b> (<code>{_esc(p.username)}</code>)\n"
            + ("💡 يمكنك تسمية كليتك الآن من الزر أدناه لتظهر في التقارير والبطاقات." if needs_naming else "اختر العملية المطلوبة من الأزرار أدناه:")
            + _DEV_CREDIT_TG
        )
        rows: list[list[dict[str, str]]] = []
        if needs_naming:
            rows.append([{"text": "✏️ تسمية كليتك الآن", "callback_data": "set:college_name"}])
        rows.extend([
            [{"text": "📊 لوحة التحكم", "callback_data": "nav:dashboard"},
             {"text": "⚡ محاضرة سريعة", "callback_data": "quick:start"}],
            [{"text": "📅 المحاضرات والحضور", "callback_data": "lec:list:0"},
             {"text": "🏛️ الأقسام والشعب", "callback_data": "dept:list"}],
            [{"text": "🎓 الطلاب", "callback_data": "stu:menu"},
             {"text": "📚 المواد الدراسية", "callback_data": "subj:list"}],
            [{"text": "📄 الملفات والملازم", "callback_data": "mat:menu"},
             {"text": "📈 التقارير و Excel", "callback_data": "rep:menu"}],
        ])
        admin_row: list[dict[str, str]] = []
        if p.is_primary:
            admin_row.append({"text": "👁️ متابعة المشرف", "callback_data": "nav:master"})
        if p.has(P.MANAGE_USERS):
            admin_row.append({"text": "👥 الحسابات", "callback_data": "acc:list"})
        if p.has(P.MANAGE_SETTINGS):
            admin_row.append({"text": "⚙️ الإعدادات", "callback_data": "set:menu"})
        if admin_row:
            rows.append(admin_row)
        rows.append([{"text": "🚪 تسجيل الخروج", "callback_data": "auth:logout"}])
        self._reply(chat_id, msg_id, text, rows)

    # ---- Callback Dispatcher -------------------------------------------
    def _handle_callback(self, chat_id: str, msg_id: int, p, data: str,
                         prev_state_data: dict[str, Any] | None = None) -> None:
        self._set_state(chat_id, "", {})
        parts = data.split(":")
        ns = parts[0]

        if data == "nav:menu":
            self._render_main_menu(chat_id, msg_id, p)
        elif data == "nav:dashboard":
            self._render_dashboard(chat_id, msg_id, p)
        elif ns == "plat":
            self._handle_platform(chat_id, msg_id, p, parts[1:])
        elif ns == "bot":
            self._handle_bot_panel(chat_id, msg_id, p, parts[1:], prev_state_data or {})
        elif ns == "set":
            self._handle_settings(chat_id, msg_id, p, parts[1:])
        elif data == "nav:master":
            self._render_master(chat_id, msg_id, p)
        elif ns == "quick":
            self._handle_quick(chat_id, msg_id, p, parts[1:])
        elif ns == "lec":
            self._handle_lectures(chat_id, msg_id, p, parts[1:])
        elif ns == "att":
            self._handle_attendance(chat_id, msg_id, p, parts[1:])
        elif ns == "dept":
            self._handle_departments(chat_id, msg_id, p, parts[1:])
        elif ns == "mat":
            self._handle_materials(chat_id, msg_id, p, parts[1:], prev_state_data or {})
        elif ns == "sec":
            self._handle_sections(chat_id, msg_id, p, parts[1:])
        elif ns == "stu":
            if parts[1:2] == ["schedule"] and p.role == "Student":
                self._send_student_schedule(chat_id, msg_id, p)
                return
            self._handle_students(chat_id, msg_id, p, parts[1:])
        elif ns == "subj":
            self._handle_subjects(chat_id, msg_id, p, parts[1:])
        elif ns == "rep":
            self._handle_reports(chat_id, msg_id, p, parts[1:])
        elif ns == "acc":
            self._handle_accounts(chat_id, msg_id, p, parts[1:])

    # ---- Bot Admin, Stats, Subscribers & Broadcast Panel ---------------
    def _root_admin_chat_id(self) -> str:
        cid = clean(self.ctx.settings.value_for_college(None, "telegram_admin_chat_id"))
        return cid or clean(os.environ.get("TELEGRAM_ADMIN_CHAT_ID"))

    def _is_root_admin_chat(self, chat_id: str) -> bool:
        target = self._root_admin_chat_id()
        return bool(target and str(chat_id).strip() == target.strip())

    def _find_root_dev_user_id(self) -> int | None:
        with self._app.db.session() as s:
            q = (
                select(User.id)
                .join(Role, User.role_id == Role.id)
                .where(
                    User.is_active.is_(True),
                    User.college_id.is_(None),
                    User.university_id.is_(None),
                    Role.name == "Administrator",
                )
                .order_by(User.id.asc())
                .limit(1)
            )
            uid = s.scalar(q)
            return int(uid) if uid is not None else None

    def _bot_admins_list(self) -> list[dict[str, str]]:
        from app.models import Setting
        with self._app.db.session() as s:
            row = s.get(Setting, "tg_bot_admins")
            if row is None:
                return []
            try:
                val = json.loads(row.value)
                return val if isinstance(val, list) else []
            except Exception:
                return []

    def _save_bot_admins(self, items: list[dict[str, str]]) -> None:
        from app.models import Setting
        with self._app.db.session() as s:
            row = s.get(Setting, "tg_bot_admins")
            raw = json.dumps(items, ensure_ascii=False)
            if row is None:
                s.add(Setting(key="tg_bot_admins", value=raw))
            else:
                row.value = raw

    def _bot_role_for_chat(self, chat_id: str, p=None) -> str | None:
        cid = str(chat_id).strip()
        if (p is not None and p.is_platform_developer) or self._is_root_admin_chat(cid):
            return "developer"
        for item in self._bot_admins_list():
            if str(item.get("chat_id") or "").strip() == cid:
                return "admin" if item.get("role") == "admin" else "supervisor"
        return None

    def _bot_subscriber_rows(self) -> list[dict[str, Any]]:
        """Load every real Telegram subscriber with resolved role & last interaction."""
        with self._app.db.session() as s:
            links = list(s.scalars(select(TelegramLink).order_by(TelegramLink.last_interaction_at.desc())))
            uids = {lk.user_id for lk in links if lk.user_id}
            users_map: dict[int, tuple[User, str]] = {}
            if uids:
                for u, rname in s.execute(select(User, Role.name).join(Role, User.role_id == Role.id).where(User.id.in_(uids))):
                    users_map[u.id] = (u, rname)
            out: list[dict[str, Any]] = []
            for lk in links:
                u_info = users_map.get(lk.user_id) if lk.user_id else None
                u_obj, rname = u_info if u_info else (None, "")
                is_dev = bool(u_obj and u_obj.college_id is None and u_obj.university_id is None and rname == "Administrator")
                cat = "dev" if is_dev else ("student" if rname == "Student" else ("staff" if u_obj else "unlinked"))
                out.append({
                    "chat_id": str(lk.chat_id),
                    "name": (u_obj.name if u_obj else lk.telegram_name) or "مستخدم",
                    "username": lk.telegram_username or "",
                    "role": rname or "",
                    "category": cat,
                    "last_seen": lk.last_interaction_at,
                })
            return out

    def _bot_target_chats(self, target: str) -> list[str]:
        rows = self._bot_subscriber_rows()
        if target == "students":
            return [r["chat_id"] for r in rows if r["category"] == "student"]
        if target == "staff":
            return [r["chat_id"] for r in rows if r["category"] in ("staff", "dev")]
        return [r["chat_id"] for r in rows]

    def _send_student_schedule(self, chat_id: str, msg_id: int, p) -> None:
        """Send the student's section-specific (or department fallback) weekly schedule & photo."""
        import base64 as _b64
        from datetime import time as _time
        from app.models import Setting as _Set

        day_labels = [
            ("sun", "الأحد"), ("mon", "الإثنين"), ("tue", "الثلاثاء"),
            ("wed", "الأربعاء"), ("thu", "الخميس"), ("fri", "الجمعة"), ("sat", "السبت"),
        ]

        def _fmt_hhmm(raw: str) -> str:
            if not raw or ":" not in raw:
                return raw or "—"
            try:
                hh, mm = raw.split(":", 1)
                return fmt_time(_time(int(hh), int(mm)))
            except Exception:
                return raw

        with self.db.session() as s:
            st = scope.own_student(s, p)
            if st is None or not st.department_id:
                self._reply(chat_id, msg_id, "⚠️ لا يوجد قسم مرتبط بحسابك حالياً.",
                            [[{"text": "🔙 الرئيسية", "callback_data": "nav:menu"}]])
                return
            did = st.department_id
            sid = st.section_id or 0
            dname = st.department.name if st.department else ""
            sname = st.section.name if st.section else ""

            def _load_json(key: str):
                row = s.get(_Set, key)
                if row is None:
                    return None
                try:
                    return json.loads(row.value)
                except Exception:
                    return None

            data = _load_json(f"sched:d:{did}:s:{sid}")
            if data is None and sid:
                data = _load_json(f"sched:d:{did}:s:0")
            img_obj = _load_json(f"sched_img:d:{did}:s:{sid}")
            if img_obj is None and sid:
                img_obj = _load_json(f"sched_img:d:{did}:s:0")

        days = data.get("days") if isinstance(data, dict) and isinstance(data.get("days"), dict) else {}
        header = f"🗓️ <b>الجدول الأسبوعي</b>\n🏢 {_esc(dname)}" + (f" · 🏫 {_esc(sname)}" if sname else "") + "\n"
        lines = [header]
        has_any_slot = False
        for dk, dlbl in day_labels:
            info = days.get(dk) if isinstance(days.get(dk), dict) else {}
            if info.get("off"):
                lines.append(f"• <b>{dlbl}:</b> يوم أوف / لا يوجد دوام")
                continue
            slots = info.get("slots") if isinstance(info.get("slots"), list) else []
            if not slots:
                continue
            has_any_slot = True
            lines.append(f"\n📌 <b>{dlbl}</b>")
            for sl in slots:
                subj = _esc(sl.get("subject") or "")
                t1, t2 = _fmt_hhmm(sl.get("start") or ""), _fmt_hhmm(sl.get("end") or "")
                room = _esc(sl.get("room") or "")
                inst = _esc(sl.get("instructor") or "")
                extra = " · ".join(x for x in (room, inst) if x)
                lines.append(f"  ├ <b>{subj}</b> ({t1} - {t2})" + (f"\n  │   {extra}" if extra else ""))

        if not has_any_slot and not img_obj:
            lines.append("\nلم تتم إضافة جدول أسبوعي لشعبتك بعد.")

        self._reply(chat_id, msg_id, "\n".join(lines), [[{"text": "🔙 الرئيسية", "callback_data": "nav:menu"}]])
        if img_obj and img_obj.get("b64"):
            try:
                img_mime = str(img_obj.get("mime") or "image/png").lower()
                ext = {"image/jpeg": "jpg", "image/jpg": "jpg", "image/webp": "webp"}.get(img_mime, "png")
                self._send_photo(
                    chat_id, f"weekly_schedule.{ext}", _b64.b64decode(img_obj["b64"]),
                    f"🗓️ صورة الجدول الأسبوعي — {_esc(dname)}" + (f" · {_esc(sname)}" if sname else ""),
                    mime_type=("image/jpeg" if ext == "jpg" else f"image/{ext}"),
                )
            except Exception:
                pass

    def _handle_bot_panel(self, chat_id: str, msg_id: int, p, args: list[str],
                          prev_state_data: dict[str, Any]) -> None:
        role = self._bot_role_for_chat(chat_id, p)
        if not role:
            self._reply(chat_id, msg_id, "🚫 هذا القسم متاح للمطور وأدمنية البوت فقط.")
            return
        act = args[0] if args else "menu"
        can_bc = role in ("developer", "admin")
        is_dev = role == "developer"

        if act == "menu":
            rows = self._bot_subscriber_rows()
            admins = self._bot_admins_list()
            role_lbl = "المطور الرئيسي" if is_dev else ("أدمن البوت" if role == "admin" else "مشرف البوت")
            text = (
                f"🤖 <b>لوحة إدارة البوت — VAI System</b>\n"
                f"🔑 الصلاحية: <b>{role_lbl}</b>\n\n"
                f"👥 إجمالي المشتركين الحقيقيين: <b>{len(rows)}</b>\n"
                f"🎓 الطلاب المرتبطون: <b>{sum(1 for r in rows if r['category']=='student')}</b>\n"
                f"👮 الأدمنية والمشرفون: <b>{len(admins)}</b>"
                f"{_DEV_CREDIT_TG}"
            )
            btns: list[list[dict[str, str]]] = [
                [{"text": "📈 إحصائيات البوت", "callback_data": "bot:stats"},
                 {"text": "👥 قائمة المشتركين", "callback_data": "bot:subs:0"}],
            ]
            if can_bc:
                btns.append([{"text": "📣 إذاعة رسالة للمشتركين", "callback_data": "bot:bc"}])
            if is_dev:
                btns.append([{"text": "👮 إدارة الأدمنية والمشرفين", "callback_data": "bot:admins"}])
            if p is not None:
                btns.append([{"text": "🔙 القائمة الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, text, btns)
            return

        if act == "stats":
            rows = self._bot_subscriber_rows()
            now = datetime.now()
            active_24h = sum(1 for r in rows if r["last_seen"] and (now - r["last_seen"]).total_seconds() <= 86400)
            active_7d = sum(1 for r in rows if r["last_seen"] and (now - r["last_seen"]).total_seconds() <= 7 * 86400)
            n_stu = sum(1 for r in rows if r["category"] == "student")
            n_staff = sum(1 for r in rows if r["category"] == "staff")
            n_dev = sum(1 for r in rows if r["category"] == "dev")
            n_un = sum(1 for r in rows if r["category"] == "unlinked")
            admins = self._bot_admins_list()
            text = (
                "📈 <b>إحصائيات مستخدمي البوت الحقيقية</b>\n\n"
                f"👥 إجمالي المشتركين: <b>{len(rows)}</b>\n"
                f"🎓 طلاب مرتبطون بحساب: <b>{n_stu}</b>\n"
                f"👨‍🏫 أساتذة وإدارات كليات: <b>{n_staff}</b>\n"
                f"👑 حساب المطور: <b>{n_dev}</b>\n"
                f"🌐 زوار ضغطوا Start فقط: <b>{n_un}</b>\n\n"
                f"⚡ نشط آخر 24 ساعة: <b>{active_24h}</b>\n"
                f"🗓️ نشط آخر 7 أيام: <b>{active_7d}</b>\n"
                f"👮 الأدمنية والمشرفون المعيّنون: <b>{len(admins)}</b>"
            )
            self._reply(chat_id, msg_id, text, [
                [{"text": "👥 عرض المشتركين", "callback_data": "bot:subs:0"},
                 {"text": "🔄 تحديث", "callback_data": "bot:stats"}],
                [{"text": "🔙 لوحة البوت", "callback_data": "bot:menu"}],
            ])
            return

        if act == "subs":
            page = int(args[1]) if len(args) > 1 and args[1].isdigit() else 0
            per = 10
            rows = self._bot_subscriber_rows()
            total = len(rows)
            pages = max(1, (total + per - 1) // per)
            page = max(0, min(page, pages - 1))
            chunk = rows[page * per:(page + 1) * per]
            cat_lbl = {"dev": "👑 مطور", "student": "🎓 طالب", "staff": "👨‍🏫 إدارة/أستاذ", "unlinked": "🌐 زائر"}
            lines = [f"👥 <b>المشتركون في البوت ({total}) — صفحة {page + 1}/{pages}</b>\n"]
            if not chunk:
                lines.append("لا يوجد مشتركون مسجّلون بعد.")
            for idx, r in enumerate(chunk, start=page * per + 1):
                un = f"@{_esc(r['username'])}" if r["username"] else "بدون يوزر"
                dt = fmt_datetime(r["last_seen"]) if r["last_seen"] else "—"
                lines.append(f"{idx}. <b>{_esc(r['name'])}</b> ({un})\n    {cat_lbl.get(r['category'], '')} · ID: <code>{r['chat_id']}</code> · {dt}")
            nav: list[dict[str, str]] = []
            if page > 0:
                nav.append({"text": "◀ السابق", "callback_data": f"bot:subs:{page - 1}"})
            if page + 1 < pages:
                nav.append({"text": "التالي ▶", "callback_data": f"bot:subs:{page + 1}"})
            btns = ([nav] if nav else []) + [[{"text": "🔙 لوحة البوت", "callback_data": "bot:menu"}]]
            self._reply(chat_id, msg_id, "\n".join(lines), btns)
            return

        if act == "bc":
            if not can_bc:
                self._reply(chat_id, msg_id, "🚫 الإذاعة متاحة للمطور وأدمن البوت فقط.")
                return
            rows = self._bot_subscriber_rows()
            n_all = len(rows)
            n_stu = sum(1 for r in rows if r["category"] == "student")
            n_staff = sum(1 for r in rows if r["category"] in ("staff", "dev"))
            self._reply(
                chat_id, msg_id,
                "📣 <b>قسم الإذاعة للمشتركين</b>\n\nاختر الفئة التي تريد إرسال الرسالة لها:",
                [
                    [{"text": f"📣 جميع المشتركين ({n_all})", "callback_data": "bot:bc_to:all"}],
                    [{"text": f"🎓 الطلاب فقط ({n_stu})", "callback_data": "bot:bc_to:students"}],
                    [{"text": f"👨‍🏫 الأساتذة والإدارة ({n_staff})", "callback_data": "bot:bc_to:staff"}],
                    [{"text": "🔙 لوحة البوت", "callback_data": "bot:menu"}],
                ],
            )
            return

        if act == "bc_to":
            if not can_bc:
                self._reply(chat_id, msg_id, "🚫 غير مصرح.")
                return
            target = args[1] if len(args) > 1 and args[1] in ("all", "students", "staff") else "all"
            self._set_state(chat_id, "bot_bc_msg", {"target": target})
            self._reply(
                chat_id, msg_id,
                "✍️ <b>أرسل الآن نص رسالة الإذاعة:</b>\n"
                "(ستظهر لك معاينة وتأكيد قبل الإرسال الفعلي)",
                [[{"text": "❌ إلغاء", "callback_data": "bot:menu"}]],
            )
            return

        if act == "bc_send":
            if not can_bc:
                self._reply(chat_id, msg_id, "🚫 غير مصرح.")
                return
            msg_text = str(prev_state_data.get("text") or "").strip()
            target = str(prev_state_data.get("target") or "all")
            if not msg_text:
                self._reply(chat_id, msg_id, "⚠️ لا توجد رسالة إذاعة جاهزة. ابدأ من قسم الإذاعة.",
                            [[{"text": "📣 الإذاعة", "callback_data": "bot:bc"}]])
                return
            cids = self._bot_target_chats(target)
            sent = failed = 0
            safe_bc = _esc(msg_text)
            for tcid in cids:
                res = self._send(tcid, safe_bc)
                if res.get("ok"):
                    sent += 1
                else:
                    failed += 1
            if p is not None:
                with self._app.db.session() as s:
                    self.audit(s, "telegram.broadcast", principal=p, details={"target": target, "sent": sent, "failed": failed})
            self._reply(
                chat_id, msg_id,
                "✅ <b>تم إرسال الإذاعة بنجاح!</b>\n\n"
                f"📨 تم الوصول إلى: <b>{sent}</b>\n"
                f"⚠️ فشل الإرسال (محظور/مغلق): <b>{failed}</b>",
                [[{"text": "📣 إذاعة جديدة", "callback_data": "bot:bc"},
                  {"text": "🔙 لوحة البوت", "callback_data": "bot:menu"}]],
            )
            return

        if act == "admins":
            if not is_dev:
                self._reply(chat_id, msg_id, "🚫 إدارة الأدمنية والمشرفين متاحة للمطور الرئيسي فقط.")
                return
            admins = self._bot_admins_list()
            lines = ["👮 <b>أدمنية ومشرفو البوت</b>\n"]
            btns = []
            if not admins:
                lines.append("لا يوجد أدمنية أو مشرفون مضافون بعد.")
            for a in admins:
                rl = "أدمن (إذاعة + إحصائيات)" if a.get("role") == "admin" else "مشرف (إحصائيات + مشتركين)"
                nm = _esc(a.get("name") or a.get("chat_id") or "")
                cid_a = str(a.get("chat_id") or "")
                lines.append(f"• <b>{nm}</b> (<code>{cid_a}</code>)\n   {rl}")
                btns.append([{"text": f"🗑 إزالة {nm}", "callback_data": f"bot:adm_del:{cid_a}"}])
            btns.append([
                {"text": "➕ إضافة أدمن", "callback_data": "bot:adm_add:admin"},
                {"text": "➕ إضافة مشرف", "callback_data": "bot:adm_add:supervisor"},
            ])
            btns.append([{"text": "🔙 لوحة البوت", "callback_data": "bot:menu"}])
            self._reply(chat_id, msg_id, "\n".join(lines), btns)
            return

        if act == "adm_add":
            if not is_dev:
                self._reply(chat_id, msg_id, "🚫 للمطور فقط.")
                return
            new_role = "admin" if (len(args) > 1 and args[1] == "admin") else "supervisor"
            rl = "أدمن" if new_role == "admin" else "مشرف"
            self._set_state(chat_id, "bot_adm_add", {"role": new_role})
            self._reply(
                chat_id, msg_id,
                f"➕ <b>إضافة {rl} جديد في البوت</b>\n\n"
                "أرسل الآن <b>معرّف تيليجرام (Chat ID)</b> للشخص، أو <b>@username</b> الخاص به (يجب أن يكون قد ضغط Start بالبوت مسبقاً):",
                [[{"text": "❌ إلغاء", "callback_data": "bot:admins"}]],
            )
            return

        if act == "adm_del":
            if not is_dev:
                self._reply(chat_id, msg_id, "🚫 للمطور فقط.")
                return
            del_cid = args[1] if len(args) > 1 else ""
            admins = [a for a in self._bot_admins_list() if str(a.get("chat_id") or "") != del_cid]
            self._save_bot_admins(admins)
            self._handle_bot_panel(chat_id, msg_id, p, ["admins"], {})
            return

    def _handle_bot_broadcast_preview(self, chat_id: str, state_data: dict[str, Any], text: str) -> None:
        target = str(state_data.get("target") or "all")
        t_lbl = {"all": "جميع المشتركين", "students": "الطلاب فقط", "staff": "الأساتذة والإدارة"}.get(target, "جميع المشتركين")
        count = len(self._bot_target_chats(target))
        self._set_state(chat_id, "", {"target": target, "text": text})
        self._send(
            chat_id,
            f"📣 <b>معاينة رسالة الإذاعة قبل الإرسال</b>\n"
            f"🎯 الفئة: <b>{t_lbl}</b> (<b>{count}</b> مستلم)\n"
            f"━━━━━━━━━━━━\n{_esc(text)}\n━━━━━━━━━━━━\n"
            "هل تريد إرسال هذه الرسالة الآن؟",
            [[{"text": f"✅ تأكيد وإرسال ({count})", "callback_data": "bot:bc_send"}],
             [{"text": "❌ إلغاء", "callback_data": "bot:menu"}]],
        )

    # ---- Platform Console (Developer -> Isolated College Accounts) -----
    def _handle_platform(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "overview"

        if act == "overview":
            ov = self._app.platform.developer_overview()
            t = ov["totals"]
            text = (
                "📊 <b>إحصائيات المنصة الشاملة — VAI</b>\n\n"
                f"🏫 الحسابات / الكليات: <b>{t['colleges']}</b> (المفعّلة: {t.get('active_colleges', t['colleges'])})\n"
                f"🏢 الأقسام والشعب: <b>{t['departments']}</b> / <b>{t['sections']}</b>\n"
                f"🎓 الطلبة: <b>{t['students']}</b> | 👥 المستخدمون: <b>{t['users']}</b>\n"
                f"📅 المحاضرات: <b>{t['lectures']}</b> | ✅ سجلات الحضور: <b>{t['attendance']}</b>\n"
                f"📄 الملفات (PDF): <b>{t['materials']}</b>"
            )
            self._reply(chat_id, msg_id, text, [
                [{"text": "🏫 الحسابات والكليات", "callback_data": "plat:cols"},
                 {"text": "➕ إنشاء حساب", "callback_data": "plat:add_col"}],
                [{"text": "🔄 تحديث", "callback_data": "plat:overview"},
                 {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
            ])
            return

        if act == "cols":
            cols = self._app.platform.list_colleges()
            btns = [[{"text": f"{'🟢' if c['is_active'] else '🔴'} {c['name']} ({c['students']} طالب)",
                      "callback_data": f"plat:col:{c['id']}"}] for c in cols[:15]]
            btns.append([
                {"text": "➕ إنشاء حساب جديد", "callback_data": "plat:add_col"},
                {"text": "🏠 الرئيسية", "callback_data": "nav:menu"},
            ])
            self._reply(chat_id, msg_id, f"🏫 <b>الحسابات والكليات ({len(cols)})</b>\nاختر حساباً لعرض أقسامه ومستخدميه وطلبته:", btns)
            return

        if act == "col_toggle" and len(args) >= 2:
            cid = int(args[1])
            det = self._app.platform.college_details(cid)
            self._app.platform.set_college_active(cid, not det["college"]["is_active"])
            act = "col"

        if act == "col_excel" and len(args) >= 2:
            cid = int(args[1])
            det = self._app.platform.college_details(cid)
            banner, sheets = self._app.platform.build_college_excel_sheets(det)
            with tempfile.TemporaryDirectory() as td:
                fname = safe_xlsx_filename(f"بيانات_{det['college']['name']}")
                out = export_full_workbook(sheets, Path(td) / fname, university_name=banner)
                self._send_document(chat_id, fname, out.read_bytes(), f"📥 <b>ملف Excel الشامل — {_esc(det['college']['name'])}</b>")
            return

        if act == "col_del" and len(args) >= 2:
            cid = int(args[1])
            det = self._app.platform.college_details(cid)
            cname = _esc(det["college"]["name"])
            self._reply(
                chat_id, msg_id,
                f"⚠️ <b>تأكيد حذف الحساب</b>\n\nهل أنت متأكد من حذف <b>{cname}</b> وجميع أقسامها وطلبتها نهائياً؟",
                [[{"text": "🗑️ نعم، احذف نهائياً", "callback_data": f"plat:col_del_ok:{cid}"},
                  {"text": "❌ إلغاء", "callback_data": f"plat:col:{cid}"}]],
            )
            return

        if act == "col_del_ok" and len(args) >= 2:
            cid = int(args[1])
            self._app.platform.delete_college(cid)
            cols = self._app.platform.list_colleges()
            btns = [[{"text": f"{'🟢' if c['is_active'] else '🔴'} {c['name']} ({c['students']} طالب)",
                      "callback_data": f"plat:col:{c['id']}"}] for c in cols[:15]]
            btns.append([{"text": "➕ إنشاء حساب جديد", "callback_data": "plat:add_col"},
                         {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, f"✅ تم حذف الحساب بنجاح.\n\n🏫 <b>الحسابات والكليات ({len(cols)})</b>", btns)
            return

        if act == "col" and len(args) >= 2:
            cid = int(args[1])
            det = self._app.platform.college_details(cid)
            c = det["college"]
            cnt = det["counts"]
            st_lbl = "🟢 مفعّل" if c["is_active"] else "🔴 موقوف"
            uni_line = f"🏛️ الجامعة: {_esc(c['university_name'])}\n" if c.get("university_name") else ""
            text = (
                f"🏫 <b>{_esc(c['name'])}</b> ({st_lbl})\n"
                f"{uni_line}"
                f"👤 المسؤول: {_esc(c.get('admin_name') or '—')} (<code>@{_esc(c.get('admin_username') or '—')}</code>)\n\n"
                f"🏢 الأقسام: <b>{cnt['departments']}</b> | الشعب: <b>{cnt['sections']}</b>\n"
                f"👥 الكوادر والحسابات: <b>{cnt['users']}</b> | 🎓 الطلبة: <b>{cnt['students']}</b>\n"
                f"📅 المحاضرات: <b>{cnt['lectures']}</b> | 📄 الملازم: <b>{cnt['materials']}</b>"
            )
            tog_lbl = "⏸️ إيقاف الحساب" if c["is_active"] else "▶️ تفعيل الحساب"
            self._reply(chat_id, msg_id, text, [
                [{"text": f"👥 الحسابات ({cnt['users']})", "callback_data": f"plat:col_users:{cid}"},
                 {"text": f"🏛️ الأقسام ({cnt['departments']})", "callback_data": f"plat:col_depts:{cid}"}],
                [{"text": f"🎓 الطلبة ({cnt['students']})", "callback_data": f"plat:col_students:{cid}"},
                 {"text": f"📅 المحاضرات ({cnt['lectures']})", "callback_data": f"plat:col_lecs:{cid}"}],
                [{"text": "📥 تصدير Excel", "callback_data": f"plat:col_excel:{cid}"},
                 {"text": tog_lbl, "callback_data": f"plat:col_toggle:{cid}"}],
                [{"text": "🗑️ حذف الحساب", "callback_data": f"plat:col_del:{cid}"}],
                [{"text": "🔙 الحسابات والكليات", "callback_data": "plat:cols"},
                 {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
            ])
            return

        if act in ("col_users", "col_depts", "col_students", "col_lecs") and len(args) >= 2:
            cid = int(args[1])
            det = self._app.platform.college_details(cid)
            cname = _esc(det["college"]["name"])
            if act == "col_users":
                items = det["users"]
                lines = [f"👥 <b>كوادر وحسابات {cname} ({len(items)})</b>\n"]
                for u in items[:20]:
                    lines.append(f"{'🟢' if u['is_active'] else '🔴'} <b>{_esc(u['name'])}</b> (<code>@{_esc(u['username'])}</code>) — {_esc(u['role'])}")
                if not items:
                    lines.append("لا توجد حسابات مسجلة.")
            elif act == "col_depts":
                items = det["departments"]
                lines = [f"🏛️ <b>أقسام وشعب {cname} ({len(items)})</b>\n"]
                for d in items[:15]:
                    secs_str = "، ".join(f"{s['name']} ({s['students']})" for s in d["sections"][:6]) or "لا توجد شعب"
                    lines.append(f"• <b>{_esc(d['name'])}</b> — {d['student_count']} طالب\n  الشعب: {_esc(secs_str)}")
                if not items:
                    lines.append("لا توجد أقسام مسجلة.")
            elif act == "col_students":
                items = det["students"]
                lines = [f"🎓 <b>طلبة {cname} ({len(items)})</b>\n"]
                for st in items[:25]:
                    lines.append(f"• <b>{_esc(st['full_name'])}</b> (<code>{_esc(st['student_number'])}</code>) — {_esc(st['department'])} / {_esc(st['section'])}")
                if len(items) > 25:
                    lines.append(f"\n… و<b>{len(items) - 25}</b> طالب آخر.")
                if not items:
                    lines.append("لا يوجد طلبة مسجلون.")
            else:
                items = det["lectures"]
                lines = [f"📅 <b>آخر محاضرات {cname} ({len(items)})</b>\n"]
                for l in items[:15]:
                    lines.append(f"• <b>{_esc(l['subject'])}</b> ({_esc(l['section'])}) — {_esc(l['date'])} | حضور: {l['attended']} | {_esc(l['status'])}")
                if not items:
                    lines.append("لا توجد محاضرات بعد.")
            self._reply(chat_id, msg_id, "\n".join(lines), [
                [{"text": "🔙 تفاصيل الحساب", "callback_data": f"plat:col:{cid}"},
                 {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
            ])
            return

        if act == "add_col":
            self._set_state(chat_id, "plat_col_aname", {})
            self._reply(chat_id, msg_id, "🏫 <b>إنشاء حساب جديد</b>\n\n1️⃣ أرسل <b>الاسم الكامل للمسؤول</b> (يمكنه تسمية كليته من داخل الحساب):")
            return

    # ---- Dashboard & Master --------------------------------------------
    def _render_dashboard(self, chat_id: str, msg_id: int, p) -> None:
        if p.is_platform_developer:
            self._handle_platform(chat_id, msg_id, p, ["overview"])
            return
        ov = self._app.dashboard.overview()
        k = ov["kpis"]
        rate = float(k.get("attendance_rate") or 0.0)
        today_lecs = ov.get("today_lectures") or []
        lines = [
            "📊 <b>لوحة التحكم — VAI</b>\n",
            f"🎓 إجمالي الطلاب: <b>{k['total_students']}</b>",
            f"📅 محاضرات اليوم: <b>{len(today_lecs)}</b> (جارية الآن: <b>{k['active_lectures']}</b>)",
            f"📈 نسبة الحضور العامة: <b>{rate:.1f}%</b>",
        ]
        if today_lecs:
            lines.append("\n<b>محاضرات اليوم:</b>")
            for l in today_lecs[:6]:
                st_ico = "🟢" if l["status"] == "active" else ("⚪" if l["status"] == "scheduled" else "🔴")
                lines.append(f"{st_ico} {_esc(l['subject'])} — {_esc(l['section'])} ({l['attended']}/{l['enrolled']})")
        self._reply(chat_id, msg_id, "\n".join(lines), [
            [{"text": "⚡ محاضرة سريعة", "callback_data": "quick:start"},
             {"text": "📅 المحاضرات", "callback_data": "lec:list:0"}],
            [{"text": "🔄 تحديث", "callback_data": "nav:dashboard"},
             {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
        ])

    def _render_master(self, chat_id: str, msg_id: int, p) -> None:
        m = self._app.dashboard.master_overview()
        k = m["kpis"]
        lines = [
            "👁️ <b>متابعة المشرف الرئيسي الشاملة</b>\n",
            f"🏛️ الأقسام: <b>{k['departments']}</b> | 🏫 الشعب: <b>{k['sections']}</b>",
            f"👥 الحسابات: <b>{k['accounts']}</b> | 🎓 الطلاب: <b>{k['students']}</b>",
            f"📅 المحاضرات: <b>{k['lectures']}</b> | 📈 نسبة الحضور: <b>{float(k['attendance_rate']):.1f}%</b>",
        ]
        depts = m.get("departments") or []
        if depts:
            lines.append("\n<b>ملخص الأقسام:</b>")
            for d in depts[:8]:
                lines.append(
                    f"• {_esc(d['name'])}: {d['section_count']} شعب، {d['student_count']} طالب، حضور {float(d['attendance_rate']):.1f}%"
                )
        self._reply(chat_id, msg_id, "\n".join(lines), [
            [{"text": "🔄 تحديث", "callback_data": "nav:master"},
             {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
        ])

    # ---- Quick Start Lecture -------------------------------------------
    def _handle_quick(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        if not args or args[0] == "start":
            subjects = self._app.subjects.list_subjects()
            if not subjects:
                self._reply(chat_id, msg_id, "⚠️ لا توجد مواد دراسية مضافة بعد.",
                            [[{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]])
                return
            btns = [[{"text": f"📚 {s['code']} — {s['name']}", "callback_data": f"quick:subj:{s['id']}"}]
                    for s in subjects[:12]]
            btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, "⚡ <b>بدء محاضرة سريعة</b>\n\n1️⃣ اختر المادة الدراسية:", btns)
            return

        if args[0] == "subj" and len(args) >= 2:
            subj_id = int(args[1])
            sections = self._app.sections.list_sections()
            if not sections:
                self._reply(chat_id, msg_id, "⚠️ لا توجد شعب دراسية مضافة بعد.",
                            [[{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]])
                return
            btns = [[{"text": f"🏫 {sec['name']} ({sec['department'] or 'عام'}) — {sec['students']} طالب",
                      "callback_data": f"quick:sec:{subj_id}:{sec['id']}"}]
                    for sec in sections[:12]]
            btns.append([{"text": "🔙 رجوع", "callback_data": "quick:start"}])
            self._reply(chat_id, msg_id, "2️⃣ اختر الشعبة:", btns)
            return

        if args[0] == "sec" and len(args) >= 3:
            subj_id, sec_id = int(args[1]), int(args[2])
            self._reply(chat_id, msg_id, "3️⃣ اختر توقيت تسجيل الحضور:", [
                [{"text": "🟢 بداية المحاضرة", "callback_data": f"quick:go:{subj_id}:{sec_id}:start"},
                 {"text": "🔵 نهاية المحاضرة", "callback_data": f"quick:go:{subj_id}:{sec_id}:end"}],
                [{"text": "🔙 رجوع", "callback_data": f"quick:subj:{subj_id}"}],
            ])
            return

        if args[0] == "go" and len(args) >= 4:
            subj_id, sec_id, timing = int(args[1]), int(args[2]), args[3]
            lec = self._app.lectures.quick_start({
                "subject_id": subj_id,
                "section_id": sec_id,
                "attendance_timing": timing,
            })
            self._render_lecture_detail(chat_id, msg_id, p, lec["id"], banner="⚡ <b>تم بدء المحاضرة مباشرة!</b>\n\n")

    # ---- Lectures & Attendance -----------------------------------------
    def _handle_lectures(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        action = args[0] if args else "list"
        if action == "list":
            page = int(args[1]) if len(args) > 1 else 0
            lecs = self._app.lectures.list_lectures()
            per_page = 8
            chunk = lecs[page * per_page:(page + 1) * per_page]
            btns: list[list[dict[str, str]]] = []
            for l in chunk:
                ico = "🟢" if l["status"] == "active" else ("⚪" if l["status"] == "scheduled" else "🔴")
                btns.append([{
                    "text": f"{ico} {l['subject']} | {l['section']} ({l['attended']}/{l['enrolled']})",
                    "callback_data": f"lec:view:{l['id']}",
                }])
            nav_row: list[dict[str, str]] = []
            if page > 0:
                nav_row.append({"text": "◀️ السابق", "callback_data": f"lec:list:{page - 1}"})
            if (page + 1) * per_page < len(lecs):
                nav_row.append({"text": "التالي ▶️", "callback_data": f"lec:list:{page + 1}"})
            if nav_row:
                btns.append(nav_row)
            btns.append([{"text": "⚡ محاضرة سريعة", "callback_data": "quick:start"},
                         {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, f"📅 <b>المحاضرات ({len(lecs)})</b>\nاختر محاضرة للتحكم بها:", btns)
            return

        if len(args) < 2:
            return
        lid = int(args[1])

        if action == "view":
            self._render_lecture_detail(chat_id, msg_id, p, lid)
        elif action == "start":
            self._app.lectures.start_session(lid)
            self._render_lecture_detail(chat_id, msg_id, p, lid, banner="▶️ <b>تم بدء المحاضرة!</b>\n\n")
        elif action == "close":
            self._app.lectures.close_session(lid)
            self._render_lecture_detail(
                chat_id, msg_id, p, lid,
                banner="⏹️ <b>تم إنهاء المحاضرة وإرسال ملف Excel تلقائياً!</b>\n\n",
            )
        elif action == "excel":
            rep = self._app.reports.lecture_report(lid)
            lec = self._app.lectures.get(lid)
            cfg = self.ctx.settings.get_all()
            uni = f"{cfg.get('university_name') or 'VAI'} — {cfg.get('college_name')}" if cfg.get("college_name") else str(cfg.get("university_name") or "VAI")
            with tempfile.TemporaryDirectory() as td:
                fname = safe_xlsx_filename(f"حضور_{lec['subject']}_{lec['section']}_{lec['date']}")
                out = export_report_to_excel(rep, Path(td) / fname, university_name=uni)
                self._send_document(chat_id, fname, out.read_bytes(),
                                    f"📥 ملف حضور محاضرة <b>{_esc(lec['subject'])}</b> — {_esc(lec['section'])}")
        elif action == "del":
            self._app.lectures.delete_lecture(lid)
            self._handle_lectures(chat_id, msg_id, p, ["list", "0"])

    def _render_lecture_detail(self, chat_id: str, msg_id: int, p, lid: int, *, banner: str = "") -> None:
        l = self._app.lectures.get(lid)
        status_ar = {"active": "🟢 جارية الآن", "scheduled": "⚪ مجدولة", "closed": "🔴 مغلقة"}.get(l["status"], l["status"])
        text = (
            f"{banner}📅 <b>تفاصيل المحاضرة #{lid}</b>\n"
            f"📚 المادة: <b>{_esc(l['subject_code'])} — {_esc(l['subject'])}</b>\n"
            f"🏫 الشعبة: <b>{_esc(l['section'])}</b>\n"
            f"👨‍🏫 الأستاذ: {_esc(l['instructor'] or '—')}\n"
            f"📆 التاريخ: {fmt_date(l['date'])} | 🕒 {fmt_time(l['start_time'])} - {fmt_time(l['end_time'])}\n"
            f"📌 الحالة: {status_ar}\n"
            f"👥 الحضور: <b>{l['attended']} / {l['enrolled']}</b>"
        )
        btns: list[list[dict[str, str]]] = []
        if l["status"] == "scheduled" and p.has(P.RECORD_ATTENDANCE):
            btns.append([{"text": "▶️ بدء المحاضرة", "callback_data": f"lec:start:{lid}"}])
        if l["status"] == "active" and p.has(P.RECORD_ATTENDANCE):
            btns.append([{"text": "✅ تسجيل الحضور (قائمة الطلاب)", "callback_data": f"att:roster:{lid}:0"}])
            btns.append([{"text": "⏹️ إنهاء المحاضرة وإرسال Excel", "callback_data": f"lec:close:{lid}"}])
        elif l["status"] == "closed" and p.has(P.RECORD_ATTENDANCE):
            btns.append([{"text": "✅ تعديل / عرض الحضور", "callback_data": f"att:roster:{lid}:0"}])
        btns.append([{"text": "📥 إرسال ملف Excel", "callback_data": f"lec:excel:{lid}"}])
        if p.has_any(P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES):
            btns.append([{"text": "🗑️ حذف المحاضرة", "callback_data": f"lec:del:{lid}"}])
        btns.append([{"text": "🔙 المحاضرات", "callback_data": "lec:list:0"},
                     {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
        self._reply(chat_id, msg_id, text, btns)

    def _handle_attendance(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        if not args:
            return
        act = args[0]
        if act == "roster" and len(args) >= 2:
            lid = int(args[1])
            page = int(args[2]) if len(args) > 2 else 0
            self._render_roster(chat_id, msg_id, lid, page)
        elif act == "mark" and len(args) >= 5:
            lid, sid, status, page = int(args[1]), int(args[2]), args[3], int(args[4])
            self._app.attendance.mark_student(lid, sid, status)
            self._render_roster(chat_id, msg_id, lid, page)
        elif act == "scan" and len(args) >= 2:
            lid = int(args[1])
            self._set_state(chat_id, "att_scan", {"lecture_id": lid})
            self._reply(chat_id, msg_id,
                        f"📷 أرسل الآن <b>كود الطالب</b> أو نص <b>QR</b> لتسجيل حضوره في المحاضرة #{lid}:",
                        [[{"text": "🔙 رجوع للقائمة", "callback_data": f"att:roster:{lid}:0"}]])

    def _render_roster(self, chat_id: str, msg_id: int, lid: int, page: int) -> None:
        roster = self._app.attendance.roster(lid)
        rows = roster["students"]
        per_page = 8
        chunk = rows[page * per_page:(page + 1) * per_page]
        next_map = {"unmarked": "present", "present": "late", "late": "absent", "absent": "excused", "excused": "present"}
        ico_map = {"present": "✅", "late": "⏰", "absent": "❌", "excused": "📝", "unmarked": "⬜"}

        btns: list[list[dict[str, str]]] = []
        for st in chunk:
            cur = st["status"] or "unmarked"
            nxt = next_map.get(cur, "present")
            btns.append([{
                "text": f"{ico_map.get(cur, '⬜')} {st['full_name']} ({st['student_number']})",
                "callback_data": f"att:mark:{lid}:{st['student_id']}:{nxt}:{page}",
            }])
        nav: list[dict[str, str]] = []
        if page > 0:
            nav.append({"text": "◀️ السابق", "callback_data": f"att:roster:{lid}:{page - 1}"})
        if (page + 1) * per_page < len(rows):
            nav.append({"text": "التالي ▶️", "callback_data": f"att:roster:{lid}:{page + 1}"})
        if nav:
            btns.append(nav)
        btns.append([{"text": "🔎 تسجيل بالكود / QR", "callback_data": f"att:scan:{lid}"}])
        btns.append([{"text": "⏹️ إنهاء وإرسال Excel", "callback_data": f"lec:close:{lid}"},
                     {"text": "🔙 المحاضرة", "callback_data": f"lec:view:{lid}"}])

        c = roster["counts"]
        text = (
            f"✅ <b>تسجيل حضور المحاضرة #{lid}</b>\n"
            f"اضغط على اسم الطالب لتبديل حالته (✅ حاضر → ⏰ متأخر → ❌ غائب → 📝 مجاز):\n\n"
            f"✅ {c['present']} | ⏰ {c['late']} | ❌ {c['absent']} | 📝 {c['excused']} | ⬜ {c['unmarked']}"
        )
        self._reply(chat_id, msg_id, text, btns)

    # ---- Departments & Sections ----------------------------------------
    def _handle_departments(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "list"
        if act == "list":
            depts = self._app.sections.list_departments()
            btns = [[{"text": f"🏛️ {d['name']} ({d['sections']} شعب، {d['students']} طالب)",
                      "callback_data": f"dept:view:{d['id']}"}] for d in depts[:15]]
            if p.has(P.MANAGE_SECTIONS):
                btns.append([{"text": "➕ إضافة قسم جديد", "callback_data": "dept:add"}])
            btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, f"🏛️ <b>الأقسام العلمية ({len(depts)})</b>:", btns)
        elif act == "view" and len(args) >= 2:
            did = int(args[1])
            secs = self._app.sections.list_sections(department_id=did)
            btns = [[{"text": f"🏫 {s['name']} ({s.get('stage') or '—'}) — {s['students']} طالب",
                      "callback_data": f"sec:view:{s['id']}"}] for s in secs[:15]]
            if p.has(P.MANAGE_SECTIONS):
                btns.append([{"text": "➕ إضافة شعبة", "callback_data": f"sec:add:{did}"}])
            btns.append([{"text": "📄 الملفات والملازم للقسم", "callback_data": f"mat:dept:{did}"}])
            btns.append([{"text": "🔙 الأقسام", "callback_data": "dept:list"},
                         {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, f"🏫 <b>شعب القسم ({len(secs)})</b>:", btns)
        elif act == "add":
            self._set_state(chat_id, "add_dept", {})
            self._reply(chat_id, msg_id, "🏛️ أرسل اسم <b>القسم الجديد</b>:",
                        [[{"text": "إلغاء", "callback_data": "dept:list"}]])

    # ---- Materials & PDF Handouts --------------------------------------
    def _handle_materials(self, chat_id: str, msg_id: int, p, args: list[str],
                          prev_state_data: dict[str, Any] | None = None) -> None:
        act = args[0] if args else "menu"
        can_upload = p.role != "Student" and p.has_any(
            P.MANAGE_SECTIONS, P.MANAGE_SUBJECTS, P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE
        )
        if act == "menu":
            if p.role == "Student":
                mats = self._app.materials.list_materials()
                self._render_materials_list(chat_id, msg_id, p, mats, dept_id=None, can_upload=False)
                return
            depts = self._app.sections.list_departments()
            btns = [[{"text": f"📄 {d['name']}", "callback_data": f"mat:dept:{d['id']}"}] for d in depts[:15]]
            btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, "📄 <b>الملفات والملازم الدراسية</b>\nاختر القسم لاستعراض أو رفع ملفات PDF:", btns)
            return

        if act == "dept" and len(args) >= 2:
            did = int(args[1])
            mats = self._app.materials.list_materials(department_id=did)
            self._render_materials_list(chat_id, msg_id, p, mats, dept_id=did, can_upload=can_upload)
            return

        if act == "up" and len(args) >= 2:
            did = int(args[1])
            self._set_state(chat_id, "mat_title", {"department_id": did})
            self._reply(
                chat_id, msg_id,
                "📤 <b>رفع ملف PDF / ملزمة للقسم</b>\n\n"
                "1️⃣ أرسل <b>عنوان الملف</b> (مثال: محاضرة 1 - مقدمة):",
                [[{"text": "⏭️ تخطي العنوان", "callback_data": f"mat:skip_title:{did}"}],
                 [{"text": "إلغاء", "callback_data": f"mat:dept:{did}"}]],
            )
            return

        if act == "skip_title" and len(args) >= 2:
            did = int(args[1])
            self._set_state(chat_id, "mat_desc", {"department_id": did, "title": ""})
            self._reply(
                chat_id, msg_id,
                "2️⃣ أرسل <b>وصف الملف</b> (ملاحظات للطلبة حول الملزمة):",
                [[{"text": "⏭️ تخطي الوصف", "callback_data": f"mat:skip_desc:{did}"}],
                 [{"text": "إلغاء", "callback_data": f"mat:dept:{did}"}]],
            )
            return

        if act == "skip_desc" and len(args) >= 2:
            did = int(args[1])
            title = str((prev_state_data or {}).get("title") or "")
            self._set_state(chat_id, "mat_upload", {"department_id": did, "title": title, "description": ""})
            self._reply(
                chat_id, msg_id,
                "3️⃣ أرسل الآن <b>ملف الـ PDF</b> هنا في المحادثة:",
                [[{"text": "إلغاء", "callback_data": f"mat:dept:{did}"}]],
            )
            return

        if act == "dl" and len(args) >= 2:
            mid = int(args[1])
            fname, mime, raw = self._app.materials.download_material(mid)
            mats = [m for m in self._app.materials.list_materials() if m["id"] == mid]
            cap = f"📄 <b>{_esc(mats[0]['title'] if mats else fname)}</b>"
            if mats and mats[0].get("description"):
                cap += f"\n📝 {_esc(mats[0]['description'])}"
            self._send_document(chat_id, fname, raw, cap, mime_type=mime)
            return

        if act == "del" and len(args) >= 2:
            mid = int(args[1])
            did = int(args[2]) if len(args) >= 3 else 0
            self._app.materials.delete_material(mid)
            if did:
                mats = self._app.materials.list_materials(department_id=did)
                self._render_materials_list(chat_id, msg_id, p, mats, dept_id=did, can_upload=can_upload)
            else:
                self._handle_materials(chat_id, msg_id, p, ["menu"])

    def _render_materials_list(self, chat_id: str, msg_id: int, p, mats: list[dict],
                               *, dept_id: int | None, can_upload: bool) -> None:
        btns: list[list[dict[str, str]]] = []
        lines = [f"📄 <b>الملفات والملازم ({len(mats)})</b>"]
        for m in mats[:15]:
            sz = f"{m['file_size'] / 1024:.0f} KB" if m["file_size"] < 1024 * 1024 else f"{m['file_size'] / (1024*1024):.1f} MB"
            row = [{"text": f"📥 {m['title']} ({sz})", "callback_data": f"mat:dl:{m['id']}"}]
            if dept_id and (p.has_any(P.MANAGE_SECTIONS, P.MANAGE_LECTURES) or m.get("uploaded_by") == p.user_id):
                row.append({"text": "🗑️", "callback_data": f"mat:del:{m['id']}:{dept_id}"})
            btns.append(row)
            if m.get("description"):
                lines.append(f"• <b>{_esc(m['title'])}</b>: {_esc(m['description'])}")
        if can_upload and dept_id:
            btns.append([{"text": "➕ رفع ملف PDF جديد", "callback_data": f"mat:up:{dept_id}"}])
        if p.role != "Student":
            btns.append([{"text": "🔙 الأقسام", "callback_data": "mat:menu"},
                         {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
        else:
            btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
        lines.append("\nاضغط على أي ملف لتحميله مباشرة:" if mats else "\nلا توجد ملفات مرفوعة في هذا القسم بعد.")
        self._reply(chat_id, msg_id, "\n".join(lines), btns)

    def _handle_document_upload(self, chat_id: str, p, state: str, state_data: dict[str, Any],
                                document: dict[str, Any], caption: str) -> None:
        if state not in ("mat_upload", "mat_title", "mat_desc") or not state_data.get("department_id"):
            self._send(
                chat_id,
                "💡 لرفع ملف PDF لقسم محدد، افتح <b>📄 الملفات والملازم</b> ثم اختر القسم واضغط <b>➕ رفع ملف PDF جديد</b>.",
                [[{"text": "📄 الملفات والملازم", "callback_data": "mat:menu"}]],
            )
            return
        did = int(state_data["department_id"])
        file_id = str(document.get("file_id") or "")
        fname = clean(document.get("file_name")) or "material.pdf"
        mime = clean(document.get("mime_type")) or "application/pdf"
        title = clean(state_data.get("title")) or caption or Path(fname).stem
        desc = clean(state_data.get("description")) or (caption if state_data.get("title") else "")
        raw = self._download_tg_file(file_id)
        mat = self._app.materials.upload_material(did, title, fname, raw, mime_type=mime, description=desc)
        self._set_state(chat_id, "", {})
        desc_line = f"\n📝 الوصف: {_esc(mat['description'])}" if mat.get("description") else ""
        self._send(
            chat_id,
            f"✅ <b>تم رفع الملف بنجاح!</b>\n"
            f"📄 العنوان: <b>{_esc(mat['title'])}</b>{desc_line}\n"
            f"🏛️ القسم: {_esc(mat['department'])}",
            [[{"text": "📄 عرض ملفات القسم", "callback_data": f"mat:dept:{did}"}],
             [{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]],
        )

    def _handle_sections(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else ""
        if act == "view" and len(args) >= 2:
            sid = int(args[1])
            students = self._app.students.list_students(section_id=sid)
            lines = [f"🏫 <b>طلاب الشعبة ({len(students)})</b>\n"]
            for st in students[:20]:
                lines.append(f"• {_esc(st['full_name'])} — <code>{_esc(st['student_number'])}</code>")
            if len(students) > 20:
                lines.append(f"... و {len(students) - 20} طالب آخر.")
            btns = []
            if p.has(P.MANAGE_STUDENTS):
                btns.append([{"text": "➕ إضافة طالب لهذه الشعبة", "callback_data": f"stu:add_sec:{sid}"}])
            btns.append([{"text": "🔙 الأقسام", "callback_data": "dept:list"},
                         {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, "\n".join(lines), btns)
        elif act == "add" and len(args) >= 2:
            did = int(args[1])
            self._set_state(chat_id, "add_sec_name", {"department_id": did})
            self._reply(chat_id, msg_id, "🏫 أرسل اسم <b>الشعبة الجديدة</b>:",
                        [[{"text": "إلغاء", "callback_data": f"dept:view:{did}"}]])

    # ---- Students ------------------------------------------------------
    def _handle_students(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "menu"
        if act == "menu":
            btns = [
                [{"text": "🔎 بحث عن طالب", "callback_data": "stu:search"}],
            ]
            if p.has(P.MANAGE_STUDENTS):
                btns.append([{"text": "➕ إضافة طالب جديد", "callback_data": "stu:add"}])
            btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, "🎓 <b>إدارة الطلاب</b>\nاختر إجراءً:", btns)
        elif act == "search":
            self._set_state(chat_id, "stu_search", {})
            self._reply(chat_id, msg_id, "🔎 أرسل <b>اسم الطالب</b> أو <b>كود الطالب</b> للبحث:",
                        [[{"text": "إلغاء", "callback_data": "stu:menu"}]])
        elif act == "add":
            secs = self._app.sections.list_sections()
            btns = [[{"text": f"🏫 {s['name']} ({s['department'] or 'عام'})",
                      "callback_data": f"stu:add_sec:{s['id']}"}] for s in secs[:12]]
            btns.append([{"text": "🔙 رجوع", "callback_data": "stu:menu"}])
            self._reply(chat_id, msg_id, "1️⃣ اختر شعبة الطالب الجديد:", btns)
        elif act == "add_sec" and len(args) >= 2:
            sid = int(args[1])
            self._set_state(chat_id, "add_stu_name", {"section_id": sid})
            self._reply(chat_id, msg_id, "2️⃣ أرسل <b>الاسم الكامل للطالب</b>:",
                        [[{"text": "إلغاء", "callback_data": "stu:menu"}]])
        elif act == "view" and len(args) >= 2:
            st_id = int(args[1])
            prof = self._app.students.profile(st_id)
            st = prof["student"]
            ov = prof["stats"]
            rate_val = ov.get("rate") or 0.0
            text = (
                f"🎓 <b>ملف الطالب</b>\n"
                f"👤 الاسم: <b>{_esc(st['full_name'])}</b>\n"
                f"🆔 الكود: <code>{_esc(st['student_number'])}</code>\n"
                f"🏫 الشعبة: {_esc(st['section'])} | المرحلة: {_esc(st.get('stage') or '—')}\n"
                f"📊 نسبة الحضور: <b>{rate_val:.1f}%</b> ({ov.get('attended', 0)}/{ov.get('expected', 0)})"
            )
            btns = []
            if p.has(P.MANAGE_SECTIONS) or p.has(P.MANAGE_STUDENTS):
                btns.append([{"text": "🔄 نقل لشعبة أخرى", "callback_data": f"stu:xfer:{st_id}"}])
            btns.append([{"text": "🔙 الطلاب", "callback_data": "stu:menu"},
                         {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, text, btns)
        elif act == "xfer" and len(args) >= 2:
            st_id = int(args[1])
            secs = self._app.sections.list_sections()
            btns = [[{"text": f"➡️ {s['name']} ({s['department'] or 'عام'})",
                      "callback_data": f"stu:xfer_go:{st_id}:{s['id']}"}] for s in secs[:12]]
            btns.append([{"text": "🔙 رجوع", "callback_data": f"stu:view:{st_id}"}])
            self._reply(chat_id, msg_id, "🔄 اختر الشعبة الجديدة لنقل الطالب إليها:", btns)
        elif act == "xfer_go" and len(args) >= 3:
            st_id, sec_id = int(args[1]), int(args[2])
            self._app.sections.transfer_students(sec_id, student_ids=[st_id])
            self._handle_students(chat_id, msg_id, p, ["view", str(st_id)])

    def _render_student_search(self, chat_id: str, msg_id: int, p, query: str) -> None:
        rows = self._app.students.list_students(search=query)
        if not rows:
            self._reply(chat_id, msg_id, f"❌ لم يتم العثور على طلاب مطابقين لـ: <code>{_esc(query)}</code>",
                        [[{"text": "🔎 بحث جديد", "callback_data": "stu:search"},
                          {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]])
            return
        btns = [[{"text": f"🎓 {r['full_name']} ({r['student_number']}) — {r['section']}",
                  "callback_data": f"stu:view:{r['id']}"}] for r in rows[:10]]
        btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
        self._reply(chat_id, msg_id, f"🔎 <b>نتائج البحث ({len(rows)}):</b>", btns)

    # ---- Subjects ------------------------------------------------------
    def _handle_subjects(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "list"
        if act == "list":
            subjs = self._app.subjects.list_subjects()
            lines = [f"📚 <b>المواد الدراسية ({len(subjs)})</b>\n"]
            for s in subjs[:20]:
                lines.append(f"• <code>{_esc(s['code'])}</code> — <b>{_esc(s['name'])}</b> ({_esc(s['instructor'] or '—')})")
            btns = []
            if p.has(P.MANAGE_SUBJECTS):
                btns.append([{"text": "➕ إضافة مادة جديدة", "callback_data": "subj:add"}])
            btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
            self._reply(chat_id, msg_id, "\n".join(lines), btns)
        elif act == "add":
            self._set_state(chat_id, "add_subj_code", {})
            self._reply(chat_id, msg_id, "📚 أرسل <b>رمز المادة</b> (مثال: <code>CS101</code>):",
                        [[{"text": "إلغاء", "callback_data": "subj:list"}]])

    # ---- Reports & Excel -----------------------------------------------
    def _handle_reports(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "menu"
        if act == "menu":
            btns = [
                [{"text": "📅 التقرير اليومي", "callback_data": "rep:gen:daily"},
                 {"text": "🗓️ التقرير الشهري", "callback_data": "rep:gen:monthly"}],
                [{"text": "🏫 تقرير الشعب", "callback_data": "rep:gen:section"},
                 {"text": "📊 نسب الحضور", "callback_data": "rep:gen:percentage"}],
                [{"text": "📥 تصدير ملف Excel الشامل", "callback_data": "rep:workbook"}],
                [{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
            ]
            self._reply(chat_id, msg_id, "📈 <b>التقارير وتصدير Excel</b>\nاختر التقرير المطلوب:", btns)
            return

        if act == "gen" and len(args) >= 2:
            key = args[1]
            today = iraq_now().date()
            d_from = today if key == "daily" else (today - timedelta(days=30))
            rep = self._app.reports.generate(key, date_from=d_from, date_to=today)
            lines = [f"📊 <b>{_esc(rep.title)}</b>\n"]
            summary_items = rep.summary.items() if isinstance(rep.summary, dict) else (rep.summary or [])
            for k_sum, v_sum in summary_items:
                lines.append(f"• {_esc(k_sum)}: <b>{_esc(v_sum)}</b>")
            lines.append(f"\nعدد السجلات: <b>{len(rep.rows)}</b>")
            cfg = self.ctx.settings.get_all()
            uni = f"{cfg.get('university_name') or 'VAI'} — {cfg.get('college_name')}" if cfg.get("college_name") else str(cfg.get("university_name") or "VAI")
            with tempfile.TemporaryDirectory() as td:
                fname = safe_xlsx_filename(f"{rep.title}_{today.isoformat()}")
                out = export_report_to_excel(rep, Path(td) / fname, university_name=uni)
                self._send_document(chat_id, fname, out.read_bytes(), "\n".join(lines))
            return

        if act == "workbook":
            self._app.auth.current_principal().require(P.EXPORT_EXCEL)
            students = self._app.students.list_students()
            subjects = self._app.subjects.list_subjects()
            lectures = self._app.lectures.list_lectures()
            records = self._app.attendance.list_records(limit=50000)
            cfg = self.ctx.settings.get_all()
            uni = f"{cfg.get('university_name') or 'VAI'} — {cfg.get('college_name')}" if cfg.get("college_name") else str(cfg.get("university_name") or "VAI")
            with tempfile.TemporaryDirectory() as td:
                fname = safe_xlsx_filename(f"التقرير_الشامل_{iraq_now().date().isoformat()}")
                out = export_full_workbook([
                    ("الطلبة", ["التسلسل", "الرقم الجامعي", "اسم الطالب", "الشعبة", "المرحلة", "الحالة"],
                     [[idx, s["student_number"], s["full_name"], s["section"], s.get("stage") or "—", ar_entity_status(s["status"])]
                      for idx, s in enumerate(students, start=1)]),
                    ("المواد الدراسية", ["رمز المادة", "اسم المادة", "التدريسي", "عدد الشعب", "عدد المحاضرات"],
                     [[s["code"], s["name"], s["instructor"], s["sections"], s["lectures"]] for s in subjects]),
                    ("المحاضرات", ["التاريخ", "وقت البدء", "وقت الانتهاء", "المادة", "الشعبة", "التدريسي", "الحاضرون", "إجمالي الطلبة", "الحالة"],
                     [[fmt_date(l["date"]), fmt_time(l["start_time"]), fmt_time(l["end_time"]),
                       l["subject"], l["section"], l["instructor"], l["attended"], l["enrolled"], ar_lecture_status(l["status"])]
                      for l in lectures]),
                    ("سجل الحضور", ["التسلسل", "التاريخ", "الوقت", "الرقم الجامعي", "اسم الطالب", "المادة", "الشعبة", "الحضور", "طريقة التسجيل"],
                     [[idx, fmt_date(r["date"]), fmt_time(r["time"]), r["student_number"], r["student"],
                       f"{r['subject_code']} — {r['subject']}", r["section"],
                       ar_attendance_status(r["status"]), ar_method(r["method"])]
                      for idx, r in enumerate(records, start=1)]),
                ], Path(td) / fname, university_name=uni)
                self._send_document(chat_id, fname, out.read_bytes(), "📥 <b>ملف Excel الشامل لنظام VAI</b>")

    # ---- Accounts & Settings -------------------------------------------
    def _handle_accounts(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "list"
        if act == "toggle" and len(args) >= 3:
            uid, active = int(args[1]), args[2] == "1"
            self._app.users.set_active(uid, active)
        users = [u for u in self._app.users.list_users() if u.get("role") != "Student"]
        btns: list[list[dict[str, str]]] = []
        for u in users[:12]:
            ico = "🟢" if u["is_active"] else "🔴"
            nxt = "0" if u["is_active"] else "1"
            btns.append([{
                "text": f"{ico} {u['name']} (@{u['username']}) — {u['role']}",
                "callback_data": f"acc:toggle:{u['id']}:{nxt}",
            }])
        btns.append([{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}])
        self._reply(chat_id, msg_id, f"👥 <b>حسابات النظام ({len(users)})</b>\nاضغط على الحساب لتفعيله أو تعطيله:", btns)

    def _handle_settings(self, chat_id: str, msg_id: int, p, args: list[str]) -> None:
        act = args[0] if args else "menu"
        if act == "college_name":
            self._set_state(chat_id, "set_college_name", {})
            self._reply(
                chat_id, msg_id,
                "✏️ <b>تسمية / تعديل اسم الكلية</b>\n\nأرسل الآن <b>اسم الكلية</b> ليظهر على بطاقات الطلبة والتقارير:",
                [[{"text": "إلغاء", "callback_data": "set:menu"}]],
            )
            return
        if act == "university_name":
            self._set_state(chat_id, "set_university_name", {})
            self._reply(
                chat_id, msg_id,
                "🏛️ <b>تعديل اسم الجامعة (اختياري)</b>\n\nأرسل <b>اسم الجامعة</b>، أو أرسل <code>-</code> لمسحه:",
                [[{"text": "إلغاء", "callback_data": "set:menu"}]],
            )
            return
        if act == "toggle" and len(args) >= 2:
            key = args[1]
            if key in ("auto_mark_absent", "telegram_auto_send_excel"):
                cur = bool(self.ctx.settings.value(key))
                self.ctx.settings.update({key: not cur})
        s = self.ctx.settings.get_all()
        abs_ico = "✅" if s.get("auto_mark_absent") else "❌"
        tg_ico = "✅" if s.get("telegram_auto_send_excel") else "❌"
        col_lbl = _esc(s.get("college_name") or "غير محددة")
        uni_lbl = _esc(s.get("university_name") or "غير محددة")
        text = (
            f"⚙️ <b>إعدادات النظام</b>\n"
            f"🏫 الكلية: <b>{col_lbl}</b>\n"
            f"🏛️ الجامعة: {uni_lbl}\n"
            f"⏱️ حد التأخير: <b>{s.get('late_threshold_minutes')} دقيقة</b>\n"
            f"📌 الغياب التلقائي عند الإغلاق: {abs_ico}\n"
            f"📤 إرسال Excel تلقائياً عبر تليجرام: {tg_ico}"
            f"{_DEV_CREDIT_TG}"
        )
        btns = [
            [{"text": "✏️ تعديل اسم الكلية", "callback_data": "set:college_name"},
             {"text": "🏛️ تعديل اسم الجامعة", "callback_data": "set:university_name"}],
            [{"text": f"{abs_ico} تبديل الغياب التلقائي", "callback_data": "set:toggle:auto_mark_absent"}],
            [{"text": f"{tg_ico} تبديل الإرسال التلقائي لـ Excel", "callback_data": "set:toggle:telegram_auto_send_excel"}],
            [{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}],
        ]
        self._reply(chat_id, msg_id, text, btns)

    # ---- Text State Flows ----------------------------------------------
    def _handle_text_state(self, chat_id: str, p, state: str, state_data: dict[str, Any], text: str) -> None:
        if state == "bot_bc_msg":
            if self._bot_role_for_chat(chat_id, p) in ("developer", "admin"):
                self._handle_bot_broadcast_preview(chat_id, state_data, text)
            return

        if state == "bot_adm_add":
            self._set_state(chat_id, "", {})
            if self._bot_role_for_chat(chat_id, p) != "developer":
                self._send(chat_id, "🚫 للمطور فقط.")
                return
            q_val = text.strip().lstrip("@")
            target_row = None
            rows = self._bot_subscriber_rows()
            for r in rows:
                if r["chat_id"] == q_val or (r["username"] and r["username"].lower() == q_val.lower()):
                    target_row = r
                    break
            new_cid = target_row["chat_id"] if target_row else (q_val if q_val.lstrip("-").isdigit() else "")
            if not new_cid:
                self._send(chat_id, "⚠️ لم يتم العثور على هذا المستخدم. أرسل Chat ID رقمي أو @username لمشترك ضغط Start في البوت.",
                           [[{"text": "🔙 الأدمنية والمشرفون", "callback_data": "bot:admins"}]])
                return
            new_role = "admin" if state_data.get("role") == "admin" else "supervisor"
            new_name = (target_row["name"] if target_row else new_cid)
            new_un = (target_row["username"] if target_row else "")
            admins = [a for a in self._bot_admins_list() if str(a.get("chat_id") or "") != new_cid]
            admins.append({"chat_id": new_cid, "role": new_role, "name": new_name, "username": new_un})
            self._save_bot_admins(admins)
            rl = "أدمن" if new_role == "admin" else "مشرف"
            self._send(new_cid, f"🎉 <b>تمت ترقيتك إلى {rl} في بوت VAI System!</b>\nأرسل /start لفتح لوحة الإدارة.",
                       [[{"text": "🤖 فتح لوحة البوت", "callback_data": "bot:menu"}]])
            self._send(chat_id, f"✅ تمت إضافة <b>{_esc(new_name)}</b> (<code>{new_cid}</code>) كـ <b>{rl}</b> بنجاح.",
                       [[{"text": "👮 إدارة الأدمنية والمشرفين", "callback_data": "bot:admins"}]])
            return

        if state == "stu_search":
            self._set_state(chat_id, "", {})
            self._render_student_search(chat_id, 0, p, text)
            return

        if state == "att_scan":
            lid = int(state_data["lecture_id"])
            res = self._app.attendance.record_by_qr(lid, text)
            icon = "✅" if res.ok else "⚠️"
            self._send(
                chat_id,
                f"{icon} {_esc(res.message)}\nأرسل كوداً آخر أو اضغط للعودة:",
                [[{"text": "🔙 قائمة الحضور", "callback_data": f"att:roster:{lid}:0"}]],
            )
            return

        if state == "add_dept":
            self._set_state(chat_id, "", {})
            d = self._app.sections.create_department(text)
            self._send(chat_id, f"✅ تم إضافة القسم <b>{_esc(d['name'])}</b>.",
                       [[{"text": "🏛️ الأقسام", "callback_data": "dept:list"}]])
            return

        if state == "add_sec_name":
            did = int(state_data["department_id"])
            depts = {d["id"]: d["name"] for d in self._app.sections.list_departments()}
            self._set_state(chat_id, "", {})
            self._app.sections.save_section(None, text, depts.get(did, ""), [])
            self._send(chat_id, f"✅ تم إضافة الشعبة <b>{_esc(text)}</b>.",
                       [[{"text": "🏫 عرض القسم", "callback_data": f"dept:view:{did}"}]])
            return

        if state == "add_stu_name":
            self._set_state(chat_id, "add_stu_code", {"section_id": state_data["section_id"], "name": text})
            self._send(chat_id, "3️⃣ أرسل <b>كود الطالب (Student Code)</b>:")
            return

        if state == "add_stu_code":
            self._set_state(chat_id, "", {})
            sid = self._app.students.save_student(None, {
                "full_name": state_data["name"],
                "student_number": text,
                "section_id": state_data["section_id"],
                "status": "active",
            })
            self._send(chat_id, f"✅ تم إضافة الطالب <b>{_esc(state_data['name'])}</b> بنجاح!",
                       [[{"text": "🎓 عرض ملف الطالب", "callback_data": f"stu:view:{sid}"}]])
            return

        if state == "add_subj_code":
            self._set_state(chat_id, "add_subj_name", {"code": text})
            self._send(chat_id, "📚 الآن أرسل <b>اسم المادة</b>:")
            return

        if state == "add_subj_name":
            self._set_state(chat_id, "", {})
            self._app.subjects.save_subject(None, state_data["code"], text, p.name)
            self._send(chat_id, f"✅ تم إضافة المادة <b>{_esc(state_data['code'])} — {_esc(text)}</b>.",
                       [[{"text": "📚 المواد الدراسية", "callback_data": "subj:list"}]])
            return

        if state == "mat_title":
            did = int(state_data["department_id"])
            self._set_state(chat_id, "mat_desc", {"department_id": did, "title": text})
            self._send(
                chat_id,
                "2️⃣ أرسل <b>وصف الملف</b> (ملاحظات للطلبة حول الملزمة):",
                [[{"text": "⏭️ تخطي الوصف", "callback_data": f"mat:skip_desc:{did}"}],
                 [{"text": "إلغاء", "callback_data": f"mat:dept:{did}"}]],
            )
            return

        if state == "mat_desc":
            did = int(state_data["department_id"])
            self._set_state(chat_id, "mat_upload", {
                "department_id": did,
                "title": state_data.get("title", ""),
                "description": text,
            })
            self._send(
                chat_id,
                "3️⃣ أرسل الآن <b>ملف الـ PDF</b> هنا في المحادثة:",
                [[{"text": "إلغاء", "callback_data": f"mat:dept:{did}"}]],
            )
            return

        if state == "set_college_name":
            self._set_state(chat_id, "", {})
            self.ctx.settings.update({"college_name": text})
            self._send(
                chat_id,
                f"✅ تم حفظ اسم الكلية بنجاح: <b>{_esc(text)}</b>",
                [[{"text": "⚙️ الإعدادات", "callback_data": "set:menu"},
                  {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]],
            )
            return

        if state == "set_university_name":
            self._set_state(chat_id, "", {})
            val = "" if text.strip() == "-" else text
            self.ctx.settings.update({"university_name": val})
            msg = f"✅ تم حفظ اسم الجامعة: <b>{_esc(val)}</b>" if val else "✅ تم مسح اسم الجامعة."
            self._send(
                chat_id, msg,
                [[{"text": "⚙️ الإعدادات", "callback_data": "set:menu"},
                  {"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]],
            )
            return

        if state == "plat_col_aname":
            self._set_state(chat_id, "plat_col_auser", {**state_data, "admin_name": text})
            self._send(chat_id, "2️⃣ أرسل <b>اسم المستخدم (Username)</b> للحساب:")
            return

        if state == "plat_col_auser":
            self._set_state(chat_id, "plat_col_apass", {**state_data, "admin_username": text})
            self._send(chat_id, "3️⃣ أرسل <b>كلمة المرور</b> (8 أحرف على الأقل تشمل حروفاً وأرقاماً):")
            return

        if state == "plat_col_apass":
            self._set_state(chat_id, "", {})
            res = self._app.platform.create_college(
                "",
                admin_name=state_data["admin_name"],
                admin_username=state_data["admin_username"],
                admin_password=text,
            )
            self._send(
                chat_id,
                f"✅ تم إنشاء الحساب بنجاح!\n"
                f"🏫 الاسم: <b>{_esc(res['name'])}</b>\n"
                f"👤 اسم المستخدم: <code>{_esc(res.get('admin_username') or '')}</code>",
                [[{"text": "🏫 عرض التفاصيل", "callback_data": f"plat:col:{res['id']}"}],
                 [{"text": "🏠 الرئيسية", "callback_data": "nav:menu"}]],
            )
            return
