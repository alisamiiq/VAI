"""PWA Web Push (RFC 8291 aes128gcm + RFC 8292 VAPID) & In-App Notification Service."""
from __future__ import annotations

import base64
import hashlib
import html
import json
import logging
import os
import struct
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import TYPE_CHECKING, Any
from urllib.parse import urlparse

from sqlalchemy import func, or_, select

from app.core.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P, Principal
from app.models import (
    Attendance, AttendanceStatus, College, Department, Lecture, Notification,
    NotificationRead, PushSubscription, Role, Section, Setting, Student, TelegramLink, User,
)
from app.services import scope
from app.services.base import BaseService, clean
from app.utils.formatting import fmt_date, fmt_time, iraq_now

if TYPE_CHECKING:
    from app.services.container import ServiceContainer

try:
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.hkdf import HKDF

    _HAS_CRYPTO = True
except Exception:  # pragma: no cover
    _HAS_CRYPTO = False

_log = logging.getLogger("vai.push")
_VAPID_PUB_KEY = "vapid_public_key"
_VAPID_PRIV_KEY = "vapid_private_key"
_DEFAULT_VAPID_SUBJECT = "mailto:admin@vaisystem.vercel.app"
_SEND_PERMS = (P.MANAGE_SETTINGS, P.MANAGE_STUDENTS, P.MANAGE_SECTIONS, P.MANAGE_LECTURES)


def _b64u_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _b64u_decode(val: str) -> bytes:
    s = val.strip().replace("+", "-").replace("/", "_")
    pad = "=" * ((4 - len(s) % 4) % 4)
    return base64.urlsafe_b64decode(s + pad)


def generate_vapid_keypair() -> tuple[str, str]:
    """Generate a P-256 VAPID keypair returning (public_b64u_65B, private_b64u_32B)."""
    if not _HAS_CRYPTO:
        raise RuntimeError("cryptography package is required for Web Push.")
    priv = ec.generate_private_key(ec.SECP256R1())
    pub_bytes = priv.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint
    )
    priv_bytes = priv.private_numbers().private_value.to_bytes(32, "big")
    return _b64u_encode(pub_bytes), _b64u_encode(priv_bytes)


def _load_vapid_private_key(raw_key: str):
    raw_key = raw_key.strip()
    if "BEGIN" in raw_key:
        return serialization.load_pem_private_key(raw_key.encode("utf-8"), password=None)
    priv_int = int.from_bytes(_b64u_decode(raw_key), "big")
    return ec.derive_private_key(priv_int, ec.SECP256R1())


def encrypt_webpush_payload(
    plaintext: bytes,
    p256dh_b64: str,
    auth_b64: str,
    *,
    salt: bytes | None = None,
    as_private_key=None,
    record_size: int = 4096,
) -> bytes:
    """Encrypt a Web Push payload per RFC 8291 / RFC 8188 (Content-Encoding: aes128gcm)."""
    if not _HAS_CRYPTO:
        raise RuntimeError("cryptography package is required for Web Push.")
    ua_pub_bytes = _b64u_decode(p256dh_b64)
    auth_secret = _b64u_decode(auth_b64)
    if len(ua_pub_bytes) != 65 or ua_pub_bytes[0] != 4:
        raise ValueError("Invalid p256dh key.")
    if len(auth_secret) != 16:
        raise ValueError("Invalid auth secret.")

    ua_pub = ec.EllipticCurvePublicKey.from_encoded_point(ec.SECP256R1(), ua_pub_bytes)
    as_priv = as_private_key or ec.generate_private_key(ec.SECP256R1())
    as_pub_bytes = as_priv.public_key().public_bytes(
        serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint
    )
    salt_bytes = salt if salt is not None else os.urandom(16)

    ecdh_secret = as_priv.exchange(ec.ECDH(), ua_pub)
    key_info = b"WebPush: info\x00" + ua_pub_bytes + as_pub_bytes
    ikm = HKDF(algorithm=hashes.SHA256(), length=32, salt=auth_secret, info=key_info).derive(ecdh_secret)
    cek = HKDF(
        algorithm=hashes.SHA256(), length=16, salt=salt_bytes, info=b"Content-Encoding: aes128gcm\x00"
    ).derive(ikm)
    nonce = HKDF(
        algorithm=hashes.SHA256(), length=12, salt=salt_bytes, info=b"Content-Encoding: nonce\x00"
    ).derive(ikm)

    ciphertext = AESGCM(cek).encrypt(nonce, plaintext + b"\x02", None)
    header = salt_bytes + struct.pack("!IB", record_size, len(as_pub_bytes)) + as_pub_bytes
    return header + ciphertext


