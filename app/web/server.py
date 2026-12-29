"""VAI HTTP API & Glassmorphism Web Server.

Backed by the exact same ``ServiceContainer`` as the desktop app, using
``ContextTokenStore`` and ``HttpOnly; SameSite=Lax`` session cookies.
Every endpoint enforces backend RBAC via the service layer.
"""
from __future__ import annotations

import base64
import io
import json
import logging
import os
import secrets
import tempfile
import threading
import time as _mono_time
from datetime import date, datetime, time
from email.message import Message
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

from app.core.config import load_config, normalise_study_mode, resource_path
from app.core.exceptions import (
    AuthenticationError, ConflictError, NotFoundError, PermissionDeniedError,
    SessionExpiredError, VAIError, ValidationError,
)
from app.core.permissions import P
from app.reports import (
    ar_attendance_status, ar_entity_status, ar_lecture_status, ar_method,
    export_full_workbook, export_report_to_excel, export_report_to_html, safe_xlsx_filename,
)
from app.reports.report_service import REPORT_TYPES
from app.services.base import ContextTokenStore
from app.services.cloud_bridge import export_tenant_snapshot, get_cloud_bridge, import_tenant_push
from app.services.container import ServiceContainer
from app.utils.formatting import fmt_date, fmt_time

_LOCAL_STATIC = Path(__file__).resolve().parent / "static"
STATIC_DIR = _LOCAL_STATIC if _LOCAL_STATIC.is_dir() else resource_path("app", "web", "static")
COOKIE_NAME = "vai_session"
STUDENT_COOKIE_NAME = "vai_student_session"
STUDY_COOKIE = "vai_study_mode"
CSRF_HEADER = "X-VAI-CSRF"
PORTAL_HEADER = "X-VAI-Portal"
MAX_JSON_BYTES = 2 * 1024 * 1024
ALLOWED_STATIC_EXTS = {
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".bin": "application/octet-stream",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".webp": "image/webp",
    ".ico": "image/x-icon",
}
_CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "img-src 'self' data: blob:; "
    "connect-src 'self' https://cdn.jsdelivr.net; "
    "media-src 'self' blob:; "
    "font-src 'self' data: https://fonts.gstatic.com; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'"
)
_log = logging.getLogger("vai.web")

_DESKTOP_STATE: dict = {"enabled": False, "connected": False, "last_ping": 0.0, "bye_at": None}
_DESKTOP_LOCK = threading.Lock()


def enable_desktop_lifecycle() -> None:
    with _DESKTOP_LOCK:
        _DESKTOP_STATE["enabled"] = True
        _DESKTOP_STATE["connected"] = False
        _DESKTOP_STATE["last_ping"] = _mono_time.monotonic()
        _DESKTOP_STATE["bye_at"] = None


def reset_desktop_connected() -> None:
    with _DESKTOP_LOCK:
        _DESKTOP_STATE["connected"] = False
        _DESKTOP_STATE["last_ping"] = _mono_time.monotonic()
        _DESKTOP_STATE["bye_at"] = None


def get_desktop_lifecycle_state() -> dict:
    with _DESKTOP_LOCK:
        return dict(_DESKTOP_STATE)


def _touch_desktop_alive() -> None:
    if not _DESKTOP_STATE["enabled"]:
        return
    with _DESKTOP_LOCK:
        _DESKTOP_STATE["connected"] = True
        _DESKTOP_STATE["last_ping"] = _mono_time.monotonic()
        _DESKTOP_STATE["bye_at"] = None


def _mark_desktop_bye() -> None:
    if not _DESKTOP_STATE["enabled"]:
        return
    with _DESKTOP_LOCK:
        _DESKTOP_STATE["bye_at"] = _mono_time.monotonic()


def _json_default(obj):
    if isinstance(obj, (datetime, date, time)):
        return obj.isoformat()
    if isinstance(obj, (set, frozenset)):
        return sorted(obj)
    return str(obj)


def _principal_json(p) -> dict:
    return {
        "user_id": p.user_id,
        "username": p.username,
        "name": p.name,
        "role": p.role,
        "is_primary": p.is_primary,
        "is_platform_developer": p.is_platform_developer,
        "college_id": p.college_id,
        "permissions": sorted(p.permissions),
    }


def _status_for(exc: VAIError) -> int:
    if isinstance(exc, SessionExpiredError):
        return HTTPStatus.UNAUTHORIZED
    if isinstance(exc, AuthenticationError):
        return HTTPStatus.UNAUTHORIZED
    if isinstance(exc, PermissionDeniedError):
        return HTTPStatus.FORBIDDEN
    if isinstance(exc, NotFoundError):
        return HTTPStatus.NOT_FOUND
    if isinstance(exc, ConflictError):
        return HTTPStatus.CONFLICT
    if isinstance(exc, ValidationError):
        return HTTPStatus.BAD_REQUEST
    return HTTPStatus.BAD_REQUEST


def _parse_date(val: str | None) -> date | None:
    if not val:
        return None
    try:
        return date.fromisoformat(val)
    except ValueError:
        return None


def _parse_int(val: str | None) -> int | None:
    if not val:
        return None
    try:
        return int(val)
    except ValueError:
        return None


class StudyModeRegistry:
    """Thread-safe lazy registry isolating Morning and Evening ServiceContainers."""

    def __init__(self, morning: ServiceContainer | None = None, evening: ServiceContainer | None = None) -> None:
        self._lock = threading.Lock()
        self._containers: dict[str, ServiceContainer] = {}
        if morning is not None:
            self._containers["morning"] = morning
        if evening is not None:
            self._containers["evening"] = evening

    def get(self, mode: str) -> ServiceContainer:
        m = normalise_study_mode(mode)
        c = self._containers.get(m)
        if c is not None:
            return c
        with self._lock:
            c = self._containers.get(m)
            if c is None:
                from app.core.config import resolve_raw_evening_db_url
                if m == "evening" and os.environ.get("VAI_ENABLE_EVENING") != "1" and not resolve_raw_evening_db_url():
                    if "morning" in self._containers:
                        return self._containers["morning"]
                c = ServiceContainer(config=load_config(m), tokens=ContextTokenStore())
                self._containers[m] = c
            return c

    def shutdown(self) -> None:
        for c in list(self._containers.values()):
            c.shutdown()


