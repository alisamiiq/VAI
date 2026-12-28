"""VAI Desktop — Modern Offline-First Windows App Launcher.

Runs the full VAI v1.25 backend (SQLite + local Face ID models + QR/NFC +
two-way Cloud Sync) locally on 127.0.0.1 and displays the modern UI inside
a dedicated, borderless Edge/Chrome App window with zero browser tabs.
"""
from __future__ import annotations

import ctypes
from http.server import ThreadingHTTPServer
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser

from app.core.config import _default_data_dir, load_config
from app.services.base import ContextTokenStore
from app.services.cloud_bridge import get_cloud_bridge
from app.services.container import ServiceContainer
from app.web.server import (
    StudyModeRegistry,
    enable_desktop_lifecycle,
    get_desktop_lifecycle_state,
    make_handler,
    reset_desktop_connected,
)

DEFAULT_CLOUD_APP_URL = "https://vaisystem.vercel.app"
PREFERRED_PORT = 18787
APP_USER_MODEL_ID = "VAI.Attendance.Desktop"


def _set_app_user_model_id() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except Exception:
        pass


def _probe_vai_server(port: int, timeout: float = 0.4) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/auth/status", timeout=timeout) as resp:
            if resp.status != 200:
                return False
            body = resp.read(2048).decode("utf-8", errors="ignore")
            return '"has_administrator"' in body
    except Exception:
        return False


def _find_chromium_app_runtime() -> str | None:
    candidates: list[Path] = []
    if sys.platform == "win32":
        pf86 = Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"))
        pf = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files"))
        local = Path(os.environ.get("LOCALAPPDATA", ""))
        # Prefer Microsoft Edge (pre-installed on Windows 10/11), then Google Chrome
        candidates.extend([
            pf86 / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            pf / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            local / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            pf / "Google" / "Chrome" / "Application" / "chrome.exe",
            pf86 / "Google" / "Chrome" / "Application" / "chrome.exe",
            local / "Google" / "Chrome" / "Application" / "chrome.exe",
        ])
    for c in candidates:
        if c and c.is_file():
            return str(c)
    for name in ("msedge", "chrome", "google-chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def _open_app_window(url: str, profile_dir: Path) -> subprocess.Popen | None:
    exe = _find_chromium_app_runtime()
    if not exe:
        return None
    profile_dir.mkdir(parents=True, exist_ok=True)
    args = [
        exe,
        f"--app={url}",
        f"--user-data-dir={profile_dir}",
        "--window-size=1360,860",
        "--new-window",
        "--disable-background-mode",
        "--disable-features=TranslateUI",
        "--no-first-run",
        "--no-default-browser-check",
    ]
    kwargs = {}
    if sys.platform == "win32":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return subprocess.Popen(args, **kwargs)


def _show_fallback_notice(url: str) -> None:
    if sys.platform == "win32":
        try:
            ctypes.windll.user32.MessageBoxW(
                0,
                f"يعمل نظام VAI الآن في المتصفح على:\n{url}\n\nاضغط «موافق» لإيقاف الخادم المحلي.",
                "VAI — نظام الحضور الذكي",
                0x40,
            )
            return
        except Exception:
            pass
    try:
        input(f"VAI running at {url}. Press Enter to exit...")
    except EOFError:
        pass


def main() -> int:
    _set_app_user_model_id()
    os.environ.setdefault("VAI_CLOUD_APP_URL", DEFAULT_CLOUD_APP_URL)
    # Isolate cloud-synced desktop cache from any old standalone local vai.db
    if os.environ.get("VAI_CLOUD_APP_URL") and not os.environ.get("VAI_DATABASE_URL") and not os.environ.get("DATABASE_URL"):
        _ddir = Path(os.environ.get("VAI_DATA_DIR") or _default_data_dir())
        _ddir.mkdir(parents=True, exist_ok=True)
        os.environ["VAI_DATABASE_URL"] = f"sqlite:///{(_ddir / 'vai_cloud_cache.db').as_posix()}"
    cfg = load_config("morning")
    cfg.ensure_dirs()
    profile_dir = cfg.data_dir / "desktop_profile"
    no_browser = os.environ.get("VAI_DESKTOP_NO_BROWSER") == "1"

    # Reuse existing local instance to avoid dual SQLite writers
    if not no_browser and _probe_vai_server(PREFERRED_PORT):
        url = f"http://127.0.0.1:{PREFERRED_PORT}/"
        proc = _open_app_window(url, profile_dir)
        if proc is None:
            webbrowser.open(url)
        return 0

    registry = StudyModeRegistry(
        morning=ServiceContainer(config=cfg, tokens=ContextTokenStore())
    )
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PREFERRED_PORT), make_handler(registry))
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(registry))

    port = int(server.server_address[1])
    url = f"http://127.0.0.1:{port}/"
    enable_desktop_lifecycle()
    thread = threading.Thread(target=server.serve_forever, daemon=True, name="vai-local-http")
    thread.start()

    # Wait until the local API answers (up to 8s)
    deadline = time.monotonic() + 8.0
    while time.monotonic() < deadline:
        if _probe_vai_server(port):
            break
        time.sleep(0.1)
    reset_desktop_connected()
    started_at = time.monotonic()

    stop_event = threading.Event()

    def _bg_sync_loop() -> None:
        bridge = get_cloud_bridge()
        while not stop_event.wait(30.0):
            try:
                svc = registry.get("morning")
                if bridge.enabled and bridge.has_session("morning", svc):
                    bridge.sync_bidirectional_async(svc, "morning")
            except Exception:
                pass

    sync_thread = threading.Thread(target=_bg_sync_loop, daemon=True, name="vai-bg-sync")
    sync_thread.start()

    def _handle_stop(_signum, _frame) -> None:
        stop_event.set()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _handle_stop)
        except Exception:
            pass

    try:
        if no_browser:
            print(f"VAI_DESKTOP_READY {url}", flush=True)
            while not stop_event.is_set():
                time.sleep(0.2)
            return 0

        proc = _open_app_window(url, profile_dir)
        if proc is not None:
            # Do NOT exit when msedge.exe returns immediately due to Windows Startup Boost!
            # Stay alive driven by the app window's /api/desktop-ping heartbeat & /api/desktop-bye beacon.
            while not stop_event.is_set():
                st = get_desktop_lifecycle_state()
                now_m = time.monotonic()
                if st["bye_at"] is not None and (now_m - st["bye_at"]) >= 4.0:
                    break
                if st["connected"] and (now_m - st["last_ping"]) >= 30.0:
                    break
                if not st["connected"] and (now_m - started_at) >= 90.0:
                    break
                time.sleep(0.25)
        else:
            webbrowser.open(url)
            _show_fallback_notice(url)
        return 0
    finally:
        try:
            server.shutdown()
        except Exception:
            pass
        try:
            server.server_close()
        except Exception:
            pass
        try:
            registry.shutdown()
        except Exception:
            pass


if __name__ == "__main__":
    raise SystemExit(main())