def build_vapid_auth_header(
    endpoint: str,
    private_key_raw: str,
    public_key_b64: str,
    *,
    subject: str = _DEFAULT_VAPID_SUBJECT,
    ttl_seconds: int = 12 * 3600,
) -> str:
    """Build RFC 8292 VAPID Authorization header (ES256 JWT)."""
    parsed = urlparse(endpoint)
    aud = f"{parsed.scheme}://{parsed.netloc}"
    hdr = _b64u_encode(json.dumps({"typ": "JWT", "alg": "ES256"}, separators=(",", ":")).encode("ascii"))
    pay = _b64u_encode(
        json.dumps({"aud": aud, "exp": int(time.time()) + ttl_seconds, "sub": subject}, separators=(",", ":")).encode("ascii")
    )
    signing_input = f"{hdr}.{pay}".encode("ascii")
    priv = _load_vapid_private_key(private_key_raw)
    der_sig = priv.sign(signing_input, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der_sig)
    sig_b64 = _b64u_encode(r.to_bytes(32, "big") + s.to_bytes(32, "big"))
    return f"vapid t={hdr}.{pay}.{sig_b64}, k={public_key_b64}"


def _is_valid_push_endpoint(endpoint: str) -> bool:
    import ipaddress
    try:
        u = urlparse(endpoint)
        if u.scheme != "https" or not u.hostname:
            return False
        host = u.hostname.strip().lower()
        if "." not in host or host in ("localhost",) or host.endswith(".local") or host.endswith(".internal"):
            return False
        try:
            ip = ipaddress.ip_address(host)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        except ValueError:
            pass
        return True
    except Exception:
        return False


def _fmt_dt(dt: datetime | None) -> str:
    if dt is None:
        return ""
    return dt.strftime("%Y-%m-%d %H:%M")


