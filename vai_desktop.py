"""VAI Desktop — Modern Offline-First Windows App Launcher.

Runs the full VAI v1.25 backend (SQLite + local Face ID models + QR/NFC +
two-way Cloud Sync) locally on 127.0.0.1 and displays the modern UI inside
a dedicated, borderless Edge/Chrome App window with zero browser tabs.
"""
from __future__ import annotations

import ctypes
from http.server import ThreadingHTTPServer
import json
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

DEFAULT_CLOUD_APP_URL = "https://vaisystem.vercel.app"
PREFERRED_PORT = 18787
APP_USER_MODEL_ID = "VAI.Attendance.Desktop"

_LOOPBACK_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _set_app_user_model_id() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
    except Exception:
        pass


def _acquire_single_instance_mutex(name: str):
    if sys.platform != "win32":
        return True, None
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, name)
        already_exists = kernel32.GetLastError() == 183
        return (not already_exists), handle
    except Exception:
        return True, None


def _focus_existing_vai_window(wait_seconds: float = 0.0) -> bool:
    if sys.platform != "win32":
        return False
    user32 = ctypes.windll.user32
    EnumProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    deadline = time.monotonic() + max(0.0, wait_seconds)
    while True:
        found: list[int] = []

        def _cb(hwnd, _lparam):
            try:
                if not user32.IsWindowVisible(hwnd):
                    return True
                cls_buf = ctypes.create_unicode_buffer(64)
                user32.GetClassNameW(hwnd, cls_buf, 64)
                if "Chrome_WidgetWin" not in cls_buf.value:
                    return True
                n = user32.GetWindowTextLengthW(hwnd)
                if n <= 0:
                    return True
                t_buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, t_buf, n + 1)
                if "VAI" in t_buf.value and "تثبيت نظام VAI" not in t_buf.value:
                    found.append(hwnd)
            except Exception:
                pass
            return True

        user32.EnumWindows(EnumProc(_cb), 0)
        if found:
            try:
                user32.ShowWindow(found[0], 9)  # SW_RESTORE
                user32.SetForegroundWindow(found[0])
                return True
            except Exception:
                return False
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.15)


def _probe_vai_server(port: int, timeout: float = 0.4) -> bool:
    try:
        with _LOOPBACK_OPENER.open(f"http://127.0.0.1:{port}/api/auth/status", timeout=timeout) as resp:
            if resp.status != 200:
                return False
            body = resp.read(2048).decode("utf-8", errors="ignore")
            return '"has_administrator"' in body
    except Exception:
        return False


