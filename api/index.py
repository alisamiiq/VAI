"""Vercel Serverless Python entrypoint for VAI — Verified Attendance Intelligence.

Connects to Cloud PostgreSQL via ``DATABASE_URL`` (e.g. Vercel Neon / Supabase)
so all devices share a single real-time database with full Argon2id + RBAC.
"""
from __future__ import annotations

import os
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.base import ContextTokenStore  # noqa: E402
from app.services.container import ServiceContainer  # noqa: E402
from app.web.server import make_handler  # noqa: E402

_HANDLER_CLS: type[BaseHTTPRequestHandler] | None = None
_BOOT_ERROR: str | None = None

if os.environ.get("VERCEL") and not (os.environ.get("DATABASE_URL") or os.environ.get("VAI_DATABASE_URL")):
    _BOOT_ERROR = (
        "DATABASE_URL is not configured on Vercel. "
        "Add a Cloud PostgreSQL database (e.g. Neon / Supabase from Vercel Storage) "
        "and set AUTH_SECRET in Vercel Project -> Settings -> Environment Variables, then Redeploy."
    )
else:
    try:
        _services = ServiceContainer(tokens=ContextTokenStore())
        _HANDLER_CLS = make_handler(_services)
    except Exception as exc:  # pragma: no cover - cloud misconfiguration guard
        _BOOT_ERROR = f"Failed to connect to database: {exc}"


if _HANDLER_CLS is not None:
    class handler(_HANDLER_CLS):  # type: ignore[misc, valid-type]
        pass
else:
    class handler(BaseHTTPRequestHandler):  # type: ignore[no-redef]
        def _reply(self) -> None:
            msg = _BOOT_ERROR or "Configuration required."
            html = (
                "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'>"
                "<title>VAI Cloud Setup</title><style>body{background:#070a10;color:#f1f5f9;"
                "font-family:'Segoe UI',sans-serif;display:flex;align-items:center;justify-content:center;"
                "min-height:100vh;margin:0;padding:24px}.card{max-width:560px;background:rgba(20,27,42,.85);"
                "border:1px solid rgba(56,189,248,.4);border-radius:18px;padding:28px;line-height:1.7}"
                "code{color:#38bdf8;background:rgba(56,189,248,.12);padding:2px 6px;border-radius:6px}</style>"
                "</head><body><div class='card'><h2>VAI — إعداد قاعدة البيانات السحابية على Vercel</h2>"
                "<p>لتشغيل النظام عبر الإنترنت وحفظ البيانات بشكل دائم بين جميع الأجهزة:</p><ol>"
                "<li>من لوحة تحكم مشروعك في <b>Vercel</b> افتح تبويب <b>Storage</b> وأنشئ قاعدة <b>Neon Postgres</b> (مجانية) واربطها بالمشروع (سيُضاف <code>DATABASE_URL</code> تلقائيًا).</li>"
                "<li>من <b>Settings → Environment Variables</b> أضف متغير <code>AUTH_SECRET</code> بقيمة عشوائية طويلة.</li>"
                "<li>اضغط <b>Redeploy</b> ليعمل النظام فورًا.</li></ol><p style='color:#94a3b8;font-size:12px'>"
                f"{msg}</p></div></body></html>"
            ).encode("utf-8")
            self.send_response(503)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)

        def do_GET(self) -> None:
            self._reply()

        def do_POST(self) -> None:
            self._reply()