class NotificationService(BaseService):
    """Manages VAPID keys, Web Push device subscriptions, In-App notifications, and broadcast dispatch."""

    def __init__(self, ctx, container: "ServiceContainer") -> None:
        super().__init__(ctx)
        self._app = container

    # ---- VAPID Key Management ------------------------------------------
    def _ensure_vapid_keys(self) -> tuple[str, str]:
        env_pub = clean(os.environ.get("VAPID_PUBLIC_KEY"))
        env_priv = clean(os.environ.get("VAPID_PRIVATE_KEY"))
        if env_pub and env_priv:
            return env_pub, env_priv

        with self.db.session() as s:
            r_pub = s.get(Setting, _VAPID_PUB_KEY)
            r_priv = s.get(Setting, _VAPID_PRIV_KEY)
            if r_pub is not None and r_priv is not None:
                try:
                    pub = str(json.loads(r_pub.value) or "")
                    priv = str(json.loads(r_priv.value) or "")
                    if pub and priv:
                        return pub, priv
                except Exception:
                    pass
            if not _HAS_CRYPTO:
                return "", ""
            pub, priv = generate_vapid_keypair()
            if r_pub is None:
                s.add(Setting(key=_VAPID_PUB_KEY, value=json.dumps(pub)))
            else:
                r_pub.value = json.dumps(pub)
            if r_priv is None:
                s.add(Setting(key=_VAPID_PRIV_KEY, value=json.dumps(priv)))
            else:
                r_priv.value = json.dumps(priv)
            return pub, priv

    def public_config(self) -> dict[str, Any]:
        """Return VAPID public key for the authenticated browser client."""
        self.ctx.auth.current_principal()
        pub, _ = self._ensure_vapid_keys()
        return {"supported": bool(_HAS_CRYPTO and pub), "public_key": pub}

    # ---- Subscription Management ---------------------------------------
    def subscribe(self, data: dict[str, Any], *, user_agent: str = "") -> dict[str, Any]:
        p = self.ctx.auth.current_principal()
        endpoint = clean(data.get("endpoint"))
        keys = data.get("keys") if isinstance(data.get("keys"), dict) else {}
        p256dh = clean(keys.get("p256dh") or data.get("p256dh"))
        auth = clean(keys.get("auth") or data.get("auth"))
        if not endpoint or not _is_valid_push_endpoint(endpoint):
            raise ValidationError("Invalid push subscription endpoint.", field="endpoint")
        if not p256dh or not auth:
            raise ValidationError("Missing push encryption keys.", field="keys")
        try:
            if len(_b64u_decode(p256dh)) != 65 or len(_b64u_decode(auth)) != 16:
                raise ValidationError("Malformed push encryption keys.", field="keys")
        except ValidationError:
            raise
        except Exception:
            raise ValidationError("Malformed push encryption keys.", field="keys") from None

        ep_hash = hashlib.sha256(endpoint.encode("utf-8")).hexdigest()
        now_dt = iraq_now().replace(microsecond=0)
        with self.db.session() as s:
            col_id = p.college_id
            dept_id: int | None = None
            sec_id: int | None = None
            stu_id: int | None = None
            if p.role == "Student":
                st = scope.own_student(s, p)
                if st is not None:
                    stu_id = st.id
                    dept_id = st.department_id or (st.section.department_id if st.section else None)
                    sec_id = st.section_id
                    if col_id is None and st.department is not None:
                        col_id = st.department.college_id
                    if col_id is None and st.section is not None and st.section.department is not None:
                        col_id = st.section.department.college_id

            sub = s.scalar(select(PushSubscription).where(PushSubscription.endpoint_hash == ep_hash))
            if sub is None:
                sub = PushSubscription(
                    user_id=p.user_id,
                    college_id=col_id,
                    department_id=dept_id,
                    section_id=sec_id,
                    student_id=stu_id,
                    role_name=p.role,
                    endpoint_hash=ep_hash,
                    endpoint=endpoint,
                    p256dh=p256dh,
                    auth=auth,
                    user_agent=clean(user_agent)[:250],
                    last_used_at=now_dt,
                )
                s.add(sub)
            else:
                sub.user_id = p.user_id
                sub.college_id = col_id
                sub.department_id = dept_id
                sub.section_id = sec_id
                sub.student_id = stu_id
                sub.role_name = p.role
                sub.endpoint = endpoint
                sub.p256dh = p256dh
                sub.auth = auth
                if user_agent:
                    sub.user_agent = clean(user_agent)[:250]
                sub.last_used_at = now_dt
            s.flush()
            return {"ok": True, "id": sub.id}

    def unsubscribe(self, endpoint: str) -> dict[str, Any]:
        p = self.ctx.auth.current_principal()
        ep = clean(endpoint)
        if not ep:
            return {"ok": True, "removed": 0}
        ep_hash = hashlib.sha256(ep.encode("utf-8")).hexdigest()
        with self.db.session() as s:
            sub = s.scalar(
                select(PushSubscription).where(
                    PushSubscription.endpoint_hash == ep_hash,
                    PushSubscription.user_id == p.user_id,
                )
            )
            if sub is not None:
                s.delete(sub)
                return {"ok": True, "removed": 1}
        return {"ok": True, "removed": 0}

    # ---- Sending & Dispatching -----------------------------------------
    def _can_send(self, p: Principal) -> bool:
        return bool(p.is_platform_developer or (p.role != "Student" and p.has_any(*_SEND_PERMS)))

    def _dispatch_push_list(self, subs: list[tuple[int, str, str, str]], payload: dict[str, Any]) -> tuple[int, int]:
        if not subs or not _HAS_CRYPTO:
            return 0, 0
        pub_b64, priv_raw = self._ensure_vapid_keys()
        if not pub_b64 or not priv_raw:
            return 0, 0
        subject = clean(os.environ.get("VAPID_SUBJECT")) or _DEFAULT_VAPID_SUBJECT
        raw_payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        def _send_one(item: tuple[int, str, str, str]) -> tuple[int, str]:
            sub_id, endpoint, p256dh, auth = item
            try:
                body = encrypt_webpush_payload(raw_payload, p256dh, auth)
                auth_hdr = build_vapid_auth_header(endpoint, priv_raw, pub_b64, subject=subject)
                req = urllib.request.Request(
                    endpoint,
                    data=body,
                    method="POST",
                    headers={
                        "Authorization": auth_hdr,
                        "Content-Encoding": "aes128gcm",
                        "Content-Type": "application/octet-stream",
                        "TTL": "86400",
                        "Urgency": "high" if payload.get("priority") == "urgent" else "normal",
                    },
                )
                with urllib.request.urlopen(req, timeout=6.0) as resp:
                    if 200 <= resp.status < 300:
                        return sub_id, "ok"
                    return sub_id, "fail"
            except urllib.error.HTTPError as exc:
                if exc.code in (404, 410):
                    return sub_id, "gone"
                _log.warning("WebPush HTTP %s for sub %s", exc.code, sub_id)
                return sub_id, "fail"
            except Exception as exc:
                _log.warning("WebPush error for sub %s: %s", sub_id, exc)
                return sub_id, "fail"

        sent = failed = 0
        gone_ids: list[int] = []
        workers = min(12, max(1, len(subs)))
        with ThreadPoolExecutor(max_workers=workers) as pool:
            for sub_id, status in pool.map(_send_one, subs):
                if status == "ok":
                    sent += 1
                else:
                    failed += 1
                    if status == "gone":
                        gone_ids.append(sub_id)
        if gone_ids:
            with self.db.session() as s:
                for row in s.scalars(select(PushSubscription).where(PushSubscription.id.in_(gone_ids))):
                    s.delete(row)
        return sent, failed

    def _dispatch_telegram_mirror(
        self,
        *,
        title: str,
        body: str,
        sender_name: str,
        priority: str,
        target_type: str,
        target_college_id: int | None,
        target_department_id: int | None,
        target_section_id: int | None,
        target_student_id: int | None,
    ) -> int:
        tg = self._app.telegram
        if not tg._root_bot_token():
            return 0
        with self.db.session() as s:
            stu_role_id = s.scalar(select(Role.id).where(Role.name == "Student"))
            if stu_role_id is None:
                return 0
            st_q = select(Student.student_number).outerjoin(Department, Student.department_id == Department.id)
            if target_type == "student" and target_student_id:
                st_q = st_q.where(Student.id == target_student_id)
            elif target_type == "section" and target_section_id:
                st_q = st_q.where(Student.section_id == target_section_id)
            elif target_type == "department" and target_department_id:
                st_q = st_q.where(Student.department_id == target_department_id)
            elif target_type == "college":
                if target_college_id is not None:
                    st_q = st_q.where(Department.college_id == target_college_id)
                else:
                    st_q = st_q.where(Department.college_id.is_(None))
            # target_type == "all": no filter -> all students across platform
            unames = [sn.strip().lower() for sn in s.scalars(st_q) if sn]
            if not unames:
                return 0
            uids = list(s.scalars(
                select(User.id).where(func.lower(User.username).in_(unames), User.role_id == stu_role_id)
            ))
            if not uids:
                return 0
            cids = list(dict.fromkeys(
                str(c) for c in s.scalars(select(TelegramLink.chat_id).where(TelegramLink.user_id.in_(uids))) if c
            ))

        if not cids:
            return 0
        icon = "🚨" if priority == "urgent" else "📢"
        msg = (
            f"{icon} <b>{html.escape(title, quote=False)}</b>\n\n"
            f"{html.escape(body, quote=False)}\n\n"
            f"👤 <i>{html.escape(sender_name, quote=False)}</i>"
        )
        sent = 0
        with tg.run_for_college(None):
            for cid in cids:
                res = tg._send(cid, msg)
                if res.get("ok"):
                    sent += 1
        return sent

    def send_notification(self, data: dict[str, Any]) -> dict[str, Any]:
        """Create a Notification record and dispatch Web Push (+ optional Telegram) to targeted students."""
        p = self.ctx.auth.current_principal()
        if not self._can_send(p):
            raise PermissionDeniedError("You do not have permission to send notifications.")

        title = clean(data.get("title"))
        body = clean(data.get("body"))
        if not title:
            raise ValidationError("أدخل عنوان الإشعار.", field="title")
        if not body:
            raise ValidationError("أدخل نص الإشعار.", field="body")
        if len(title) > 200:
            raise ValidationError("العنوان طويل جداً (الحد الأقصى 200 حرف).", field="title")
        if len(body) > 2000:
            raise ValidationError("نص الإشعار طويل جداً.", field="body")

        priority = "urgent" if clean(data.get("priority")) == "urgent" else "normal"
        also_telegram = bool(data.get("also_telegram"))
        target_type = clean(data.get("target_type")) or ("all" if p.is_platform_developer else "college")
        raw_col = data.get("college_id")
        raw_dept = data.get("department_id")
        raw_sec = data.get("section_id")
        raw_stu = data.get("student_id")

        target_college_id: int | None = None
        target_dept_id: int | None = None
        target_sec_id: int | None = None
        target_stu_id: int | None = None
        target_label = ""

        with self.db.session() as s:
            if p.is_platform_developer:
                if target_type not in ("all", "college"):
                    raise ValidationError("Invalid target scope.", field="target_type")
                if target_type == "all":
                    target_label = "جميع طلاب المنصة"
                else:
                    cid = int(raw_col) if raw_col else 0
                    col = s.get(College, cid)
                    if col is None:
                        raise ValidationError("اختر الكلية المستهدفة.", field="college_id")
                    target_college_id = col.id
                    target_label = f"كلية: {col.name}"
            else:
                if target_type not in ("college", "department", "section", "student"):
                    raise ValidationError("Invalid target scope.", field="target_type")
                target_college_id = p.college_id
                if target_type == "college":
                    _, cname = scope.tenant_institution_names(s, p, self.ctx.settings)
                    target_label = f"جميع طلاب {cname}" if cname else "جميع طلاب الكلية"
                elif target_type == "department":
                    did = int(raw_dept) if raw_dept else 0
                    dept = s.scalar(select(Department).where(Department.id == did, scope.department_filter(s, p)))
                    if dept is None:
                        raise ValidationError("اختر القسم المستهدف.", field="department_id")
                    target_dept_id = dept.id
                    target_label = f"قسم: {dept.name}"
                elif target_type == "section":
                    sid = int(raw_sec) if raw_sec else 0
                    sec = s.scalar(
                        select(Section).join(Department).where(Section.id == sid, scope.department_filter(s, p))
                    )
                    if sec is None:
                        raise ValidationError("اختر الشعبة المستهدفة.", field="section_id")
                    target_dept_id = sec.department_id
                    target_sec_id = sec.id
                    dname = sec.department.name if sec.department else ""
                    target_label = f"{dname} · شعبة {sec.name}" if dname else f"شعبة {sec.name}"
                elif target_type == "student":
                    stid = int(raw_stu) if raw_stu else 0
                    st = s.scalar(select(Student).where(Student.id == stid, scope.student_filter(s, p)))
                    if st is None:
                        raise ValidationError("اختر الطالب المستهدف.", field="student_id")
                    target_dept_id = st.department_id
                    target_sec_id = st.section_id
                    target_stu_id = st.id
                    target_label = f"طالب: {st.full_name} ({st.student_number})"

            # Resolve sender display label
            sender_role = "مطور المنصة" if p.is_platform_developer else ("إدارة الكلية" if p.is_primary else p.role)
            if not p.is_platform_developer:
                _, cname = scope.tenant_institution_names(s, p, self.ctx.settings)
                sender_name = cname or p.name
            else:
                sender_name = p.name

            now_dt = iraq_now().replace(microsecond=0)
            notif = Notification(
                sender_user_id=p.user_id,
                sender_name=sender_name,
                sender_role=sender_role,
                title=title,
                body=body,
                url="/student#notifications",
                priority=priority,
                target_type=target_type,
                target_college_id=target_college_id,
                target_department_id=target_dept_id,
                target_section_id=target_sec_id,
                target_student_id=target_stu_id,
                target_label=target_label,
                created_at=now_dt,
                updated_at=now_dt,
            )
            s.add(notif)
            s.flush()
            notif_id = notif.id

            # Find matching student PushSubscriptions
            sub_q = select(
                PushSubscription.id, PushSubscription.endpoint, PushSubscription.p256dh, PushSubscription.auth
            ).where(PushSubscription.role_name == "Student")
            if target_type == "student" and target_stu_id:
                sub_q = sub_q.where(PushSubscription.student_id == target_stu_id)
            elif target_type == "section" and target_sec_id:
                sub_q = sub_q.where(PushSubscription.section_id == target_sec_id)
            elif target_type == "department" and target_dept_id:
                sub_q = sub_q.where(PushSubscription.department_id == target_dept_id)
            elif target_type == "college":
                if target_college_id is not None:
                    sub_q = sub_q.where(PushSubscription.college_id == target_college_id)
                else:
                    sub_q = sub_q.where(PushSubscription.college_id.is_(None))
            subs = [(int(r[0]), str(r[1]), str(r[2]), str(r[3])) for r in s.execute(sub_q).all()]

            self.audit(
                s,
                "notification.sent",
                principal=p,
                entity_type="notification",
                entity_id=notif_id,
                details={"target_type": target_type, "target_label": target_label, "priority": priority},
            )

        push_payload = {
            "id": notif_id,
            "title": title,
            "body": body,
            "sender": sender_name,
            "priority": priority,
            "url": "/student#notifications",
            "tag": f"vai-notif-{notif_id}",
        }
        push_sent, push_failed = self._dispatch_push_list(subs, push_payload)
        tg_sent = 0
        if also_telegram:
            try:
                tg_sent = self._dispatch_telegram_mirror(
                    title=title,
                    body=body,
                    sender_name=sender_name,
                    priority=priority,
                    target_type=target_type,
                    target_college_id=target_college_id,
                    target_department_id=target_dept_id,
                    target_section_id=target_sec_id,
                    target_student_id=target_stu_id,
                )
            except Exception as exc:
                _log.warning("Telegram mirror failed: %s", exc)

        with self.db.session() as s:
            n_obj = s.get(Notification, notif_id)
            if n_obj is not None:
                n_obj.push_sent = push_sent
                n_obj.push_failed = push_failed
                n_obj.telegram_sent = tg_sent
                res_item = self._serialize_notif(n_obj, read_count=0)
            else:
                res_item = {"id": notif_id}

        return {
            "ok": True,
            "notification": res_item,
            "target_devices": len(subs),
            "push_sent": push_sent,
            "push_failed": push_failed,
            "telegram_sent": tg_sent,
        }

    # ---- Automatic Absence Web Push on Lecture Close -------------------
    def notify_lecture_closed_push(self, lecture_id: int) -> int:
        """Create personal in-app notification + send Web Push to students marked ABSENT."""
        try:
            dispatch_items: list[tuple[list[tuple[int, str, str, str]], dict[str, Any]]] = []
            with self.db.session() as s:
                lec = s.get(Lecture, lecture_id)
                if lec is None or lec.subject is None:
                    return 0
                subj_lbl = f"{lec.subject.code} — {lec.subject.name}"
                inst_user = s.get(User, lec.instructor_user_id) if lec.instructor_user_id else None
                inst_name = (inst_user.name if inst_user else "") or lec.subject.instructor_name or "VAI"
                lec_date = fmt_date(lec.date)
                lec_time = fmt_time(lec.start_time)

                abs_sids = list(s.scalars(
                    select(Attendance.student_id).where(
                        Attendance.lecture_id == lecture_id,
                        Attendance.status == AttendanceStatus.ABSENT,
                    )
                ))
                if not abs_sids:
                    return 0
                students = list(s.scalars(select(Student).where(Student.id.in_(abs_sids))))
                subs_by_sid: dict[int, list[tuple[int, str, str, str]]] = {}
                for row in s.execute(
                    select(
                        PushSubscription.student_id,
                        PushSubscription.id,
                        PushSubscription.endpoint,
                        PushSubscription.p256dh,
                        PushSubscription.auth,
                    ).where(PushSubscription.student_id.in_(abs_sids))
                ).all():
                    if row[0] is not None:
                        subs_by_sid.setdefault(int(row[0]), []).append((int(row[1]), str(row[2]), str(row[3]), str(row[4])))

                now_dt = iraq_now().replace(microsecond=0)
                col_id = lec.subject.college_id
                for st in students:
                    title = f"تنبيه غياب — {lec.subject.name}"
                    body = f"تم تسجيلك غائباً في محاضرة {subj_lbl} بتاريخ {lec_date} ({lec_time}) · التدريسي: {inst_name}"
                    n = Notification(
                        sender_user_id=lec.instructor_user_id,
                        sender_name=inst_name,
                        sender_role="إشعار حضور تلقائي",
                        title=title,
                        body=body,
                        url="/student#attendance",
                        priority="normal",
                        target_type="student",
                        target_college_id=col_id,
                        target_department_id=st.department_id,
                        target_section_id=st.section_id,
                        target_student_id=st.id,
                        target_label=f"طالب: {st.full_name}",
                        created_at=now_dt,
                        updated_at=now_dt,
                    )
                    s.add(n)
                    s.flush()
                    st_subs = subs_by_sid.get(st.id, [])
                    if st_subs:
                        dispatch_items.append((
                            st_subs,
                            {
                                "id": n.id,
                                "title": title,
                                "body": body,
                                "sender": inst_name,
                                "priority": "normal",
                                "url": "/student#attendance",
                                "tag": f"vai-abs-{lecture_id}-{st.id}",
                            },
                        ))

            total_sent = 0
            if dispatch_items:
                with ThreadPoolExecutor(max_workers=8) as pool:
                    futures = [
                        pool.submit(self._dispatch_push_list, st_subs, pl)
                        for st_subs, pl in dispatch_items
                    ]
                    for fut in futures:
                        try:
                            ok_cnt, _ = fut.result(timeout=10.0)
                            total_sent += ok_cnt
                        except Exception:
                            pass
            return total_sent
        except Exception as exc:
            _log.warning("notify_lecture_closed_push(%s) failed: %s", lecture_id, exc)
            return 0

    # ---- Inbox (Student / User) & Sent History (Admin / Dev) -----------
    def inbox(self, *, limit: int = 40) -> dict[str, Any]:
        p = self.ctx.auth.current_principal()
        with self.db.session() as s:
            preds = [Notification.target_type == "all"]
            if p.role == "Student":
                st = scope.own_student(s, p)
                col_id = p.college_id
                if col_id is None and st is not None and st.department is not None:
                    col_id = st.department.college_id
                if col_id is None and st is not None and st.section is not None and st.section.department is not None:
                    col_id = st.section.department.college_id
                if col_id is not None:
                    preds.append((Notification.target_type == "college") & (Notification.target_college_id == col_id))
                else:
                    preds.append((Notification.target_type == "college") & (Notification.target_college_id.is_(None)))
                if st is not None:
                    eff_dept_id = st.department_id or (st.section.department_id if st.section else None)
                    if eff_dept_id:
                        preds.append(
                            (Notification.target_type == "department")
                            & (Notification.target_department_id == eff_dept_id)
                        )
                    if st.section_id:
                        preds.append(
                            (Notification.target_type == "section")
                            & (Notification.target_section_id == st.section_id)
                        )
                    preds.append(
                        (Notification.target_type == "student")
                        & (Notification.target_student_id == st.id)
                    )
            else:
                if p.college_id is not None:
                    preds.append((Notification.target_type == "college") & (Notification.target_college_id == p.college_id))

            rows = list(s.scalars(
                select(Notification).where(or_(*preds)).order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit)
            ))
            nids = [r.id for r in rows]
            read_ids = set(s.scalars(
                select(NotificationRead.notification_id).where(
                    NotificationRead.user_id == p.user_id,
                    NotificationRead.notification_id.in_(nids) if nids else False,
                )
            )) if nids else set()

            my_devices = int(s.scalar(
                select(func.count(PushSubscription.id)).where(PushSubscription.user_id == p.user_id)
            ) or 0)

            items = []
            unread = 0
            for r in rows:
                is_read = r.id in read_ids
                if not is_read:
                    unread += 1
                items.append({
                    "id": r.id,
                    "title": r.title,
                    "body": r.body,
                    "sender_name": r.sender_name,
                    "sender_role": r.sender_role,
                    "priority": r.priority,
                    "target_type": r.target_type,
                    "target_label": r.target_label,
                    "url": r.url,
                    "is_read": is_read,
                    "created_at": _fmt_dt(r.created_at),
                })

            return {
                "items": items,
                "unread_count": unread,
                "my_devices": my_devices,
            }

    def mark_read(self, notification_id: int) -> dict[str, Any]:
        p = self.ctx.auth.current_principal()
        with self.db.session() as s:
            notif = s.get(Notification, notification_id)
            if notif is None:
                raise NotFoundError("Notification not found.")
            if not p.is_platform_developer:
                allowed = notif.target_type == "all"
                if not allowed and p.role == "Student":
                    st = scope.own_student(s, p)
                    if st is not None:
                        eff_dept_id = st.department_id or (st.section.department_id if st.section else None)
                        if notif.target_type == "college" and p.college_id is not None and notif.target_college_id == p.college_id:
                            allowed = True
                        elif notif.target_type == "department" and eff_dept_id and notif.target_department_id == eff_dept_id:
                            allowed = True
                        elif notif.target_type == "section" and st.section_id and notif.target_section_id == st.section_id:
                            allowed = True
                        elif notif.target_type == "student" and notif.target_student_id == st.id:
                            allowed = True
                elif not allowed:
                    if notif.target_type == "college" and p.college_id is not None and notif.target_college_id == p.college_id:
                        allowed = True
                    elif notif.sender_user_id == p.user_id:
                        allowed = True
                if not allowed:
                    raise NotFoundError("Notification not found.")
            existing = s.get(NotificationRead, (notification_id, p.user_id))
            if existing is None:
                from sqlalchemy.exc import IntegrityError
                try:
                    with s.begin_nested():
                        s.add(NotificationRead(
                            notification_id=notification_id,
                            user_id=p.user_id,
                            read_at=iraq_now().replace(microsecond=0),
                        ))
                except IntegrityError:
                    pass
        return {"ok": True}

    def mark_all_read(self) -> dict[str, Any]:
        p = self.ctx.auth.current_principal()
        data = self.inbox(limit=100)
        unread_ids = [it["id"] for it in data["items"] if not it["is_read"]]
        if unread_ids:
            from sqlalchemy.exc import IntegrityError
            now_dt = iraq_now().replace(microsecond=0)
            with self.db.session() as s:
                for nid in unread_ids:
                    if s.get(NotificationRead, (nid, p.user_id)) is None:
                        try:
                            with s.begin_nested():
                                s.add(NotificationRead(notification_id=nid, user_id=p.user_id, read_at=now_dt))
                        except IntegrityError:
                            pass
        return {"ok": True, "marked": len(unread_ids)}

    def sent_overview(self, *, limit: int = 40) -> dict[str, Any]:
        """Return subscriber stats and sent announcements for Developer or College Admin."""
        p = self.ctx.auth.current_principal()
        if not self._can_send(p):
            raise PermissionDeniedError("Not authorized to view notification broadcasts.")

        with self.db.session() as s:
            sub_q = select(PushSubscription).where(PushSubscription.role_name == "Student")
            notif_q = select(Notification)
            if p.is_platform_developer:
                notif_q = notif_q.where(
                    or_(Notification.sender_user_id == p.user_id, Notification.target_type == "all")
                )
            else:
                if p.college_id is not None:
                    sub_q = sub_q.where(PushSubscription.college_id == p.college_id)
                    notif_q = notif_q.where(
                        Notification.target_college_id == p.college_id,
                        Notification.sender_role != "إشعار حضور تلقائي",
                    )
                else:
                    sub_q = sub_q.where(PushSubscription.college_id.is_(None))
                    notif_q = notif_q.where(
                        Notification.target_college_id.is_(None),
                        Notification.sender_role != "إشعار حضور تلقائي",
                    )

            subs = list(s.scalars(sub_q))
            unique_students = len({x.user_id for x in subs})
            notifs = list(s.scalars(
                notif_q.order_by(Notification.created_at.desc(), Notification.id.desc()).limit(limit)
            ))
            nids = [n.id for n in notifs]
            read_counts: dict[int, int] = {}
            if nids:
                for nid, cnt in s.execute(
                    select(NotificationRead.notification_id, func.count(NotificationRead.user_id))
                    .where(NotificationRead.notification_id.in_(nids))
                    .group_by(NotificationRead.notification_id)
                ).all():
                    read_counts[int(nid)] = int(cnt)

            return {
                "stats": {
                    "subscribed_devices": len(subs),
                    "subscribed_students": unique_students,
                    "total_sent": len(notifs),
                    "push_supported": _HAS_CRYPTO,
                },
                "items": [self._serialize_notif(n, read_count=read_counts.get(n.id, 0)) for n in notifs],
            }

    def delete_notification(self, notification_id: int) -> dict[str, Any]:
        p = self.ctx.auth.current_principal()
        if not self._can_send(p):
            raise PermissionDeniedError("Not authorized.")
        with self.db.session() as s:
            n = s.get(Notification, notification_id)
            if n is None:
                raise NotFoundError("Notification not found.")
            if not p.is_platform_developer and n.target_college_id != p.college_id:
                raise PermissionDeniedError("Cannot delete another college's notification.")
            s.delete(n)
            self.audit(s, "notification.deleted", principal=p, entity_type="notification", entity_id=notification_id)
        return {"ok": True}

    @staticmethod
    def _serialize_notif(n: Notification, *, read_count: int) -> dict[str, Any]:
        return {
            "id": n.id,
            "title": n.title,
            "body": n.body,
            "sender_name": n.sender_name,
            "sender_role": n.sender_role,
            "priority": n.priority,
            "target_type": n.target_type,
            "target_label": n.target_label,
            "push_sent": n.push_sent,
            "push_failed": n.push_failed,
            "telegram_sent": n.telegram_sent,
            "read_count": read_count,
            "created_at": _fmt_dt(n.created_at),
        }