def _prepare_edge_profile(profile_dir: Path, *, clear_sessions: bool = True) -> None:
    """Pre-seed Edge/Chrome profile to suppress Welcome/Sync/Import/Crash-Restore popups."""
    default_dir = profile_dir / "Default"
    default_dir.mkdir(parents=True, exist_ok=True)
    try:
        (profile_dir / "First Run").touch(exist_ok=True)
    except Exception:
        pass
    if clear_sessions:
        for rel in ("Sessions", "Current Session", "Current Tabs", "Last Session", "Last Tabs"):
            p = default_dir / rel
            try:
                if p.is_dir():
                    shutil.rmtree(p, ignore_errors=True)
                elif p.is_file():
                    p.unlink(missing_ok=True)
            except Exception:
                pass
    prefs_path = default_dir / "Preferences"
    prefs: dict = {}
    if prefs_path.is_file():
        try:
            loaded = json.loads(prefs_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                prefs = loaded
        except Exception:
            prefs = {}
    prefs.setdefault("profile", {}).update({"exit_type": "Normal", "exited_cleanly": True})
    prefs.setdefault("browser", {}).update({
        "has_seen_welcome_page": True,
        "check_default_browser": False,
        "show_hub_popup_on_hover": False,
    })
    prefs.setdefault("session", {}).update({"restore_on_startup": 4})
    prefs["first_run_tabs"] = []
    prefs.setdefault("signin", {}).update({"allowed": False, "allowed_on_next_startup": False})
    prefs.setdefault("sync_promo", {}).update({"show_on_first_run_allowed": False})
    prefs.setdefault("edge", {}).update({"first_run_experience_completed": True})
    try:
        prefs_path.write_text(json.dumps(prefs, ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass


def _find_chromium_app_runtime() -> str | None:
    candidates: list[Path] = []
    if sys.platform == "win32":
        pf86 = Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"))
        pf = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files"))
        local = Path(os.environ.get("LOCALAPPDATA", ""))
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
    _prepare_edge_profile(profile_dir, clear_sessions=True)
    args = [
        exe,
        f"--app={url}",
        f"--user-data-dir={profile_dir}",
        "--window-size=1360,860",
        "--proxy-bypass-list=127.0.0.1;localhost",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-sync",
        "--disable-extensions",
        "--disable-default-apps",
        "--disable-background-mode",
        "--disable-background-networking",
        "--disable-component-update",
        "--disable-session-crashed-bubble",
        "--hide-crash-restore-bubble",
        "--disable-features=TranslateUI,msEdgeFRE,msEdgeFre,msImplicitSignIn,msAutoImportOnFirstRun,msEdgeSidebarV2,msEdgeShoppingAssistant,msEdgeWorkspaces,EdgeCollections",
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
    no_browser = os.environ.get("VAI_DESKTOP_NO_BROWSER") == "1"

    # Acquire Win32 single-instance mutex BEFORE importing SQLAlchemy / app.*
    # so accidental double-clicks exit or focus immediately in <10ms.
    _mutex_handle = None
    if not no_browser:
        is_primary, _mutex_handle = _acquire_single_instance_mutex("Local\\VAI_Desktop_SingleInstance")
        if not is_primary:
            if not _focus_existing_vai_window(wait_seconds=4.0):
                if _probe_vai_server(PREFERRED_PORT):
                    # Existing backend is up but window was closed; reopen cleanly
                    local_base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
                    _open_app_window(f"http://127.0.0.1:{PREFERRED_PORT}/", Path(local_base) / "VAI" / "desktop_profile")
            return 0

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

    os.environ.setdefault("VAI_CLOUD_APP_URL", DEFAULT_CLOUD_APP_URL)
    # Isolate cloud-synced desktop cache (separate Morning & Evening SQLite DBs)
    if os.environ.get("VAI_CLOUD_APP_URL") and not os.environ.get("VAI_DATABASE_URL") and not os.environ.get("DATABASE_URL"):
        _ddir = Path(os.environ.get("VAI_DATA_DIR") or _default_data_dir())
        _ddir.mkdir(parents=True, exist_ok=True)
        os.environ["VAI_DATABASE_URL"] = f"sqlite:///{(_ddir / 'vai_cloud_cache.db').as_posix()}"
        os.environ.setdefault(
            "VAI_EVENING_DATABASE_URL",
            f"sqlite:///{(_ddir / 'vai_cloud_cache_evening.db').as_posix()}",
        )

    cfg = load_config("morning")
    cfg.ensure_dirs()
    profile_dir = cfg.data_dir / "desktop_profile"

    # Extra safeguard: reuse existing local server if reachable on preferred port
    if not no_browser and _probe_vai_server(PREFERRED_PORT):
        if not _focus_existing_vai_window(wait_seconds=0.5):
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
        time.sleep(0.08)
    reset_desktop_connected()
    started_at = time.monotonic()

    stop_event = threading.Event()

    def _bg_sync_loop() -> None:
        bridge = get_cloud_bridge()
        while not stop_event.wait(30.0):
            if not bridge.enabled:
                continue
            for mode in ("morning", "evening"):
                try:
                    if bridge.has_session(mode):
                        svc = registry.get(mode)
                        bridge.sync_bidirectional_async(svc, mode)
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
            # Stay alive driven by the app window's /api/desktop-ping heartbeat & /api/desktop-bye beacon.
            # Tolerates F5 reloads (12s bye grace) and Chromium's 60s minimized timer throttling (300s idle).
            while not stop_event.is_set():
                st = get_desktop_lifecycle_state()
                now_m = time.monotonic()
                if st["bye_at"] is not None and (now_m - st["bye_at"]) >= 12.0:
                    break
                if st["connected"] and (now_m - st["last_ping"]) >= 300.0:
                    break
                if not st["connected"] and (now_m - started_at) >= 120.0:
                    break
                time.sleep(0.25)
        else:
            webbrowser.open(url)
            _show_fallback_notice(url)
        return 0
    finally:
        # Best-effort final push of any unsynced offline changes before shutdown
        try:
            bridge = get_cloud_bridge()
            if bridge.enabled:
                for mode in ("morning", "evening"):
                    try:
                        svc = registry.get(mode)
                        if bridge.has_session(mode, svc):
                            bridge.push_now(svc, mode, timeout=2.5)
                    except Exception:
                        pass
        except Exception:
            pass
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
        if _mutex_handle and sys.platform == "win32":
            try:
                ctypes.windll.kernel32.CloseHandle(_mutex_handle)
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