def make_handler(services_or_registry: ServiceContainer | StudyModeRegistry):
    def _get_services(mode: str) -> ServiceContainer:
        if isinstance(services_or_registry, StudyModeRegistry):
            return services_or_registry.get(mode)
        return services_or_registry

    class VAIHandler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args) -> None:
            pass

        def _detect_student_portal(self) -> bool:
            if self.headers.get(PORTAL_HEADER, "").strip().lower() == "student":
                return True
            ref = self.headers.get("Referer", "")
            if ref:
                rpath = urlparse(ref).path.rstrip("/")
                if rpath == "/student" or rpath.startswith("/student/"):
                    return True
            return False

        def _parse_cookies(self) -> tuple[str | None, str | None, str]:
            staff_tok = None
            stu_tok = None
            study = "morning"
            raw = self.headers.get("Cookie", "")
            if raw and len(raw) <= 16384:
                try:
                    c = SimpleCookie()
                    c.load(raw)
                    if COOKIE_NAME in c:
                        staff_tok = c[COOKIE_NAME].value or None
                    if STUDENT_COOKIE_NAME in c:
                        stu_tok = c[STUDENT_COOKIE_NAME].value or None
                    if STUDY_COOKIE in c:
                        study = normalise_study_mode(c[STUDY_COOKIE].value)
                except CookieError:
                    staff_tok = stu_tok = None
            return staff_tok, stu_tok, study

        def _resolve_study_mode(self, path: str, qs: dict[str, str], cookie_study: str) -> str:
            if path == "/api/telegram/webhook/evening" or path.startswith("/api/telegram/webhook/evening/"):
                return "evening"
            if path == "/api/telegram/webhook/morning" or path.startswith("/api/telegram/webhook/morning/"):
                return "morning"
            hdr = self.headers.get("X-VAI-Study")
            if hdr:
                return normalise_study_mode(hdr)
            if qs.get("study"):
                return normalise_study_mode(qs.get("study"))
            return cookie_study

        def _bind_token(self, svc: ServiceContainer, token: str | None) -> None:
            svc.ctx.tokens.set(token)

        def _send_security_headers(self) -> None:
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "same-origin")
            self.send_header("Permissions-Policy", "camera=(self), microphone=(), geolocation=()")
            self.send_header("Content-Security-Policy", _CSP)

        def _verify_csrf(self, method: str) -> None:
            if method not in ("POST", "PUT", "DELETE"):
                return
            if self.headers.get(CSRF_HEADER) != "1":
                raise PermissionDeniedError("csrf_protection")
            origin = self.headers.get("Origin")
            host = self.headers.get("Host")
            if origin and host:
                if urlparse(origin).netloc.lower() != host.lower():
                    raise PermissionDeniedError("csrf_origin_mismatch")

        def _is_https(self) -> bool:
            return self.headers.get("X-Forwarded-Proto", "").lower() == "https"

        def _read_raw_body(self, max_bytes: int = 16 * 1024 * 1024) -> bytes:
            cached = getattr(self, "_buffered_body", None)
            if cached is not None:
                return cached
            try:
                length = int(self.headers.get("Content-Length", "0") or "0")
            except ValueError:
                raise ValidationError("Invalid Content-Length header.") from None
            if length <= 0:
                self._buffered_body = b""
                return b""
            if length > max_bytes:
                raise ValidationError("Request payload exceeds maximum allowed size.")
            raw = self.rfile.read(length)
            self._body_remaining = 0
            self._buffered_body = raw
            return raw

        def _read_json(self, max_bytes: int = MAX_JSON_BYTES) -> dict:
            raw = self._read_raw_body(max_bytes=max_bytes)
            if not raw:
                return {}
            try:
                payload = json.loads(raw.decode("utf-8"))
            except Exception:
                raise ValidationError("Invalid JSON request body.") from None
            if not isinstance(payload, dict):
                raise ValidationError("JSON body must be an object.")
            return payload

        def _drain_unread_body(self) -> bool:
            rem = int(getattr(self, "_body_remaining", 0) or 0)
            if rem > 0:
                self._body_remaining = 0
                if rem <= 65536:
                    try:
                        self.rfile.read(rem)
                    except Exception:
                        self.close_connection = True
                else:
                    self.close_connection = True
            return bool(getattr(self, "close_connection", False))

        def _send_json(self, data, status: int = 200, *, set_cookie: str | None = None,
                       clear_cookie: bool = False, set_study_mode: str | None = None,
                       cookie_max_age: int | None = None, cookie_name: str | None = None) -> None:
            must_close = self._drain_unread_body()
            body = json.dumps(data, ensure_ascii=False, default=_json_default).encode("utf-8")
            self.send_response(status)
            self._send_security_headers()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if must_close:
                self.send_header("Connection", "close")
            sec_flag = "; Secure" if self._is_https() else ""
            cname = cookie_name or (STUDENT_COOKIE_NAME if getattr(self, "_is_student_portal", False) else COOKIE_NAME)
            if set_cookie is not None:
                age_flag = f"; Max-Age={int(cookie_max_age)}" if cookie_max_age else ""
                self.send_header("Set-Cookie", f"{cname}={set_cookie}; HttpOnly; SameSite=Strict; Path=/{age_flag}{sec_flag}")
            elif clear_cookie:
                self.send_header("Set-Cookie", f"{cname}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0{sec_flag}")
            if set_study_mode is not None:
                self.send_header("Set-Cookie", f"{STUDY_COOKIE}={normalise_study_mode(set_study_mode)}; SameSite=Lax; Path=/{sec_flag}")
            self.end_headers()
            self.wfile.write(body)

        def _send_bytes(self, data: bytes, content_type: str, filename: str | None = None) -> None:
            must_close = self._drain_unread_body()
            safe_ct = "".join(c for c in str(content_type or "application/octet-stream") if c not in "\r\n")
            self.send_response(200)
            self._send_security_headers()
            self.send_header("Content-Type", safe_ct)
            self.send_header("Content-Length", str(len(data)))
            if must_close:
                self.send_header("Connection", "close")
            if filename:
                self.send_header("Cache-Control", "private, no-store")
                clean_fn = "".join(c for c in str(filename) if c not in '\r\n"\\/') or "export"
                ascii_fn = "".join(c for c in clean_fn if c.isascii() and (c.isalnum() or c in "._-")) or "export"
                if "." not in ascii_fn and "." in clean_fn:
                    ext = clean_fn.rsplit(".", 1)[-1]
                    if ext.isascii() and ext.isalnum():
                        ascii_fn = f"{ascii_fn}.{ext}"
                self.send_header(
                    "Content-Disposition",
                    f'attachment; filename="{ascii_fn}"; filename*=UTF-8\'\'{quote(clean_fn)}',
                )
            self.end_headers()
            self.wfile.write(data)

        def _send_proxied(self, proxied: dict) -> None:
            must_close = self._drain_unread_body()
            body = proxied.get("body") or b""
            safe_ct = "".join(c for c in str(proxied.get("content_type") or "application/json; charset=utf-8") if c not in "\r\n")
            self.send_response(int(proxied.get("status") or 200))
            self._send_security_headers()
            self.send_header("Content-Type", safe_ct)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            cd = str(proxied.get("content_disposition") or "")
            if cd:
                safe_cd = "".join(c for c in cd if c not in "\r\n")
                self.send_header("Content-Disposition", safe_cd)
            if must_close:
                self.send_header("Connection", "close")
            if proxied.get("clear_cookie"):
                sec_flag = "; Secure" if self._is_https() else ""
                cname = STUDENT_COOKIE_NAME if getattr(self, "_is_student_portal", False) else COOKIE_NAME
                self.send_header("Set-Cookie", f"{cname}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0{sec_flag}")
            self.end_headers()
            if body:
                self.wfile.write(body)

        def do_GET(self) -> None:
            self._dispatch("GET")

        def do_POST(self) -> None:
            self._dispatch("POST")

        def do_PUT(self) -> None:
            self._dispatch("PUT")

        def do_DELETE(self) -> None:
            self._dispatch("DELETE")

        def _dispatch(self, method: str) -> None:
            self._buffered_body = None
            try:
                self._body_remaining = max(0, int(self.headers.get("Content-Length", "0") or "0"))
            except ValueError:
                self._body_remaining = 0
            parsed = urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            qs = {k: v[0] for k, v in parse_qs(parsed.query).items()}
            self._is_student_portal = self._detect_student_portal()
            staff_tok, stu_tok, cookie_study = self._parse_cookies()
            self._study_mode = self._resolve_study_mode(path, qs, cookie_study)
            self._svc = _get_services(self._study_mode)
            if self._is_student_portal:
                token = stu_tok
                if token is None and staff_tok:
                    self._bind_token(self._svc, staff_tok)
                    try:
                        if self._svc.auth.current_principal().role == "Student":
                            token = staff_tok
                    except Exception:
                        pass
                self._bind_token(self._svc, token)
            else:
                self._bind_token(self._svc, staff_tok)

            if method == "GET" and path in ("/manifest.json", "/student-manifest.json", "/sw.js"):
                fpath = (STATIC_DIR / path.lstrip("/")).resolve()
                if fpath.is_file():
                    ctype = "application/manifest+json; charset=utf-8" if path.endswith(".json") else "application/javascript; charset=utf-8"
                    self._send_bytes(fpath.read_bytes(), ctype)
                    return

            if method == "GET" and path.startswith("/static/"):
                rel = path[len("/static/"):]
                if not rel or rel.startswith("/") or "\\" in rel or ".." in rel or "\x00" in rel:
                    self._send_json({"error": "Not found"}, status=404)
                    return
                static_root = STATIC_DIR.resolve()
                fpath = (static_root / rel).resolve()
                ctype = ALLOWED_STATIC_EXTS.get(fpath.suffix.lower())
                if ctype and fpath.is_relative_to(static_root) and fpath.is_file():
                    self._send_bytes(fpath.read_bytes(), ctype)
                    return
                self._send_json({"error": "Not found"}, status=404)
                return

            if method == "GET" and not path.startswith("/api"):
                if _DESKTOP_STATE["enabled"]:
                    _touch_desktop_alive()
                html_bytes = (STATIC_DIR / "index.html").read_bytes()
                if path == "/student" or path.startswith("/student/") or qs.get("student") == "1":
                    html_bytes = html_bytes.replace(
                        b'href="/manifest.json"', b'href="/student-manifest.json"', 1
                    ).replace(
                        b"<title>VAI \xe2\x80\x94 \xd9\x86\xd8\xb8\xd8\xa7\xd9\x85 \xd8\xa5\xd8\xaf\xd8\xa7\xd8\xb1\xd8\xa9 \xd8\xa7\xd9\x84\xd8\xad\xd8\xb6\xd9\x88\xd8\xb1 \xd8\xa7\xd9\x84\xd8\xac\xd8\xa7\xd9\x85\xd8\xb9\xd9\x8a</title>",
                        b"<title>VAI \xe2\x80\x94 \xd8\xa8\xd9\x88\xd8\xa7\xd8\xa8\xd8\xa9 \xd8\xa7\xd9\x84\xd8\xb7\xd8\xa7\xd9\x84\xd8\xa8</title>",
                        1,
                    )
                self._send_bytes(html_bytes, "text/html; charset=utf-8")
                return

            try:
                if _DESKTOP_STATE["enabled"] and path not in ("/api/desktop-bye", "/api/auth/status"):
                    _touch_desktop_alive()
                is_tg_wh = method == "POST" and (
                    path == "/api/telegram/webhook" or path.startswith("/api/telegram/webhook/")
                )
                is_desk_bye = method == "POST" and path == "/api/desktop-bye"
                if not is_tg_wh and not is_desk_bye:
                    self._verify_csrf(method)
                # Live Cloud Proxy (when VAI.exe is online with an active cloud session)
                bridge = get_cloud_bridge()
                is_local_only = (
                    path in (
                        "/api/desktop-ping", "/api/desktop-bye",
                        "/api/auth/status", "/api/auth/login", "/api/auth/logout", "/api/auth/study-mode",
                        "/api/sync/status", "/api/sync/now", "/api/sync/tenant-pull", "/api/sync/tenant-push",
                    )
                    or is_tg_wh
                )
                if bridge.enabled and not is_local_only and bridge.has_session(self._study_mode, self._svc):
                    raw_body = b""
                    if method in ("POST", "PUT", "PATCH", "DELETE"):
                        raw_body = self._read_raw_body(max_bytes=16 * 1024 * 1024)
                    proxied = bridge.proxy_request(
                        self._svc, method, self.path,
                        body=raw_body,
                        content_type=self.headers.get("Content-Type", ""),
                        portal_header=self.headers.get(PORTAL_HEADER, ""),
                        study_mode=self._study_mode,
                    )
                    if proxied is not None:
                        self._send_proxied(proxied)
                        if method in ("POST", "PUT", "DELETE") and 200 <= int(proxied.get("status") or 0) < 300:
                            bridge.pull_pending_async(self._svc, self._study_mode, min_interval=20.0)
                        return
                self._route_api(method, path, qs)
                if bridge.enabled and not is_local_only and method in ("POST", "PUT", "DELETE"):
                    bridge.mark_offline_dirty(self._svc, True)
            except VAIError as exc:
                self._send_json({"error": exc.message, "field": exc.field}, status=_status_for(exc))
            except Exception:
                _log.exception("Unhandled error on %s %s", method, path)
                msg = "An unexpected server error occurred."
                self._send_json({"error": msg}, status=500)
            finally:
                self._drain_unread_body()
                self._svc.ctx.tokens.set(None)

        def _route_api(self, method: str, path: str, qs: dict[str, str]) -> None:
            services = self._svc
            parts = [p for p in path.split("/") if p]  # ['api', ...]
            if len(parts) < 2 or parts[0] != "api":
                raise NotFoundError("Endpoint not found.")

            res = parts[1]

            # ---- Desktop Window Heartbeat ----
            if res == "desktop-ping" and method == "GET":
                _touch_desktop_alive()
                bridge = get_cloud_bridge()
                self._send_json({
                    "ok": True,
                    "sync_rev": bridge.get_sync_rev(self._study_mode),
                    "sync": bridge.status(self._study_mode, services) if bridge.enabled else None,
                })
                return
            if res == "desktop-bye" and method == "POST":
                _mark_desktop_bye()
                self._send_json({"ok": True})
                return

            # ---- Auth & Bootstrap ----
            if res == "auth":
                sub = parts[2] if len(parts) > 2 else ""
                if method == "GET" and sub == "status":
                    bridge = get_cloud_bridge()
                    if bridge.enabled:
                        state_tag, cloud_data = bridge.probe_auth_status(services, self._study_mode)
                        if state_tag == "online" and isinstance(cloud_data, dict):
                            resp = dict(cloud_data)
                            resp.update({
                                "study_mode": self._study_mode,
                                "cloud_mode": True,
                                "cloud_url": bridge.base_url,
                                "online_live": True,
                                "sync_rev": bridge.get_sync_rev(self._study_mode),
                                "desktop_mode": bool(_DESKTOP_STATE["enabled"]),
                            })
                            self._send_json(resp)
                            return
                        if state_tag == "online_no_session":
                            self._send_json({
                                "has_administrator": True, "user": None,
                                "study_mode": self._study_mode, "cloud_mode": True,
                                "cloud_url": bridge.base_url,
                                "online_live": True,
                                "sync_rev": bridge.get_sync_rev(self._study_mode),
                                "desktop_mode": bool(_DESKTOP_STATE["enabled"]),
                            }, clear_cookie=True)
                            return
                    has_admin = True if bridge.enabled else services.auth.has_administrator()
                    me = None
                    try:
                        p = services.auth.current_principal()
                        me = _principal_json(p)
                    except SessionExpiredError:
                        pass
                    self._send_json({"has_administrator": has_admin, "user": me,
                                     "study_mode": self._study_mode, "cloud_mode": bridge.enabled,
                                     "cloud_url": bridge.base_url if bridge.enabled else "",
                                     "online_live": False,
                                     "sync_rev": bridge.get_sync_rev(self._study_mode),
                                     "desktop_mode": bool(_DESKTOP_STATE["enabled"])})
                    return
                if method == "POST" and sub == "study-mode":
                    b = self._read_json()
                    mode = normalise_study_mode(b.get("study_mode"))
                    svc = _get_services(mode)
                    bridge = get_cloud_bridge()
                    self._send_json({
                        "study_mode": mode,
                        "has_administrator": True if bridge.enabled else svc.auth.has_administrator(),
                    }, clear_cookie=True, set_study_mode=mode)
                    return
                if method == "POST" and sub == "setup":
                    b = self._read_json()
                    mode = normalise_study_mode(b.get("study_mode") or self._study_mode)
                    svc = _get_services(mode)
                    svc.auth.create_initial_administrator(
                        b.get("name", ""), b.get("username", ""), b.get("password", ""), b.get("confirm", "")
                    )
                    self._send_json({"ok": True, "study_mode": mode}, status=201, set_study_mode=mode)
                    return
                if method == "POST" and sub == "login":
                    b = self._read_json()
                    mode = normalise_study_mode(b.get("study_mode") or self._study_mode)
                    svc = _get_services(mode)
                    bridge = get_cloud_bridge()
                    token = None
                    p = None
                    if bridge.enabled:
                        res_pair = bridge.cloud_login_and_pull(
                            svc, b.get("username", ""), b.get("password", ""), study_mode=mode
                        )
                        if res_pair is not None:
                            token, p = res_pair
                    if token is None or p is None:
                        uname_in = str(b.get("username", "")).strip().lower()
                        try:
                            token, p = svc.auth.issue_token_login(
                                b.get("username", ""), b.get("password", ""), client="web"
                            )
                            if bridge.enabled:
                                bridge.verify_or_clear_session_user(mode, p.username, svc)
                        except AuthenticationError:
                            if bridge.enabled:
                                from sqlalchemy import func as _func, select as _select
                                from app.models import User as _User
                                with svc.db.session() as _s:
                                    exists_local = _s.scalar(_select(_User.id).where(_func.lower(_User.username) == uname_in)) is not None
                                if not exists_local:
                                    raise AuthenticationError(
                                        "لا يوجد اتصال بالإنترنت لتسجيل الدخول بهذا الحساب لأول مرة. يرجى الاتصال بالإنترنت ثم المحاولة مجدداً."
                                    ) from None
                            raise
                    col_meta = None
                    if p.college_id is not None:
                        from app.models import College as _College
                        from app.services import scope as _scope
                        with svc.db.session() as _s:
                            _col = _s.get(_College, p.college_id)
                            if _col is not None:
                                _uni_name, _col_name = _scope.tenant_institution_names(_s, p, svc.ctx.settings)
                                col_meta = {
                                    "name": _col_name,
                                    "university_name": _uni_name,
                                    "is_active": bool(_col.is_active),
                                    "college_named": bool(svc.ctx.settings.raw_college_value(p.college_id, "college_name")),
                                }
                    resp_obj = {
                        "study_mode": mode,
                        "user": _principal_json(p),
                    }
                    if col_meta is not None:
                        resp_obj["college"] = col_meta
                    self._send_json(resp_obj, set_cookie=token, set_study_mode=mode)
                    return
                if method == "POST" and sub == "login-qr":
                    b = self._read_json()
                    remember = bool(b.get("remember_me"))
                    mode = normalise_study_mode(b.get("study_mode") or self._study_mode)
                    svc = _get_services(mode)
                    try:
                        token, p = svc.auth.issue_token_qr_login(b.get("qr_payload", ""), client="web", remember_me=remember)
                    except AuthenticationError:
                        if not isinstance(services_or_registry, StudyModeRegistry):
                            raise
                        other = "evening" if mode == "morning" else "morning"
                        svc = _get_services(other)
                        token, p = svc.auth.issue_token_qr_login(b.get("qr_payload", ""), client="web", remember_me=remember)
                        mode = other
                    self._send_json({
                        "study_mode": mode,
                        "user": _principal_json(p),
                    }, set_cookie=token, set_study_mode=mode,
                        cookie_max_age=(30 * 86400 if remember else None),
                        cookie_name=(STUDENT_COOKIE_NAME if self._is_student_portal else COOKIE_NAME))
                    return
                if method == "POST" and sub == "login-face":
                    b = self._read_json()
                    remember = bool(b.get("remember_me"))
                    mode = normalise_study_mode(b.get("study_mode") or self._study_mode)
                    svc = _get_services(mode)
                    try:
                        token, p = svc.auth.issue_token_face_login(b.get("descriptor"), client="web", remember_me=remember)
                    except AuthenticationError:
                        if not isinstance(services_or_registry, StudyModeRegistry):
                            raise
                        other = "evening" if mode == "morning" else "morning"
                        svc = _get_services(other)
                        token, p = svc.auth.issue_token_face_login(b.get("descriptor"), client="web", remember_me=remember)
                        mode = other
                    self._send_json({
                        "study_mode": mode,
                        "user": _principal_json(p),
                    }, set_cookie=token, set_study_mode=mode,
                        cookie_max_age=(30 * 86400 if remember else None),
                        cookie_name=STUDENT_COOKIE_NAME)
                    return
                if method == "POST" and sub == "logout":
                    bridge = get_cloud_bridge()
                    if bridge.enabled:
                        bridge.notify_cloud_logout(services, self._study_mode)
                        bridge.clear_session(self._study_mode, services)
                    services.auth.logout()
                    self._send_json({"ok": True}, clear_cookie=True)
                    return
                if method == "POST" and sub == "change-password":
                    b = self._read_json()
                    services.auth.change_own_password(
                        b.get("current", ""), b.get("password", ""), b.get("confirm", "")
                    )
                    self._send_json({"ok": True})
                    return

            # ---- Instructors (for Quick Start Lecture & Subjects) ----
            if res == "instructors" and method == "GET":
                self._send_json(services.users.list_instructors())
                return

            # ---- Dashboard ----
            if res == "dashboard" and method == "GET":
                bridge = get_cloud_bridge()
                if bridge.enabled and bridge.has_session(self._study_mode, services):
                    bridge.pull_pending_async(services, self._study_mode, min_interval=15.0)
                self._send_json(services.dashboard.overview())
                return

            # ---- Primary Admin Master Oversight ----
            if res == "master-overview" and method == "GET":
                self._send_json(services.dashboard.master_overview(
                    department_id=_parse_int(qs.get("department_id")),
                    date_from=_parse_date(qs.get("date_from")),
                    date_to=_parse_date(qs.get("date_to")),
                ))
                return

            # ---- Students ----
            if res == "students":
                if method == "GET" and len(parts) == 2:
                    bridge = get_cloud_bridge()
                    if bridge.enabled and bridge.has_session(self._study_mode, services):
                        bridge.pull_pending_async(services, self._study_mode, min_interval=15.0)
                    self._send_json(services.students.list_students(
                        search=qs.get("search", ""),
                        department_id=_parse_int(qs.get("department_id")),
                        section_id=_parse_int(qs.get("section_id")),
                        status=qs.get("status") or None,
                    ))
                    return
                if method == "GET" and len(parts) == 3 and parts[2] == "export-excel":
                    services.auth.current_principal().require(P.MANAGE_STUDENTS)
                    rows = services.students.list_students(
                        search=qs.get("search", ""),
                        department_id=_parse_int(qs.get("department_id")),
                        section_id=_parse_int(qs.get("section_id")),
                        status=qs.get("status") or None,
                    )
                    gender_f = (qs.get("gender") or "").strip()
                    if gender_f:
                        rows = [r for r in rows if (r.get("gender") or "").strip() == gender_f]
                    cols = ["التسلسل", "الرقم الجامعي", "اسم الطالب", "الجنس", "القسم", "الشعبة", "المرحلة", "الهاتف", "البريد الإلكتروني", "الحالة"]
                    data_rows = [
                        [
                            i,
                            r.get("student_number") or "",
                            r.get("full_name") or "",
                            r.get("gender") or "",
                            r.get("department") or "",
                            r.get("section") or "",
                            r.get("stage") or "",
                            r.get("phone") or "",
                            r.get("email") or "",
                            ar_entity_status(r.get("status")),
                        ]
                        for i, r in enumerate(rows, start=1)
                    ]
                    cfg = services.settings.get_all()
                    uni = str(cfg.get("university_name") or "VAI")
                    col = str(cfg.get("college_name") or "")
                    banner = f"{uni} — {col}" if col else uni
                    from app.models import Attendance as _Att
                    from sqlalchemy import select as _sel
                    warn_rows: list[list] = []
                    row_ids = [r["id"] for r in rows]
                    if row_ids:
                        with services.db.session() as _s:
                            att_all = list(_s.scalars(_sel(_Att).where(_Att.student_id.in_(row_ids))))
                            agg: dict[int, tuple[int, int]] = {}
                            for a in att_all:
                                ab, ex = agg.get(a.student_id, (0, 0))
                                agg[a.student_id] = (ab + (1 if a.status == "absent" else 0), ex + 1)
                        w_idx = 0
                        for r in rows:
                            ab, ex = agg.get(r["id"], (0, 0))
                            if ex == 0:
                                continue
                            pct = round(100.0 * ab / ex, 1)
                            if pct >= 10.0:
                                w_idx += 1
                                lvl = "خطر حرمان (20%+)" if pct >= 20.0 else ("إنذار نهائي (15%+)" if pct >= 15.0 else "إنذار أول (10%+)")
                                warn_rows.append([
                                    w_idx, r.get("student_number") or "", r.get("full_name") or "",
                                    r.get("department") or "", r.get("section") or "",
                                    ab, ex, f"{pct}%", lvl,
                                ])
                    sheets = [("الطلاب", cols, data_rows)]
                    if warn_rows:
                        sheets.append((
                            "المنذرون بالغياب",
                            ["التسلسل", "الرقم الجامعي", "اسم الطالب", "القسم", "الشعبة", "عدد الغياب", "إجمالي المحاضرات", "نسبة الغياب", "مستوى الإنذار"],
                            warn_rows,
                        ))
                    with tempfile.TemporaryDirectory() as td:
                        fname = "قائمة_الطلبة.xlsx"
                        out = export_full_workbook(sheets, Path(td) / fname, university_name=banner)
                        payload = out.read_bytes()
                    self._send_bytes(
                        payload,
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        filename=fname,
                    )
                    return
                if method == "POST" and len(parts) == 2:
                    sid = services.students.save_student(None, self._read_json())
                    bridge = get_cloud_bridge()
                    if bridge.enabled:
                        from app.models import Student as _Stu
                        with services.db.session() as _s:
                            _st = _s.get(_Stu, sid)
                            if _st is not None and _st.student_number:
                                bridge.mark_dirty_students(services, [_st.student_number])
                        bridge.push_pending_async(services, self._study_mode)
                    self._send_json({"id": sid}, status=201)
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "bulk-delete":
                    b = self._read_json()
                    ids = b.get("student_ids") if isinstance(b, dict) else None
                    if not isinstance(ids, list):
                        raise ValidationError("student_ids must be a list.")
                    res_bulk = services.students.delete_students_bulk(ids)
                    bridge = get_cloud_bridge()
                    if bridge.enabled and res_bulk.get("student_numbers"):
                        bridge.mark_deleted_students(services, res_bulk["student_numbers"])
                        if bridge.has_session(self._study_mode, services):
                            bridge.push_now(services, self._study_mode, timeout=4.0)
                    self._send_json({"deleted": res_bulk["deleted"]})
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "enroll":
                    services.auth.current_principal().require(P.MANAGE_STUDENTS)
                    self._send_json({"fingerprint_id": services.biometric.enroll()})
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "import-excel":
                    raw_xlsx = self._read_raw_body(max_bytes=15 * 1024 * 1024)
                    if not raw_xlsx:
                        raise ValidationError("Invalid Excel file size.")
                    imp_res = services.students.import_from_excel(
                        raw_xlsx,
                        default_department=qs.get("department", ""),
                        default_section_id=_parse_int(qs.get("section_id")),
                    )
                    get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json(imp_res)
                    return
                if method == "GET" and len(parts) == 3 and parts[2] == "excel-template":
                    services.auth.current_principal().require(P.MANAGE_STUDENTS)
                    from io import BytesIO
                    from openpyxl import Workbook
                    from openpyxl.styles import Font, PatternFill
                    wb = Workbook()
                    ws = wb.active
                    ws.title = "الطلاب"
                    ws.views.sheetView[0].rightToLeft = True
                    headers = ["التسلسل", "الرقم الجامعي", "اسم الطالب", "الجنس", "القسم", "الشعبة", "الهاتف", "البريد الإلكتروني"]
                    ws.append(headers)
                    ws.append([1, "2026001", "أحمد علي حسن", "ذكر", "علوم الحاسوب", "1", "07700000000", "ahmed@uni.edu"])
                    fill = PatternFill("solid", fgColor="FF0F172A")
                    font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFFFF")
                    for cell in ws[1]:
                        cell.fill = fill
                        cell.font = font
                    for col, w in (("A", 10), ("B", 18), ("C", 28), ("D", 12), ("E", 22), ("F", 12), ("G", 18), ("H", 26)):
                        ws.column_dimensions[col].width = w
                    buf = BytesIO()
                    wb.save(buf)
                    self._send_bytes(
                        buf.getvalue(),
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        filename="نموذج_استيراد_الطلبة.xlsx",
                    )
                    return
                if method == "GET" and len(parts) == 4 and parts[2] == "me" and parts[3] == "profile":
                    self._send_json(services.students.profile(None))
                    return
                if len(parts) >= 3 and (sid := _parse_int(parts[2])) is not None:
                    if method == "GET" and len(parts) == 4 and parts[3] == "profile":
                        self._send_json(services.students.profile(sid))
                        return
                    if method == "GET" and len(parts) == 4 and parts[3] == "id-card":
                        bridge = get_cloud_bridge()
                        if bridge.enabled and bridge.has_session(self._study_mode, services):
                            from app.models import Student as _Stu
                            with services.db.session() as _s:
                                _st_obj = _s.get(_Stu, sid)
                                needs_qr = _st_obj is not None and not (_st_obj.qr_payload or "").strip()
                            if needs_qr:
                                bridge.push_now(services, self._study_mode, timeout=2.5)
                        self._send_json(services.students.id_card(sid))
                        return
                    if method == "PUT" and len(parts) == 4 and parts[3] == "face":
                        b = self._read_json()
                        res_face = services.students.save_face_descriptor(
                            sid,
                            descriptor=b.get("descriptor"),
                            descriptors=b.get("descriptors"),
                        )
                        bridge = get_cloud_bridge()
                        if bridge.enabled:
                            from app.models import Student as _Stu
                            with services.db.session() as _s:
                                _st = _s.get(_Stu, sid)
                                if _st is not None and _st.student_number:
                                    bridge.mark_dirty_students(services, [_st.student_number])
                            bridge.push_pending_async(services, self._study_mode)
                        self._send_json(res_face)
                        return
                    if method == "DELETE" and len(parts) == 4 and parts[3] == "face":
                        self._send_json(services.students.save_face_descriptor(sid, None))
                        return
                    if method == "PUT" and len(parts) == 3:
                        services.students.save_student(sid, self._read_json())
                        bridge = get_cloud_bridge()
                        if bridge.enabled:
                            from app.models import Student as _Stu
                            with services.db.session() as _s:
                                _st = _s.get(_Stu, sid)
                                if _st is not None and _st.student_number:
                                    bridge.mark_dirty_students(services, [_st.student_number])
                            bridge.push_pending_async(services, self._study_mode)
                        self._send_json({"ok": True})
                        return
                    if method == "DELETE" and len(parts) == 3:
                        del_num = services.students.delete_student(sid)
                        bridge = get_cloud_bridge()
                        if bridge.enabled and del_num:
                            bridge.mark_deleted_students(services, [del_num])
                            if bridge.has_session(self._study_mode, services):
                                bridge.push_now(services, self._study_mode, timeout=4.0)
                        self._send_json({"ok": True})
                        return

            # ---- Departments ----
            if res == "departments":
                if method == "GET" and len(parts) == 2:
                    bridge = get_cloud_bridge()
                    if bridge.enabled and bridge.has_session(self._study_mode, services):
                        bridge.pull_pending_async(services, self._study_mode, min_interval=15.0)
                    self._send_json(services.sections.list_departments())
                    return
                if method == "POST" and len(parts) == 2:
                    b = self._read_json()
                    dept_res = services.sections.create_department(b.get("name", ""))
                    get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json(dept_res, status=201)
                    return
                if method == "DELETE" and len(parts) == 3 and (did := _parse_int(parts[2])) is not None:
                    bridge = get_cloud_bridge()
                    del_nums: list[str] = []
                    if bridge.enabled and qs.get("force") == "1":
                        from app.models import Section as _Sec, Student as _Stu
                        from sqlalchemy import or_ as _or, select as _sel
                        with services.db.session() as _s:
                            sec_ids_q = _sel(_Sec.id).where(_Sec.department_id == did)
                            del_nums = list(_s.scalars(_sel(_Stu.student_number).where(
                                _or(_Stu.department_id == did, _Stu.section_id.in_(sec_ids_q))
                            )))
                    services.sections.delete_department(did, force=(qs.get("force") == "1"))
                    if bridge.enabled and del_nums:
                        bridge.mark_deleted_students(services, del_nums)
                        if bridge.has_session(self._study_mode, services):
                            bridge.push_now(services, self._study_mode, timeout=4.0)
                    self._send_json({"ok": True})
                    return

            # ---- Sections ----
            if res == "sections":
                if method == "GET" and len(parts) == 2:
                    bridge = get_cloud_bridge()
                    if bridge.enabled and bridge.has_session(self._study_mode, services):
                        bridge.pull_pending_async(services, self._study_mode, min_interval=15.0)
                    self._send_json(services.sections.list_sections(
                        search=qs.get("search", ""), department_id=_parse_int(qs.get("department_id")),
                    ))
                    return
                if method == "POST" and len(parts) == 2:
                    b = self._read_json()
                    sid = services.sections.save_section(None, b.get("name", ""), b.get("department", ""),
                                                         b.get("subject_ids", []), b.get("stage", ""))
                    get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json({"id": sid}, status=201)
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "transfer":
                    b = self._read_json()
                    to_id = _parse_int(str(b.get("to_section_id") or ""))
                    if to_id is None:
                        raise ValidationError("Select a target section.", field="to_section_id")
                    raw_sids = b.get("student_ids")
                    sids_list = [x for x in (_parse_int(str(i)) for i in raw_sids) if x is not None] if raw_sids else None
                    n = services.sections.transfer_students(
                        to_id,
                        from_section_id=_parse_int(str(b.get("from_section_id") or "")),
                        student_ids=sids_list,
                    )
                    self._send_json({"ok": True, "count": n})
                    return
                if len(parts) >= 3 and (sid := _parse_int(parts[2])) is not None:
                    if method == "PUT" and len(parts) == 3:
                        b = self._read_json()
                        services.sections.save_section(sid, b.get("name", ""), b.get("department", ""),
                                                       b.get("subject_ids", []), b.get("stage", ""))
                        self._send_json({"ok": True})
                        return
                    if method == "DELETE" and len(parts) == 3:
                        services.sections.delete_section(sid)
                        self._send_json({"ok": True})
                        return
                    if method == "POST" and len(parts) == 4 and parts[3] == "students":
                        b = self._read_json()
                        raw_ids = b.get("student_ids", [])
                        if not isinstance(raw_ids, list):
                            raise ValidationError("student_ids must be a list.")
                        clean_ids = [x for x in (_parse_int(str(i)) for i in raw_ids) if x is not None]
                        n = services.sections.assign_students(sid, clean_ids)
                        self._send_json({"ok": True, "count": n})
                        return
                    if method == "GET" and len(parts) == 4 and parts[3] == "id-cards":
                        self._send_json(services.students.section_id_cards(sid))
                        return

            # ---- Subjects ----
            if res == "subjects":
                if method == "GET" and len(parts) == 2:
                    bridge = get_cloud_bridge()
                    if bridge.enabled and bridge.has_session(self._study_mode, services):
                        bridge.pull_pending_async(services, self._study_mode, min_interval=15.0)
                    self._send_json(services.subjects.list_subjects(search=qs.get("search", "")))
                    return
                if method == "POST" and len(parts) == 2:
                    b = self._read_json()
                    sid = services.subjects.save_subject(
                        None, b.get("code", ""), b.get("name", ""), b.get("instructor_name", ""),
                        _parse_int(str(b.get("instructor_user_id") or "")), b.get("section_ids", []),
                    )
                    self._send_json({"id": sid}, status=201)
                    return
                if len(parts) == 3 and (sid := _parse_int(parts[2])) is not None:
                    if method == "PUT":
                        b = self._read_json()
                        services.subjects.save_subject(
                            sid, b.get("code", ""), b.get("name", ""), b.get("instructor_name", ""),
                            _parse_int(str(b.get("instructor_user_id") or "")), b.get("section_ids", []),
                        )
                        self._send_json({"ok": True})
                        return
                    if method == "DELETE":
                        services.subjects.delete_subject(sid)
                        self._send_json({"ok": True})
                        return

            # ---- Lectures ----
            if res == "lectures":
                if method == "GET" and len(parts) == 2:
                    bridge = get_cloud_bridge()
                    if bridge.enabled and bridge.has_session(self._study_mode, services):
                        bridge.pull_pending_async(services, self._study_mode, min_interval=15.0)
                    self._send_json(services.lectures.list_lectures(
                        search=qs.get("search", ""), status=qs.get("status") or None
                    ))
                    return
                if method == "POST" and len(parts) == 2:
                    lid = services.lectures.save_lecture(None, self._read_json())
                    get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json({"id": lid}, status=201)
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "quick-start":
                    lec = services.lectures.quick_start(self._read_json())
                    get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json(lec, status=201)
                    return
                if len(parts) >= 3 and (lid := _parse_int(parts[2])) is not None:
                    if method == "PUT" and len(parts) == 3:
                        services.lectures.save_lecture(lid, self._read_json())
                        self._send_json({"ok": True})
                        return
                    if method == "DELETE" and len(parts) == 3:
                        services.lectures.delete_lecture(lid)
                        self._send_json({"ok": True})
                        return
                    if method == "POST" and len(parts) == 4 and parts[3] == "start":
                        res_start = services.lectures.start_session(lid)
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                        self._send_json(res_start)
                        return
                    if method == "POST" and len(parts) == 4 and parts[3] == "close":
                        res_close = services.lectures.close_session(lid)
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                        self._send_json(res_close)
                        return
                    if method == "GET" and len(parts) == 4 and parts[3] == "excel":
                        services.auth.current_principal().require_any(P.EXPORT_EXCEL, P.RECORD_ATTENDANCE, P.VIEW_REPORTS)
                        rep = services.reports.lecture_report(lid)
                        cfg = services.settings.get_all()
                        uni = str(cfg.get("university_name") or "VAI")
                        col = str(cfg.get("college_name") or "")
                        banner = f"{uni} — {col}" if col else uni
                        with tempfile.TemporaryDirectory() as td:
                            fname = safe_xlsx_filename(rep.title)
                            out = export_report_to_excel(rep, Path(td) / fname, university_name=banner)
                            self._send_bytes(
                                out.read_bytes(),
                                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                filename=fname,
                            )
                        return
                    if method == "GET" and len(parts) == 4 and parts[3] == "print":
                        services.auth.current_principal().require_any(P.EXPORT_EXCEL, P.RECORD_ATTENDANCE, P.VIEW_REPORTS)
                        rep = services.reports.lecture_report(lid)
                        cfg = services.settings.get_all()
                        uni = str(cfg.get("university_name") or "VAI")
                        col = str(cfg.get("college_name") or "")
                        banner = f"{uni} — {col}" if col else uni
                        self._send_bytes(export_report_to_html(rep, university_name=banner).encode("utf-8"),
                                         "text/html; charset=utf-8")
                        return

            # ---- Attendance & VAI Scanner ----
            if res == "attendance":
                if method == "GET" and len(parts) == 2:
                    self._send_json(services.attendance.list_records(
                        date_from=_parse_date(qs.get("date_from")),
                        date_to=_parse_date(qs.get("date_to")),
                        subject_id=_parse_int(qs.get("subject_id")),
                        section_id=_parse_int(qs.get("section_id")),
                        status=qs.get("status") or None,
                        search=qs.get("search", ""),
                    ))
                    return
                if method == "GET" and len(parts) == 3 and parts[2] == "candidates":
                    self._send_json(services.attendance.scan_candidates())
                    return
                if method == "GET" and len(parts) == 4 and parts[2] == "session":
                    self._send_json(services.attendance.session_snapshot(_parse_int(parts[3])))
                    return
                if method == "GET" and len(parts) == 4 and parts[2] == "roster":
                    self._send_json(services.attendance.roster(_parse_int(parts[3])))
                    return
                if method == "GET" and len(parts) == 4 and parts[2] == "faces":
                    self._send_json(services.attendance.face_descriptors_for_lecture(_parse_int(parts[3])))
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "scan-face":
                    b = self._read_json()
                    lid = _parse_int(str(b.get("lecture_id") or ""))
                    r = services.attendance.record_by_face(lid, b.get("descriptor"))
                    if r.ok:
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json({
                        "outcome": r.outcome.value, "ok": r.ok, "title": r.title, "message": r.message,
                        "student": r.student, "lecture": r.lecture, "status": r.status,
                        "recorded_at": r.recorded_at,
                    })
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "mark":
                    b = self._read_json()
                    lid_m = _parse_int(str(b.get("lecture_id") or ""))
                    sid_m = _parse_int(str(b.get("student_id") or ""))
                    if lid_m is None or sid_m is None:
                        raise ValidationError("Valid lecture_id and student_id are required.")
                    res_mark = services.attendance.mark_student(
                        lid_m, sid_m, str(b.get("status", "")),
                    )
                    get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json(res_mark)
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "scan":
                    b = self._read_json()
                    lid_s = _parse_int(str(b.get("lecture_id") or ""))
                    if lid_s is None:
                        raise ValidationError("Valid lecture_id is required.")
                    r = services.attendance.record_by_fingerprint(lid_s, str(b.get("fingerprint_id") or ""))
                    if r.ok:
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json({
                        "outcome": r.outcome.value, "ok": r.ok, "title": r.title, "message": r.message,
                        "student": r.student, "lecture": r.lecture, "status": r.status,
                        "recorded_at": r.recorded_at,
                    })
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "scan-qr":
                    b = self._read_json()
                    lid = _parse_int(str(b.get("lecture_id") or ""))
                    r = services.attendance.record_by_qr(lid, str(b.get("qr_payload", "")))
                    if r.ok:
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json({
                        "outcome": r.outcome.value, "ok": r.ok, "title": r.title, "message": r.message,
                        "student": r.student, "lecture": r.lecture, "status": r.status,
                        "recorded_at": r.recorded_at,
                    })
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "scan-nfc":
                    b = self._read_json()
                    lid = _parse_int(str(b.get("lecture_id") or ""))
                    r = services.attendance.record_by_nfc(
                        lid, nfc_uid=str(b.get("nfc_uid", "")), qr_payload=str(b.get("qr_payload", "")),
                    )
                    if r.ok:
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                    self._send_json({
                        "outcome": r.outcome.value, "ok": r.ok, "title": r.title, "message": r.message,
                        "student": r.student, "lecture": r.lecture, "status": r.status,
                        "recorded_at": r.recorded_at,
                    })
                    return
                if len(parts) == 3:
                    rid = _parse_int(parts[2])
                    if rid is None:
                        raise NotFoundError("Attendance record not found.")
                    if method == "PUT":
                        services.attendance.update_status(rid, self._read_json().get("status", ""))
                        get_cloud_bridge().push_pending_async(services, self._study_mode)
                        self._send_json({"ok": True})
                        return
                    if method == "DELETE":
                        services.attendance.delete_record(rid)
                        self._send_json({"ok": True})
                        return

            # ---- Reports & Excel ----
            if res == "reports":
                if method == "GET" and len(parts) == 2:
                    key = qs.get("type", "student")
                    rep = services.reports.generate(
                        key, date_from=_parse_date(qs.get("date_from")),
                        date_to=_parse_date(qs.get("date_to")),
                        section_id=_parse_int(qs.get("section_id")),
                        subject_id=_parse_int(qs.get("subject_id")),
                    )
                    self._send_json({
                        "types": REPORT_TYPES, "key": rep.key, "title": rep.title, "subtitle": rep.subtitle,
                        "columns": rep.columns, "rows": rep.rows, "summary": rep.summary,
                    })
                    return
                if method == "GET" and len(parts) == 3 and parts[2] == "excel":
                    services.auth.current_principal().require(P.EXPORT_EXCEL)
                    key = qs.get("type", "student")
                    rep = services.reports.generate(
                        key, date_from=_parse_date(qs.get("date_from")),
                        date_to=_parse_date(qs.get("date_to")),
                        section_id=_parse_int(qs.get("section_id")),
                        subject_id=_parse_int(qs.get("subject_id")),
                    )
                    cfg = services.settings.get_all()
                    uni = str(cfg.get("university_name") or "VAI")
                    col = str(cfg.get("college_name") or "")
                    banner = f"{uni} — {col}" if col else uni
                    with tempfile.TemporaryDirectory() as td:
                        fname = safe_xlsx_filename(rep.title)
                        out = export_report_to_excel(rep, Path(td) / fname, university_name=banner)
                        self._send_bytes(
                            out.read_bytes(),
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            filename=fname,
                        )
                    return
                if method == "GET" and len(parts) == 3 and parts[2] == "excel-all":
                    services.auth.current_principal().require(P.EXPORT_EXCEL)
                    cfg = services.settings.get_all()
                    uni = str(cfg.get("university_name") or "VAI")
                    col = str(cfg.get("college_name") or "")
                    banner = f"{uni} — {col}" if col else uni
                    students = services.students.list_students()
                    sections = services.sections.list_sections()
                    subjects = services.subjects.list_subjects()
                    lectures = services.lectures.list_lectures()
                    records = services.attendance.list_records(limit=50000)
                    sheets = [
                        ("الطلبة", ["التسلسل", "الرقم الجامعي", "اسم الطالب", "القسم", "الشعبة", "الهاتف", "البريد الإلكتروني", "بطاقة NFC", "الحالة"],
                         [[idx, s["student_number"], s["full_name"], s["department"], s["section"], s["phone"], s["email"], s.get("nfc_uid") or "—", ar_entity_status(s["status"])]
                          for idx, s in enumerate(students, start=1)]),
                        ("الشعب", ["الشعبة", "القسم", "عدد الطلبة", "عدد المواد"],
                         [[s["name"], s["department"], s["students"], s["subjects"]] for s in sections]),
                        ("المواد الدراسية", ["رمز المادة", "اسم المادة", "التدريسي", "عدد الشعب", "عدد المحاضرات"],
                         [[s["code"], s["name"], s["instructor"], s["sections"], s["lectures"]] for s in subjects]),
                        ("المحاضرات", ["التاريخ", "وقت البدء", "وقت الانتهاء", "المادة", "الشعبة", "التدريسي", "القاعة", "الحاضرون", "إجمالي الطلبة", "الحالة"],
                         [[fmt_date(l["date"]), fmt_time(l["start_time"]), fmt_time(l["end_time"]), f"{l['subject_code']} — {l['subject']}", l["section"], l["instructor"], l["room"], l["attended"], l["enrolled"], ar_lecture_status(l["status"])] for l in lectures]),
                        ("سجل الحضور", ["التسلسل", "التاريخ", "الوقت", "الرقم الجامعي", "اسم الطالب", "المادة", "الشعبة", "الحضور", "طريقة التسجيل"],
                         [[idx, fmt_date(r["date"]), fmt_time(r["time"]), r["student_number"], r["student"], f"{r['subject_code']} — {r['subject']}", r["section"], ar_attendance_status(r["status"]), ar_method(r["method"])]
                          for idx, r in enumerate(records, start=1)]),
                    ]
                    with tempfile.TemporaryDirectory() as td:
                        fname = "التقرير_الشامل_VAI.xlsx"
                        out = export_full_workbook(sheets, Path(td) / fname, university_name=banner)
                        self._send_bytes(
                            out.read_bytes(),
                            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            filename=fname,
                        )
                    return

            # ---- Accounts, Roles & Audit ----
            if res == "users":
                if method == "GET" and len(parts) == 2:
                    self._send_json(services.users.list_users(
                        search=qs.get("search", ""), role_id=_parse_int(qs.get("role_id")),
                        status=qs.get("status") or None,
                    ))
                    return
                if method == "POST" and len(parts) == 2:
                    b = self._read_json()
                    rid_u = _parse_int(str(b.get("role_id") or ""))
                    if not rid_u:
                        raise ValidationError("Select a valid role.", field="role_id")
                    u = services.users.create_user(
                        b.get("name", ""), b.get("username", ""),
                        b.get("password", ""), rid_u,
                        subject_ids=b.get("subject_ids"),
                        new_subjects=b.get("new_subjects"),
                    )
                    self._send_json(u, status=201)
                    return
                if len(parts) >= 3 and (uid := _parse_int(parts[2])) is not None:
                    if method == "PUT" and len(parts) == 3:
                        b = self._read_json()
                        rid_u = _parse_int(str(b.get("role_id") or ""))
                        if not rid_u:
                            raise ValidationError("Select a valid role.", field="role_id")
                        self._send_json(services.users.update_user(
                            uid, b.get("name", ""), b.get("username", ""), rid_u,
                            new_password=(b.get("password") or "").strip() or None,
                            subject_ids=b.get("subject_ids"),
                            new_subjects=b.get("new_subjects"),
                        ))
                        return
                    if method == "POST" and len(parts) == 4 and parts[3] == "password":
                        b = self._read_json()
                        services.users.set_password(uid, b.get("password", ""), b.get("confirm", ""))
                        self._send_json({"ok": True})
                        return
                    if method == "POST" and len(parts) == 4 and parts[3] == "active":
                        b = self._read_json()
                        self._send_json(services.users.set_active(uid, bool(b.get("active"))))
                        return
                    if method == "DELETE" and len(parts) == 3:
                        services.users.delete_user(uid)
                        self._send_json({"ok": True})
                        return

            if res == "roles":
                if method == "GET" and len(parts) == 2:
                    self._send_json({"roles": services.roles.list_roles(),
                                     "permissions": services.roles.list_permissions()})
                    return
                if method == "POST" and len(parts) == 2:
                    b = self._read_json()
                    services.roles.save_role(None, b.get("name", ""), b.get("description", ""), b.get("permissions", []))
                    self._send_json({"ok": True}, status=201)
                    return
                if len(parts) == 3 and (rid := _parse_int(parts[2])) is not None:
                    if method == "PUT":
                        b = self._read_json()
                        services.roles.save_role(rid, b.get("name", ""), b.get("description", ""), b.get("permissions", []))
                        self._send_json({"ok": True})
                        return
                    if method == "DELETE":
                        services.roles.delete_role(rid)
                        self._send_json({"ok": True})
                        return

            if res == "audit" and method == "GET":
                self._send_json(services.audit.list_logs(search=qs.get("search", "")))
                return

            # ---- Settings & Backup ----
            if res == "settings":
                if method == "GET":
                    self._send_json(services.settings.get_all())
                    return
                if method == "PUT":
                    b = self._read_json()
                    res_set = services.settings.update(b)
                    get_cloud_bridge().push_settings_async(services, b, self._study_mode)
                    self._send_json(res_set)
                    return
                if method == "POST" and len(parts) == 3 and parts[2] == "cleanup":
                    b = self._read_json()
                    deleted = services.settings.cleanup_data(str(b.get("action") or ""))
                    self._send_json({"ok": True, "deleted": deleted})
                    return

            if res == "backup":
                sub = parts[2] if len(parts) > 2 else ""
                if method == "POST" and sub == "db":
                    out = services.backup.backup_database()
                    self._send_json({"file": str(out)})
                    return
                if method == "GET" and sub == "json":
                    with tempfile.TemporaryDirectory() as td:
                        out = services.backup.export_json(Path(td) / "vai_backup.json")
                        self._send_bytes(out.read_bytes(), "application/json; charset=utf-8",
                                         filename="vai_backup.json")
                    return
                if method == "POST" and sub == "import-json":
                    b = self._read_json(max_bytes=10 * 1024 * 1024)
                    with tempfile.TemporaryDirectory() as td:
                        src = Path(td) / "import.json"
                        src.write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
                        counts = services.backup.import_json(src)
                    self._send_json({"ok": True, "counts": counts})
                    return

            if res == "sync":
                sub = parts[2] if len(parts) > 2 else ""
                if method == "GET" and sub == "tenant-pull":
                    self._send_json(export_tenant_snapshot(services))
                    return
                if method == "POST" and sub == "tenant-push":
                    self._send_json(import_tenant_push(services, self._read_json()))
                    return
                if method == "GET" and sub == "status":
                    bridge = get_cloud_bridge()
                    if bridge.enabled:
                        st = services.sync.status()
                        bs = bridge.status(self._study_mode, services)
                        st.update({
                            "configured": True,
                            "preconfigured": True,
                            "cloud_url": bs["cloud_url"],
                            "last_sync_at": bs["last_sync_at"] or st.get("last_sync_at"),
                            "last_status": bs["last_status"] if bs["connected"] else ("offline" if bs["last_error"] else "ready"),
                            "last_error": bs["last_error"],
                        })
                        self._send_json(st)
                        return
                    self._send_json(services.sync.status())
                    return
                if method == "POST" and sub == "now":
                    bridge = get_cloud_bridge()
                    b = self._read_json()
                    if bridge.enabled and not (b.get("remote_url") or "").strip():
                        bridge.reset_offline_cooldown(self._study_mode)
                        self._send_json(bridge.sync_bidirectional(services, self._study_mode))
                        return
                    self._send_json(services.sync.sync_now(remote_url=(b.get("remote_url") or "").strip() or None))
                    return

            # ---- Materials & Handouts (PDF) ----
            if res == "materials":
                if method == "GET" and len(parts) == 2:
                    self._send_json(services.materials.list_materials(
                        department_id=_parse_int(qs.get("department_id")),
                        search=qs.get("search", ""),
                    ))
                    return
                if method == "POST" and len(parts) == 2:
                    b = self._read_json(max_bytes=14 * 1024 * 1024)
                    raw_b64 = str(b.get("file_b64") or "")
                    if "," in raw_b64 and raw_b64.startswith("data:"):
                        raw_b64 = raw_b64.split(",", 1)[1]
                    try:
                        content = base64.b64decode(raw_b64)
                    except Exception:
                        raise ValidationError("بيانات الملف غير صالحة.", field="file") from None
                    mat = services.materials.upload_material(
                        department_id=b.get("department_id"),
                        title=b.get("title") or "",
                        filename=b.get("filename") or "document.pdf",
                        content_bytes=content,
                        mime_type=b.get("mime_type") or "application/pdf",
                        description=b.get("description") or "",
                        subject_id=_parse_int(str(b.get("subject_id"))) if b.get("subject_id") else None,
                    )
                    self._send_json(mat, status=201)
                    return
                if len(parts) >= 3 and (mid := _parse_int(parts[2])) is not None:
                    if method == "GET" and len(parts) == 4 and parts[3] == "download":
                        fname, mime, raw = services.materials.download_material(mid)
                        self._send_bytes(raw, mime or "application/pdf", filename=fname)
                        return
                    if method == "DELETE" and len(parts) == 3:
                        services.materials.delete_material(mid)
                        self._send_json({"ok": True})
                        return

            # ---- College Accounts Platform (Developer Console) ----
            if res == "platform":
                sub = parts[2] if len(parts) > 2 else ""
                if method == "GET" and sub == "overview":
                    self._send_json(services.platform.developer_overview())
                    return
                if sub == "colleges":
                    if method == "GET" and len(parts) == 3:
                        self._send_json(services.platform.list_colleges())
                        return
                    if method == "POST" and len(parts) == 3:
                        b = self._read_json()
                        self._send_json(services.platform.create_college(
                            b.get("name", ""),
                            admin_name=b.get("admin_name", ""),
                            admin_username=b.get("admin_username", ""),
                            admin_password=b.get("admin_password", ""),
                        ), status=201)
                        return
                    if len(parts) >= 4 and (cid := _parse_int(parts[3])) is not None:
                        if method == "GET" and len(parts) == 5 and parts[4] == "details":
                            self._send_json(services.platform.college_details(cid))
                            return
                        if method == "GET" and len(parts) == 5 and parts[4] == "excel":
                            det = services.platform.college_details(cid)
                            banner, sheets = services.platform.build_college_excel_sheets(det)
                            with tempfile.TemporaryDirectory() as td:
                                fname = safe_xlsx_filename(f"بيانات_{det['college']['name']}")
                                out = export_full_workbook(sheets, Path(td) / fname, university_name=banner)
                                self._send_bytes(
                                    out.read_bytes(),
                                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    filename=fname,
                                )
                            return
                        if method == "POST" and len(parts) == 5 and parts[4] == "toggle":
                            b = self._read_json()
                            self._send_json(services.platform.set_college_active(cid, bool(b.get("active", True))))
                            return
                        if method == "PUT" and len(parts) == 4:
                            b = self._read_json()
                            self._send_json(services.platform.update_college(
                                cid,
                                name=b.get("name", ""),
                                admin_name=b.get("admin_name", ""),
                                admin_username=b.get("admin_username", ""),
                                new_password=b.get("new_password", ""),
                            ))
                            return
                        if method == "DELETE" and len(parts) == 4:
                            services.platform.delete_college(cid)
                            self._send_json({"ok": True})
                            return

            # ---- Weekly Schedules (Image + Interactive Builder) ----
            if res == "schedules":
                from app.models import Department as _Dept, Section as _Sec, Setting as _Set
                from app.services import scope as _scope
                _WEEK_DAYS = ("sun", "mon", "tue", "wed", "thu", "fri", "sat")

                def _sched_scope():
                    p = services.auth.current_principal()
                    can_edit = p.has_any(P.MANAGE_SECTIONS, P.MANAGE_LECTURES, P.MANAGE_SUBJECTS) and p.role != "Student"
                    dept_id = _parse_int(qs.get("department_id"))
                    sec_id = _parse_int(qs.get("section_id")) or 0
                    with services.db.session() as _s:
                        if p.role == "Student":
                            st = _scope.own_student(_s, p)
                            if st is None or not st.department_id:
                                return p, False, None, 0, "", ""
                            dept_id = st.department_id
                            sec_id = st.section_id or 0
                        elif dept_id is None:
                            from sqlalchemy import select as _sched_sel
                            d0 = _s.scalar(_sched_sel(_Dept.id).where(_scope.department_filter(_s, p)).order_by(_Dept.name).limit(1))
                            dept_id = d0
                        d_obj = _s.get(_Dept, dept_id) if dept_id else None
                        if d_obj is None or (p.college_id is not None and d_obj.college_id != p.college_id):
                            return p, can_edit, None, 0, "", ""
                        s_obj = _s.get(_Sec, sec_id) if sec_id else None
                        if s_obj is not None and s_obj.department_id != d_obj.id:
                            s_obj = None
                            sec_id = 0
                        return p, can_edit, d_obj.id, sec_id, d_obj.name, (s_obj.name if s_obj else "")

                def _empty_days():
                    return {dk: {"off": dk in ("fri", "sat"), "slots": []} for dk in _WEEK_DAYS}

                def _load_json_setting(s, key: str):
                    row = s.get(_Set, key)
                    if row is None:
                        return None
                    try:
                        return json.loads(row.value)
                    except Exception:
                        return None

                def _save_json_setting(s, key: str, val) -> None:
                    raw = json.dumps(val, ensure_ascii=False)
                    row = s.get(_Set, key)
                    if row is None:
                        s.add(_Set(key=key, value=raw))
                    else:
                        row.value = raw

                sub = parts[2] if len(parts) > 2 else ""
                if method == "GET" and len(parts) == 2:
                    p, can_edit, did, sid, dname, sname = _sched_scope()
                    if did is None:
                        self._send_json({"department_id": None, "section_id": 0, "days": _empty_days(), "has_image": False, "can_edit": can_edit})
                        return
                    with services.db.session() as _s:
                        data = _load_json_setting(_s, f"sched:d:{did}:s:{sid}")
                        if data is None and sid and p.role == "Student":
                            data = _load_json_setting(_s, f"sched:d:{did}:s:0")
                        meta = _load_json_setting(_s, f"sched_imgm:d:{did}:s:{sid}")
                        img_sid = sid
                        if meta is None and sid and p.role == "Student":
                            meta = _load_json_setting(_s, f"sched_imgm:d:{did}:s:0")
                            if meta is not None:
                                img_sid = 0
                    days = data.get("days") if isinstance(data, dict) and isinstance(data.get("days"), dict) else _empty_days()
                    for dk in _WEEK_DAYS:
                        days.setdefault(dk, {"off": False, "slots": []})
                    self._send_json({
                        "department_id": did,
                        "section_id": sid,
                        "department_name": dname,
                        "section_name": sname,
                        "days": days,
                        "has_image": bool(meta),
                        "image_section_id": img_sid,
                        "image_updated_at": (meta or {}).get("updated_at", ""),
                        "can_edit": can_edit,
                    })
                    return

                if method == "PUT" and len(parts) == 2:
                    p = services.auth.current_principal()
                    p.require_any(P.MANAGE_SECTIONS, P.MANAGE_LECTURES, P.MANAGE_SUBJECTS)
                    b = self._read_json()
                    did = _parse_int(b.get("department_id"))
                    sid = _parse_int(b.get("section_id")) or 0
                    if not did:
                        raise ValidationError("Select a department.")
                    raw_days = b.get("days")
                    if not isinstance(raw_days, dict):
                        raise ValidationError("Invalid schedule data.")
                    clean_days = {}
                    for dk in _WEEK_DAYS:
                        entry = raw_days.get(dk) if isinstance(raw_days.get(dk), dict) else {}
                        is_off = bool(entry.get("off"))
                        slots = []
                        if not is_off and isinstance(entry.get("slots"), list):
                            for sl in entry["slots"][:20]:
                                if not isinstance(sl, dict):
                                    continue
                                subj = str(sl.get("subject") or "").strip()[:120]
                                if not subj:
                                    continue
                                slots.append({
                                    "subject": subj,
                                    "start": str(sl.get("start") or "").strip()[:10],
                                    "end": str(sl.get("end") or "").strip()[:10],
                                    "room": str(sl.get("room") or "").strip()[:60],
                                    "instructor": str(sl.get("instructor") or "").strip()[:80],
                                })
                        clean_days[dk] = {"off": is_off, "slots": slots}
                    with services.db.session() as _s:
                        d_obj = _s.get(_Dept, did)
                        if d_obj is None or (p.college_id is not None and d_obj.college_id != p.college_id):
                            raise PermissionDeniedError("Invalid department.")
                        if sid:
                            s_obj = _s.get(_Sec, sid)
                            if s_obj is None or s_obj.department_id != did:
                                raise PermissionDeniedError("Invalid section for this department.")
                        _save_json_setting(_s, f"sched:d:{did}:s:{sid}", {"days": clean_days})
                    self._send_json({"ok": True, "days": clean_days})
                    return

                if method == "POST" and sub == "image":
                    import base64 as _b64
                    from app.utils.formatting import iraq_now as _inow
                    p = services.auth.current_principal()
                    p.require_any(P.MANAGE_SECTIONS, P.MANAGE_LECTURES, P.MANAGE_SUBJECTS)
                    b = self._read_json(max_bytes=5 * 1024 * 1024)
                    did = _parse_int(b.get("department_id"))
                    sid = _parse_int(b.get("section_id")) or 0
                    if not did:
                        raise ValidationError("Select a department.")
                    mime = str(b.get("mime_type") or "image/png").lower().strip()
                    if mime not in ("image/png", "image/jpeg", "image/jpg", "image/webp"):
                        raise ValidationError("Unsupported image format. Use PNG, JPG, or WebP.")
                    if mime == "image/jpg":
                        mime = "image/jpeg"
                    raw_b64 = str(b.get("image_b64") or "").strip()
                    if not raw_b64:
                        raise ValidationError("Image data is required.")
                    try:
                        img_bytes = _b64.b64decode(raw_b64, validate=True)
                    except Exception:
                        raise ValidationError("Invalid image data.") from None
                    if len(img_bytes) > 3_200_000:
                        raise ValidationError("حجم الصورة كبير جداً. الحد الأقصى 3.2 MB.")
                    with services.db.session() as _s:
                        d_obj = _s.get(_Dept, did)
                        if d_obj is None or (p.college_id is not None and d_obj.college_id != p.college_id):
                            raise PermissionDeniedError("Invalid department.")
                        if sid:
                            s_obj = _s.get(_Sec, sid)
                            if s_obj is None or s_obj.department_id != did:
                                raise PermissionDeniedError("Invalid section for this department.")
                        _save_json_setting(_s, f"sched_img:d:{did}:s:{sid}", {"b64": raw_b64, "mime": mime})
                        _save_json_setting(_s, f"sched_imgm:d:{did}:s:{sid}", {
                            "mime": mime,
                            "size": len(img_bytes),
                            "updated_at": _inow().strftime("%Y-%m-%d %H:%M"),
                        })
                    self._send_json({"ok": True})
                    return

                if method == "GET" and sub == "image":
                    import base64 as _b64
                    p, _can, did, sid, _dn, _sn = _sched_scope()
                    if did is None:
                        raise NotFoundError("Schedule image not found.")
                    with services.db.session() as _s:
                        obj = _load_json_setting(_s, f"sched_img:d:{did}:s:{sid}")
                        if obj is None and sid and p.role == "Student":
                            obj = _load_json_setting(_s, f"sched_img:d:{did}:s:0")
                    if not obj or not obj.get("b64"):
                        raise NotFoundError("Schedule image not found.")
                    self._send_bytes(_b64.b64decode(obj["b64"]), obj.get("mime") or "image/png")
                    return

                if method == "DELETE" and sub == "image":
                    p = services.auth.current_principal()
                    p.require_any(P.MANAGE_SECTIONS, P.MANAGE_LECTURES, P.MANAGE_SUBJECTS)
                    did = _parse_int(qs.get("department_id"))
                    sid = _parse_int(qs.get("section_id")) or 0
                    if not did:
                        raise ValidationError("Select a department.")
                    with services.db.session() as _s:
                        d_obj = _s.get(_Dept, did)
                        if d_obj is None or (p.college_id is not None and d_obj.college_id != p.college_id):
                            raise PermissionDeniedError("Invalid department.")
                        if sid:
                            s_obj = _s.get(_Sec, sid)
                            if s_obj is None or s_obj.department_id != did:
                                raise PermissionDeniedError("Invalid section for this department.")
                        for k in (f"sched_img:d:{did}:s:{sid}", f"sched_imgm:d:{did}:s:{sid}"):
                            row = _s.get(_Set, k)
                            if row is not None:
                                _s.delete(row)
                    self._send_json({"ok": True})
                    return

            if res == "telegram":
                sub = parts[2] if len(parts) > 2 else ""
                if method == "POST" and sub == "webhook":
                    if not services.telegram.is_configured():
                        raise PermissionDeniedError("Telegram webhook is not configured.")
                    expected = services.telegram.webhook_secret()
                    got = self.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
                    if not expected or not secrets.compare_digest(got.encode("utf-8"), expected.encode("utf-8")):
                        raise PermissionDeniedError("Invalid Telegram webhook secret.")
                    self._send_json(services.telegram.handle_update(self._read_json()))
                    return
                if method == "GET" and sub == "status":
                    self._send_json(services.telegram.status())
                    return
                if method == "POST" and sub == "setup-webhook":
                    b = self._read_json()
                    host = self.headers.get("Host") or ""
                    proto = "https" if (self._is_https() or (host and "localhost" not in host and not host.startswith("127."))) else "http"
                    base_url = (b.get("base_url") or (f"{proto}://{host}" if host else "")).strip()
                    self._send_json(services.telegram.setup_webhook(base_url))
                    return
                if method == "POST" and sub == "test":
                    self._send_json(services.telegram.send_test_message())
                    return
                if method == "POST" and sub == "unlink":
                    b = self._read_json()
                    services.telegram.unlink_chat(str(b.get("chat_id") or ""))
                    self._send_json({"ok": True})
                    return
                if method == "POST" and sub in ("student-link", "connect-link"):
                    p = services.auth.current_principal()
                    self._send_json(services.telegram.create_student_deeplink(p.user_id, college_id=p.college_id))
                    return

            if res == "notifications":
                sub = parts[2] if len(parts) > 2 else ""
                if method == "GET" and sub == "vapid-key":
                    self._send_json(services.notifications.public_config())
                    return
                if method == "POST" and sub == "subscribe":
                    ua = self.headers.get("User-Agent") or ""
                    self._send_json(services.notifications.subscribe(self._read_json(), user_agent=ua))
                    return
                if method == "POST" and sub == "unsubscribe":
                    b = self._read_json()
                    self._send_json(services.notifications.unsubscribe(str(b.get("endpoint") or "")))
                    return
                if method == "GET" and sub == "inbox":
                    self._send_json(services.notifications.inbox())
                    return
                if method == "POST" and sub == "read-all":
                    self._send_json(services.notifications.mark_all_read())
                    return
                if method == "GET" and sub == "sent":
                    self._send_json(services.notifications.sent_overview())
                    return
                if method == "POST" and sub == "send":
                    self._send_json(services.notifications.send_notification(self._read_json()), status=201)
                    return
                nid = _parse_int(sub)
                if nid is not None:
                    if method == "POST" and len(parts) == 4 and parts[3] == "read":
                        self._send_json(services.notifications.mark_read(nid))
                        return
                    if method == "DELETE" and len(parts) == 3:
                        self._send_json(services.notifications.delete_notification(nid))
                        return

            raise NotFoundError("Endpoint not found.")

    return VAIHandler


