"""WSGI entrypoint for Vercel & cloud deployments (exports ``app`` and ``application``).

Initializes the database connection lazily on the first HTTP request so static
build-time inspection on Vercel always succeeds cleanly.
"""
from __future__ import annotations

import os
import threading
from typing import Callable

from app.core.config import load_config, resolve_raw_db_url
from app.services.base import ContextTokenStore
from app.services.container import ServiceContainer
from app.web.server import StudyModeRegistry, make_wsgi_app

_lock = threading.Lock()
_wsgi_inner: Callable | None = None


def _setup_guide_response(msg: str, start_response):
    body = (
        "<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'>"
        "<title>VAI — إعداد قاعدة البيانات السحابية</title><style>body{background:#070a10;color:#f1f5f9;"
        "font-family:'Segoe UI',sans-serif;display:flex;align-items:center;justify-content:center;"
        "min-height:100vh;margin:0;padding:24px}.card{max-width:580px;background:rgba(20,27,42,.88);"
        "border:1px solid rgba(56,189,248,.42);border-radius:18px;padding:28px;line-height:1.75}"
        "code{color:#38bdf8;background:rgba(56,189,248,.12);padding:2px 7px;border-radius:6px}</style>"
        "</head><body><div class='card'><h2>VAI — بقي ربط قاعدة البيانات على Vercel</h2>"
        "<p>تم رفع وتشغيل واجهة الخادم بنجاح! لحفظ بيانات الحضور والحسابات بشكل دائم بين الأجهزة:</p><ol>"
        "<li>من لوحة تحكم مشروعك في <b>Vercel</b> افتح تبويب <b>Storage</b> واضغط <b>Create Database</b> ثم اختر <b>Neon (Serverless Postgres)</b> واربطها بالمشروع (سيُضاف <code>DATABASE_URL</code> تلقائيًا).</li>"
        "<li>من <b>Settings → Environment Variables</b> أضف متغيرًا باسم <code>AUTH_SECRET</code> بقيمة نص سري عشوائي طويل.</li>"
        "<li>من تبويب <b>Deployments</b> اضغط <b>Redeploy</b> ليعمل النظام بالكامل فورًا.</li></ol>"
        f"<p style='color:#94a3b8;font-size:12px'>{msg}</p></div></body></html>"
    ).encode("utf-8")
    start_response("503 Service Unavailable", [
        ("Content-Type", "text/html; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Cache-Control", "no-store"),
    ])
    return [body]


def application(environ: dict, start_response):
    global _wsgi_inner
    if os.environ.get("VERCEL") and not resolve_raw_db_url():
        return _setup_guide_response("DATABASE_URL / POSTGRES_URL is not set yet in Vercel Environment Variables.", start_response)
    if _wsgi_inner is None:
        with _lock:
            if _wsgi_inner is None:
                try:
                    registry = StudyModeRegistry(
                        morning=ServiceContainer(config=load_config("morning"), tokens=ContextTokenStore())
                    )
                    _wsgi_inner = make_wsgi_app(registry)
                except Exception as exc:
                    return _setup_guide_response(f"Database connection error: {exc}", start_response)
    return _wsgi_inner(environ, start_response)


app = application