def make_wsgi_app(services: ServiceContainer | StudyModeRegistry):
    """Standard PEP-3333 WSGI callable backed by ``make_handler(services)`` (used on Vercel / gunicorn)."""
    handler_cls = make_handler(services)

    class _WSGIBridge(handler_cls):  # type: ignore[misc, valid-type]
        def __init__(self, environ: dict) -> None:
            try:
                clen = max(0, int(environ.get("CONTENT_LENGTH") or "0"))
            except ValueError:
                clen = 0
            stream = environ.get("wsgi.input")
            _max_wsgi = 16 * 1024 * 1024
            if clen > _max_wsgi:
                self._oversized_wsgi = True
                raw_body = b""
                clen = 0
            else:
                self._oversized_wsgi = False
                raw_body = stream.read(clen) if (stream and clen > 0) else b""
            self.rfile = io.BytesIO(raw_body)
            self.wfile = io.BytesIO()

            hdrs = Message()
            if environ.get("CONTENT_TYPE"):
                hdrs["Content-Type"] = environ["CONTENT_TYPE"]
            if clen:
                hdrs["Content-Length"] = str(clen)
            for k, v in environ.items():
                if k.startswith("HTTP_"):
                    hdrs[k[5:].replace("_", "-")] = v
            self.headers = hdrs

            self.command = (environ.get("REQUEST_METHOD") or "GET").upper()
            raw_path = (environ.get("PATH_INFO") or "/").encode("latin-1", "replace").decode("utf-8", "replace")
            safe_path = quote(raw_path, safe="/:@!$&'()*+,;=-._~")
            qs = environ.get("QUERY_STRING") or ""
            self.path = f"{safe_path}?{qs}" if qs else safe_path
            self.request_version = "HTTP/1.1"
            self.client_address = (environ.get("REMOTE_ADDR") or "127.0.0.1", 0)
            self._wsgi_status = "200 OK"
            self._wsgi_headers: list[tuple[str, str]] = []

        def send_response(self, code: int, message: str | None = None) -> None:
            phrase = message or HTTPStatus(code).phrase
            self._wsgi_status = f"{code} {phrase}"

        def send_header(self, keyword: str, value: str) -> None:
            self._wsgi_headers.append((keyword, value))

        def end_headers(self) -> None:
            pass

    def wsgi_app(environ: dict, start_response):
        bridge = _WSGIBridge(environ)
        if getattr(bridge, "_oversized_wsgi", False):
            bridge.send_response(413)
            bridge.send_header("Content-Type", "application/json; charset=utf-8")
            body = b'{"error":"Request payload exceeds maximum allowed size."}'
            bridge.send_header("Content-Length", str(len(body)))
            bridge.end_headers()
            start_response(bridge._wsgi_status, bridge._wsgi_headers)
            return [body]
        bridge._dispatch(bridge.command)
        start_response(bridge._wsgi_status, bridge._wsgi_headers)
        return [bridge.wfile.getvalue()]

    return wsgi_app


def run_server(host: str = "127.0.0.1", port: int = 8080) -> None:
    registry = StudyModeRegistry(morning=ServiceContainer(config=load_config("morning"), tokens=ContextTokenStore()))
    server = ThreadingHTTPServer((host, port), make_handler(registry))
    print(f"VAI Server running at http://{host}:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        registry.shutdown()
