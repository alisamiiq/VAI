"""VAI Luxury Animated Installer — Builds single-file dist/VAI_Setup.exe.

Features:
- Bespoke dark-glass animated RTL Arabic installer UI in a dedicated
  Edge/Chrome App window (zero generic wizard chrome!).
- Extracts bundled VAI_app.zip (full v1.25 + local Face ID models + HTTPS
  cloud bridge to https://vaisystem.vercel.app) into %LOCALAPPDATA%\\VAI\\App.
- Optional Desktop shortcut, Start Menu shortcut, Auto-Launch toggle, and
  proper Windows Apps & Features uninstaller registration.
- Full developer credit: علي سامي Developed by Ali Sami.
"""
from __future__ import annotations

import ctypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile

APP_VERSION = "1.25"
CLOUD_URL_DISPLAY = "vaisystem.vercel.app"
CREDIT_TEXT = "علي سامي Developed by Ali Sami"
PREFERRED_INSTALLER_PORT = 18799


def _bundle_dir() -> Path:
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        return Path(meipass)
    return Path(__file__).resolve().parent


def _default_install_dir() -> Path:
    override = os.environ.get("VAI_INSTALLER_TEST_DIR", "").strip()
    if override:
        return Path(override)
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
    return Path(base) / "VAI" / "App"


def _find_zip_path() -> Path:
    b = _bundle_dir()
    for p in (b / "VAI_app.zip", b / "build" / "VAI_app.zip"):
        if p.is_file():
            return p
    return b / "VAI_app.zip"


def _find_icon_path() -> Path | None:
    b = _bundle_dir()
    for p in (b / "vai-icon.ico", b / "app" / "web" / "static" / "vai-icon.ico"):
        if p.is_file():
            return p
    return None


def _ps_quote(s: str) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def _notify_shell_desktop_refresh(desktop_dirs: list[Path]) -> None:
    if sys.platform != "win32":
        return
    try:
        shell32 = ctypes.windll.shell32
        # SHCNE_ASSOCCHANGED | SHCNF_IDLIST
        shell32.SHChangeNotify(0x08000000, 0x0000, None, None)
        for d in desktop_dirs:
            # SHCNE_UPDATEDIR | SHCNF_PATHW
            shell32.SHChangeNotify(0x00001000, 0x0005, str(d), None)
    except Exception:
        pass


def _resolve_desktop_dirs() -> list[Path]:
    dirs: list[Path] = []
    seen: set[str] = set()

    def _add(raw: str | Path | None) -> None:
        if not raw:
            return
        try:
            p = Path(raw)
            if not p.is_dir():
                return
            key = str(p.resolve()).lower()
            if key not in seen:
                seen.add(key)
                dirs.append(p)
        except Exception:
            pass

    if sys.platform == "win32":
        # 1. Shell Desktop folder (handles OneDrive Desktop redirection cleanly!)
        try:
            buf = ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 0x0010, None, 0, buf) == 0:
                _add(buf.value)
        except Exception:
            pass
    # 2. OneDrive Desktop (if present) and local %USERPROFILE%\Desktop
    od = os.environ.get("OneDrive") or os.environ.get("OneDriveConsumer") or os.environ.get("OneDriveCommercial")
    if od:
        _add(Path(od) / "Desktop")
    up = os.environ.get("USERPROFILE") or str(Path.home())
    _add(Path(up) / "Desktop")
    return dirs


def _create_shortcuts_and_uninstall(install_dir: Path, desktop_sc: bool, start_sc: bool) -> None:
    if os.environ.get("VAI_INSTALLER_TEST_DIR"):
        return  # Keep automated tests 100% isolated from real Desktop/Registry
    if sys.platform != "win32":
        return

    exe_path = install_dir / "VAI.exe"
    icon_loc = f"{exe_path},0"
    desktop_dirs = _resolve_desktop_dirs() if desktop_sc else []

    # Write clean uninstaller script (preserves user's %LOCALAPPDATA%\VAI\vai_cloud_cache.db!)
    uninst_ps1 = install_dir / "uninstall.ps1"
    uninst_ps1.write_text(
        f"""
$ErrorActionPreference = 'SilentlyContinue'
Stop-Process -Name 'VAI' -Force -ErrorAction SilentlyContinue
Start-Sleep -Milliseconds 400
$desks = @(
  [Environment]::GetFolderPath('Desktop'),
  (Join-Path $env:USERPROFILE 'Desktop')
) | Where-Object {{ $_ -and (Test-Path $_) }} | Select-Object -Unique
foreach ($dk in $desks) {{
  $lnk = Join-Path $dk 'VAI.lnk'
  if (Test-Path $lnk) {{ Remove-Item $lnk -Force }}
}}
$smDir = Join-Path ([Environment]::GetFolderPath('Programs')) 'VAI'
if (Test-Path $smDir) {{ Remove-Item $smDir -Recurse -Force }}
Remove-Item 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\VAI' -Force
$appDir = {_ps_quote(str(install_dir))}
Start-Process cmd.exe -ArgumentList ('/c ping -n 3 127.0.0.1 >nul & rmdir /s /q "' + $appDir + '"') -WindowStyle Hidden
""".strip() + "\n",
        encoding="utf-8-sig",
    )

    lines = ["$ws = New-Object -ComObject WScript.Shell"]
    if desktop_sc:
        if desktop_dirs:
            for d_path in desktop_dirs:
                lines.append(f"$d = Join-Path {_ps_quote(str(d_path))} 'VAI.lnk'")
                lines.append("$s = $ws.CreateShortcut($d)")
                lines.append(f"$s.TargetPath = {_ps_quote(str(exe_path))}")
                lines.append(f"$s.WorkingDirectory = {_ps_quote(str(install_dir))}")
                lines.append(f"$s.IconLocation = {_ps_quote(icon_loc)}")
                lines.append("$s.Description = 'VAI — نظام الحضور الذكي'")
                lines.append("$s.Save()")
        else:
            lines.append("$d = Join-Path ([Environment]::GetFolderPath('Desktop')) 'VAI.lnk'")
            lines.append("$s = $ws.CreateShortcut($d)")
            lines.append(f"$s.TargetPath = {_ps_quote(str(exe_path))}")
            lines.append(f"$s.WorkingDirectory = {_ps_quote(str(install_dir))}")
            lines.append(f"$s.IconLocation = {_ps_quote(icon_loc)}")
            lines.append("$s.Description = 'VAI — نظام الحضور الذكي'")
            lines.append("$s.Save()")
    if start_sc:
        lines.append("$sm = Join-Path ([Environment]::GetFolderPath('Programs')) 'VAI'")
        lines.append("New-Item -ItemType Directory -Force -Path $sm | Out-Null")
        lines.append("$l = Join-Path $sm 'VAI.lnk'")
        lines.append("$s2 = $ws.CreateShortcut($l)")
        lines.append(f"$s2.TargetPath = {_ps_quote(str(exe_path))}")
        lines.append(f"$s2.WorkingDirectory = {_ps_quote(str(install_dir))}")
        lines.append(f"$s2.IconLocation = {_ps_quote(icon_loc)}")
        lines.append("$s2.Description = 'VAI — نظام الحضور الذكي'")
        lines.append("$s2.Save()")

    uninst_cmd = f'powershell.exe -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "{uninst_ps1}"'
    lines.extend([
        "$reg = 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\VAI'",
        "New-Item -Path $reg -Force | Out-Null",
        "Set-ItemProperty -Path $reg -Name 'DisplayName' -Value 'VAI — نظام الحضور الذكي'",
        f"Set-ItemProperty -Path $reg -Name 'DisplayVersion' -Value {_ps_quote(APP_VERSION)}",
        f"Set-ItemProperty -Path $reg -Name 'Publisher' -Value {_ps_quote(CREDIT_TEXT)}",
        f"Set-ItemProperty -Path $reg -Name 'InstallLocation' -Value {_ps_quote(str(install_dir))}",
        f"Set-ItemProperty -Path $reg -Name 'DisplayIcon' -Value {_ps_quote(icon_loc)}",
        f"Set-ItemProperty -Path $reg -Name 'UninstallString' -Value {_ps_quote(uninst_cmd)}",
        "Set-ItemProperty -Path $reg -Name 'NoModify' -Type DWord -Value 1",
        "Set-ItemProperty -Path $reg -Name 'NoRepair' -Type DWord -Value 1",
    ])

    # Run via temporary UTF-8 BOM .ps1 file so Arabic descriptions & paths are NEVER corrupted
    tmp_ps1 = Path(tempfile.gettempdir()) / f"vai_setup_shortcuts_{os.getpid()}.ps1"
    try:
        tmp_ps1.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(tmp_ps1)],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    finally:
        try:
            tmp_ps1.unlink(missing_ok=True)
        except Exception:
            pass

    # Fallback using WSH/VBScript if PowerShell policy blocked creation of VAI.lnk
    if desktop_sc and desktop_dirs and not (desktop_dirs[0] / "VAI.lnk").is_file():
        def _vbs_q(val: str) -> str:
            return '"' + str(val).replace('"', '""') + '"'
        vbs_lines = ['Set ws = CreateObject("WScript.Shell")']
        for d_path in desktop_dirs:
            lnk_p = d_path / "VAI.lnk"
            vbs_lines.extend([
                f"Set sc = ws.CreateShortcut({_vbs_q(str(lnk_p))})",
                f"sc.TargetPath = {_vbs_q(str(exe_path))}",
                f"sc.WorkingDirectory = {_vbs_q(str(install_dir))}",
                f"sc.IconLocation = {_vbs_q(icon_loc)}",
                'sc.Description = "VAI - Smart Attendance System"',
                "sc.Save",
            ])
        tmp_vbs = Path(tempfile.gettempdir()) / f"vai_setup_shortcuts_{os.getpid()}.vbs"
        try:
            tmp_vbs.write_text("\r\n".join(vbs_lines) + "\r\n", encoding="utf-16")
            subprocess.run(
                ["cscript.exe", "//nologo", str(tmp_vbs)],
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
        finally:
            try:
                tmp_vbs.unlink(missing_ok=True)
            except Exception:
                pass

    if desktop_dirs:
        _notify_shell_desktop_refresh(desktop_dirs)


class InstallerState:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.phase = "idle"  # idle | running | done | error
        self.step = 0        # 0..4
        self.percent = 0
        self.files_done = 0
        self.files_total = 0
        self.message = ""
        self.error = ""
        self.install_dir = str(_default_install_dir())
        self.auto_launch = True
        self.launched = False
        self.started_at = time.monotonic()
        self.connected = False
        self.last_ping_at: float | None = None
        self.bye_at: float | None = None

    def mark_alive(self) -> None:
        with self.lock:
            self.connected = True
            self.last_ping_at = time.monotonic()
            self.bye_at = None

    def mark_bye(self) -> None:
        with self.lock:
            self.bye_at = time.monotonic()

    def lifecycle(self) -> dict:
        with self.lock:
            return {
                "phase": self.phase,
                "started_at": self.started_at,
                "connected": self.connected,
                "last_ping_at": self.last_ping_at,
                "bye_at": self.bye_at,
            }

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "phase": self.phase,
                "step": self.step,
                "percent": self.percent,
                "files_done": self.files_done,
                "files_total": self.files_total,
                "message": self.message,
                "error": self.error,
                "install_dir": self.install_dir,
                "auto_launch": self.auto_launch,
                "version": APP_VERSION,
                "cloud_url": CLOUD_URL_DISPLAY,
            }

    def update(self, **kw) -> None:
        with self.lock:
            for k, v in kw.items():
                setattr(self, k, v)


def _run_install_worker(state: InstallerState, desktop_sc: bool, start_sc: bool, auto_launch: bool) -> None:
    install_dir = Path(state.install_dir)
    zip_path = _find_zip_path()
    try:
        state.update(phase="running", step=1, percent=6, message="تجهيز مسار التثبيت وإغلاق أي نسخة سابقة...", auto_launch=auto_launch)
        if sys.platform == "win32" and not os.environ.get("VAI_INSTALLER_TEST_DIR"):
            subprocess.run(
                ["taskkill", "/F", "/IM", "VAI.exe"],
                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            time.sleep(0.35)
        if install_dir.exists():
            # Preserve nothing inside App (user DB lives separately in %LOCALAPPDATA%\VAI\vai_cloud_cache.db)
            last_exc = None
            for _attempt in range(5):
                try:
                    shutil.rmtree(install_dir)
                    last_exc = None
                    break
                except OSError as exc:
                    last_exc = exc
                    time.sleep(0.35)
            if last_exc is not None and install_dir.exists():
                raise RuntimeError("تعذر استبدال ملفات النسخة السابقة لأن أحد الملفات قيد الاستخدام. يرجى إغلاق تطبيق VAI ثم إعادة المحاولة.") from last_exc
        install_dir.mkdir(parents=True, exist_ok=True)
        time.sleep(0.25)

        if not zip_path.is_file():
            raise FileNotFoundError(f"ملف الحزمة غير موجود: {zip_path.name}")

        state.update(step=2, percent=14, message="استخراج ملفات النظام ومحرك بصمة الوجه المحلي...")
        with zipfile.ZipFile(zip_path, "r") as zf:
            members = [m for m in zf.infolist() if not m.is_dir()]
            total = max(1, len(members))
            state.update(files_total=total, files_done=0)
            target_root = install_dir.resolve()
            for idx, info in enumerate(members, start=1):
                dest = (target_root / info.filename).resolve()
                if not str(dest).startswith(str(target_root)):
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info, "r") as src, dest.open("wb") as dst:
                    shutil.copyfileobj(src, dst, length=1024 * 128)
                if idx % 10 == 0 or idx == total:
                    pct = 14 + int(68 * (idx / total))
                    state.update(files_done=idx, percent=pct)

        state.update(step=3, percent=86, message="إنشاء اختصارات سطح المكتب وقائمة ابدأ...")
        time.sleep(0.25)
        _create_shortcuts_and_uninstall(install_dir, desktop_sc=desktop_sc, start_sc=start_sc)

        state.update(step=4, percent=95, message="تسجيل التطبيق والتحقق من الجاهزية...")
        time.sleep(0.35)
        exe_path = install_dir / "VAI.exe"
        if not exe_path.is_file():
            raise RuntimeError("لم يتم العثور على ملف VAI.exe بعد الاستخراج.")

        state.update(phase="done", step=4, percent=100, message="تم التثبيت بنجاح!")
    except Exception as exc:
        state.update(phase="error", error=str(exc), message="حدث خطأ أثناء التثبيت.")


def _launch_installed_app(install_dir: Path) -> bool:
    exe_path = install_dir / "VAI.exe"
    if not exe_path.is_file():
        return False
    clean_env = os.environ.copy()
    for key in list(clean_env.keys()):
        ku = key.upper()
        if ku in ("_MEIPASS", "_MEIPASS2", "TCL_LIBRARY", "TK_LIBRARY", "PYTHONHOME", "PYTHONPATH") or ku.startswith("_PYI_"):
            clean_env.pop(key, None)
    kwargs: dict = {"cwd": str(install_dir), "env": clean_env}
    if sys.platform == "win32":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    subprocess.Popen([str(exe_path)], **kwargs)
    return True


_INSTALLER_HTML = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>مثبّت نظام VAI — الإصدار {APP_VERSION}</title>
<style>
  :root {{
    --bg: #050811;
    --glass: rgba(16, 23, 39, 0.78);
    --border: rgba(148, 163, 184, 0.16);
    --text: #f8fafc;
    --muted: #94a3b8;
    --cyan: #38bdf8;
    --indigo: #6366f1;
    --violet: #8b5cf6;
    --emerald: #34d399;
    --danger: #f87171;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Tahoma, system-ui, sans-serif; }}
  html, body {{
    width: 100%; height: 100%; overflow: hidden;
    background: var(--bg); color: var(--text);
    display: flex; align-items: center; justify-content: center;
    user-select: none;
  }}
  /* Animated Aurora Backdrop */
  .aurora {{ position: fixed; inset: 0; overflow: hidden; pointer-events: none; z-index: 0; }}
  .orb {{
    position: absolute; border-radius: 50%; filter: blur(85px); opacity: 0.42;
    animation: drift 14s ease-in-out infinite alternate;
  }}
  .orb-1 {{ width: 380px; height: 380px; background: radial-gradient(circle, #38bdf8, transparent 70%); top: -110px; right: -80px; }}
  .orb-2 {{ width: 360px; height: 360px; background: radial-gradient(circle, #6366f1, transparent 70%); bottom: -120px; left: -90px; animation-duration: 17s; animation-delay: -4s; }}
  .orb-3 {{ width: 260px; height: 260px; background: radial-gradient(circle, #8b5cf6, transparent 70%); top: 38%; left: 42%; opacity: 0.24; animation-duration: 20s; }}
  @keyframes drift {{
    0% {{ transform: translate(0, 0) scale(1); }}
    100% {{ transform: translate(32px, -26px) scale(1.12); }}
  }}
  .particles {{ position: fixed; inset: 0; pointer-events: none; z-index: 1; }}
  .spark {{
    position: absolute; width: 3px; height: 3px; border-radius: 50%;
    background: rgba(56, 189, 248, 0.7);
    box-shadow: 0 0 8px rgba(56, 189, 248, 0.8);
    animation: rise linear infinite; opacity: 0;
  }}
  @keyframes rise {{
    0% {{ transform: translateY(105vh) scale(0.6); opacity: 0; }}
    20% {{ opacity: 0.75; }}
    80% {{ opacity: 0.35; }}
    100% {{ transform: translateY(-10vh) scale(1.2); opacity: 0; }}
  }}
  /* Main Glass Card */
  .shell {{
    position: relative; z-index: 5;
    width: min(680px, calc(100vw - 36px));
    background: var(--glass);
    backdrop-filter: blur(28px) saturate(165%);
    -webkit-backdrop-filter: blur(28px) saturate(165%);
    border: 1px solid var(--border);
    border-radius: 26px;
    padding: 32px 34px 22px;
    box-shadow: 0 32px 80px rgba(0, 0, 0, 0.58), inset 0 1px 0 rgba(255, 255, 255, 0.14);
    animation: cardIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) both;
  }}
  @keyframes cardIn {{
    from {{ opacity: 0; transform: translateY(18px) scale(0.97); }}
    to {{ opacity: 1; transform: translateY(0) scale(1); }}
  }}
  /* Animated Brand Hero */
  .hero {{ display: flex; flex-direction: column; align-items: center; text-align: center; margin-bottom: 22px; }}
  .logo-wrap {{
    position: relative; width: 98px; height: 98px;
    display: flex; align-items: center; justify-content: center;
    margin-bottom: 14px;
  }}
  .logo-halo {{
    position: absolute; inset: 0; border-radius: 28px;
    background: linear-gradient(135deg, rgba(56,189,248,0.22), rgba(99,102,241,0.22));
    border: 1px solid rgba(56,189,248,0.42);
    box-shadow: 0 0 38px rgba(56,189,248,0.26);
    animation: pulseHalo 3.2s ease-in-out infinite;
  }}
  .logo-ring {{
    position: absolute; inset: -6px; border-radius: 32px;
    background: conic-gradient(from 0deg, transparent 0deg, rgba(56,189,248,0.85) 70deg, rgba(99,102,241,0.8) 140deg, transparent 210deg);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
    -webkit-mask-composite: xor; mask-composite: exclude;
    padding: 2px; animation: spinRing 6s linear infinite;
  }}
  @keyframes spinRing {{ to {{ transform: rotate(360deg); }} }}
  @keyframes pulseHalo {{
    0%, 100% {{ box-shadow: 0 0 28px rgba(56,189,248,0.22); }}
    50% {{ box-shadow: 0 0 48px rgba(99,102,241,0.38); }}
  }}
  .title {{ font-size: 24px; font-weight: 800; letter-spacing: 0; margin-bottom: 6px; }}
  .pill-row {{ display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin-top: 4px; }}
  .pill {{
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 11.5px; font-weight: 600; padding: 4px 11px; border-radius: 999px;
    background: rgba(56,189,248,0.12); border: 1px solid rgba(56,189,248,0.3); color: #7dd3fc;
  }}
  .pill.green {{ background: rgba(52,211,153,0.11); border-color: rgba(52,211,153,0.3); color: #6ee7b7; }}
  .dot-live {{ width: 7px; height: 7px; border-radius: 50%; background: var(--emerald); box-shadow: 0 0 8px var(--emerald); animation: blink 1.8s infinite; }}
  @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}

  /* Screens */
  .screen {{ display: none; }}
  .screen.active {{ display: block; animation: fadeSlide 0.35s cubic-bezier(0.22,1,0.36,1) both; }}
  @keyframes fadeSlide {{
    from {{ opacity: 0; transform: translateY(10px); }}
    to {{ opacity: 1; transform: translateY(0); }}
  }}

  /* Info Path Box */
  .info-box {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 12px 15px; border-radius: 14px;
    background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.09);
    margin-bottom: 14px; font-size: 12.5px;
  }}
  .info-label {{ color: var(--muted); font-weight: 600; }}
  .info-path {{ color: #e2e8f0; font-family: Consolas, monospace; direction: ltr; unicode-bidi: isolate; font-size: 11.8px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; max-width: 390px; }}

  /* Sleek Toggle Switches */
  .opts {{ display: flex; flex-direction: column; gap: 9px; margin-bottom: 20px; }}
  .opt {{
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 11px 14px; border-radius: 14px; cursor: pointer;
    background: rgba(255,255,255,0.035); border: 1px solid rgba(255,255,255,0.08);
    transition: border-color 0.2s, background 0.2s, transform 0.15s;
  }}
  .opt:hover {{ background: rgba(56,189,248,0.07); border-color: rgba(56,189,248,0.28); transform: translateY(-1px); }}
  .opt-txt {{ font-size: 13.5px; font-weight: 600; color: #f1f5f9; }}
  .switch {{ position: relative; width: 44px; height: 24px; flex-shrink: 0; }}
  .switch input {{ opacity: 0; width: 0; height: 0; }}
  .slider {{
    position: absolute; inset: 0; border-radius: 999px;
    background: rgba(148,163,184,0.25); border: 1px solid rgba(255,255,255,0.12);
    transition: 0.25s cubic-bezier(0.22,1,0.36,1);
  }}
  .slider::before {{
    content: ""; position: absolute; width: 18px; height: 18px; border-radius: 50%;
    top: 2px; right: 2px; background: #cbd5e1;
    transition: 0.25s cubic-bezier(0.22,1,0.36,1);
  }}
  .switch input:checked + .slider {{
    background: linear-gradient(135deg, var(--cyan), var(--indigo));
    border-color: rgba(56,189,248,0.6); box-shadow: 0 0 14px rgba(56,189,248,0.35);
  }}
  .switch input:checked + .slider::before {{ transform: translateX(-20px); background: #fff; }}

  /* Primary Sweeping CTA Button */
  .btn-row {{ display: flex; gap: 10px; justify-content: center; margin-top: 6px; }}
  .btn {{
    position: relative; overflow: hidden; border: none; border-radius: 14px;
    padding: 13px 30px; font-size: 14.5px; font-weight: 700; cursor: pointer;
    transition: transform 0.16s ease, box-shadow 0.2s ease, opacity 0.2s;
  }}
  .btn-primary {{
    flex: 1; color: #fff;
    background: linear-gradient(135deg, #0ea5e9, #4f46e5, #7c3aed);
    background-size: 180% 180%;
    box-shadow: 0 10px 30px rgba(56, 189, 248, 0.32);
    animation: gradShift 5s ease infinite;
  }}
  @keyframes gradShift {{ 0% {{ background-position: 0% 50%; }} 50% {{ background-position: 100% 50%; }} 100% {{ background-position: 0% 50%; }} }}
  .btn-primary::after {{
    content: ""; position: absolute; top: 0; left: -120%; width: 65%; height: 100%;
    background: linear-gradient(120deg, transparent, rgba(255,255,255,0.35), transparent);
    animation: sweep 3.6s ease-in-out infinite;
  }}
  @keyframes sweep {{ 0%, 60% {{ left: -120%; }} 100% {{ left: 160%; }} }}
  .btn-primary:hover {{ transform: translateY(-2px); box-shadow: 0 14px 36px rgba(56, 189, 248, 0.48); }}
  .btn-primary:active {{ transform: translateY(0); }}
  .btn-ghost {{
    color: var(--text); background: rgba(255,255,255,0.06);
    border: 1px solid rgba(255,255,255,0.14); padding: 13px 22px;
  }}
  .btn-ghost:hover {{ background: rgba(255,255,255,0.11); }}

  /* Progress Screen */
  .prog-head {{ display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }}
  .prog-msg {{ font-size: 14px; font-weight: 700; color: #e2e8f0; }}
  .prog-pct {{ font-size: 20px; font-weight: 800; color: var(--cyan); font-variant-numeric: tabular-nums; }}
  .track {{
    position: relative; width: 100%; height: 13px; border-radius: 999px; overflow: hidden;
    background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.08); margin-bottom: 8px;
  }}
  .fill {{
    position: relative; height: 100%; width: 0%; border-radius: 999px;
    background: linear-gradient(90deg, #38bdf8, #6366f1, #34d399);
    background-size: 200% 100%;
    box-shadow: 0 0 18px rgba(56,189,248,0.55);
    transition: width 0.25s cubic-bezier(0.22,1,0.36,1);
    animation: barFlow 2.2s linear infinite;
  }}
  @keyframes barFlow {{ 0% {{ background-position: 0% 0%; }} 100% {{ background-position: 200% 0%; }} }}
  .prog-sub {{ font-size: 12px; color: var(--muted); text-align: left; margin-bottom: 16px; min-height: 18px; direction: ltr; unicode-bidi: isolate; }}

  .steps {{ display: flex; flex-direction: column; gap: 8px; }}
  .step-row {{
    display: flex; align-items: center; gap: 11px; padding: 10px 13px; border-radius: 13px;
    background: rgba(255,255,255,0.025); border: 1px solid rgba(255,255,255,0.06);
    color: var(--muted); font-size: 13px; font-weight: 600; transition: 0.25s ease;
  }}
  .step-row.active {{ background: rgba(56,189,248,0.09); border-color: rgba(56,189,248,0.32); color: #f8fafc; }}
  .step-row.done {{ background: rgba(52,211,153,0.07); border-color: rgba(52,211,153,0.28); color: #a7f3d0; }}
  .st-ico {{
    width: 22px; height: 22px; border-radius: 50%; flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
    border: 2px solid rgba(148,163,184,0.35);
  }}
  .step-row.active .st-ico {{
    border-color: rgba(56,189,248,0.25); border-top-color: var(--cyan);
    animation: spinRing 0.8s linear infinite;
  }}
  .step-row.done .st-ico {{
    border-color: var(--emerald); background: rgba(52,211,153,0.18); color: var(--emerald);
    font-size: 12px; font-weight: 800;
  }}

  /* Celebration Screen */
  .done-hero {{ display: flex; flex-direction: column; align-items: center; text-align: center; padding: 6px 0 14px; position: relative; }}
  .check-circle {{
    width: 78px; height: 78px; border-radius: 50%;
    background: rgba(52,211,153,0.14); border: 2px solid var(--emerald);
    display: flex; align-items: center; justify-content: center; margin-bottom: 14px;
    box-shadow: 0 0 40px rgba(52,211,153,0.38);
    animation: popBounce 0.55s cubic-bezier(0.34,1.56,0.64,1) both;
  }}
  @keyframes popBounce {{ from {{ transform: scale(0.3); opacity: 0; }} to {{ transform: scale(1); opacity: 1; }} }}
  .done-title {{ font-size: 22px; font-weight: 800; color: #f8fafc; margin-bottom: 8px; }}
  .done-desc {{ font-size: 13.5px; color: #cbd5e1; line-height: 1.7; max-width: 480px; margin-bottom: 16px; }}
  .confetti-wrap {{ position: absolute; inset: -30px 0 0; pointer-events: none; overflow: visible; }}
  .cf {{
    position: absolute; top: 40px; left: 50%; width: 7px; height: 11px; border-radius: 2px;
    opacity: 0; animation: burst 1.4s ease-out forwards;
  }}
  @keyframes burst {{
    0% {{ transform: translate(0, 0) rotate(0deg) scale(1); opacity: 1; }}
    100% {{ transform: translate(var(--tx), var(--ty)) rotate(var(--rot)) scale(0.4); opacity: 0; }}
  }}
  .err-box {{
    padding: 12px 15px; border-radius: 13px; margin-bottom: 14px;
    background: rgba(248,113,113,0.12); border: 1px solid rgba(248,113,113,0.4);
    color: #fecaca; font-size: 13px; display: none;
  }}

  /* Persistent Developer Credit Footer */
  .credit-bar {{
    margin-top: 22px; padding-top: 14px; border-top: 1px solid rgba(255,255,255,0.08);
    display: flex; justify-content: center;
  }}
  .credit-pill {{
    display: inline-flex; align-items: center; gap: 6px;
    padding: 6px 16px; border-radius: 999px;
    background: rgba(255,255,255,0.045); border: 1px solid rgba(255,255,255,0.1);
    font-size: 12px; color: var(--muted);
  }}
  .credit-pill b {{ color: #e2e8f0; font-weight: 700; }}
</style>
</head>
<body>
  <div class="aurora">
    <div class="orb orb-1"></div>
    <div class="orb orb-2"></div>
    <div class="orb orb-3"></div>
  </div>
  <div class="particles" id="particles"></div>

  <div class="shell">
    <div class="hero">
      <div class="logo-wrap">
        <div class="logo-ring"></div>
        <div class="logo-halo"></div>
        <svg width="64" height="28" viewBox="0 0 110 44" fill="none" style="position:relative;z-index:2">
          <path d="M8 7L24 37L40 7" stroke="#f8fafc" stroke-width="5.2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M48 37L65 6L82 37" stroke="#38bdf8" stroke-width="5.4" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="65" cy="27.5" r="3.8" fill="#38bdf8"/>
          <path d="M97 7V37" stroke="#f8fafc" stroke-width="5.2" stroke-linecap="round"/>
        </svg>
      </div>
      <div class="title">مثبّت نظام VAI — الإصدار {APP_VERSION}</div>
      <div class="pill-row">
        <span class="pill green"><span class="dot-live"></span>متصل بالسحابة · يعمل بدون إنترنت</span>
      </div>
    </div>

    <div class="err-box" id="err-box"></div>

    <!-- Step 1: Welcome & Options -->
    <div class="screen active" id="scr-welcome">
      <div class="info-box">
        <span class="info-label">مسار التثبيت</span>
        <span class="info-path" id="install-path">جارٍ التجهيز...</span>
      </div>
      <div class="opts">
        <label class="opt">
          <span class="opt-txt">إنشاء أيقونة على سطح المكتب</span>
          <span class="switch"><input type="checkbox" id="opt-desktop" checked><span class="slider"></span></span>
        </label>
        <label class="opt">
          <span class="opt-txt">إضافة اختصار في قائمة ابدأ (Start Menu)</span>
          <span class="switch"><input type="checkbox" id="opt-start" checked><span class="slider"></span></span>
        </label>
        <label class="opt">
          <span class="opt-txt">فتح نظام VAI تلقائياً بعد انتهاء التثبيت</span>
          <span class="switch"><input type="checkbox" id="opt-launch" checked><span class="slider"></span></span>
        </label>
      </div>
      <div class="btn-row">
        <button type="button" class="btn btn-primary" id="btn-install" onclick="startInstall()">تثبيت النظام الآن</button>
        <button type="button" class="btn btn-ghost" onclick="cancelInstaller()">إلغاء</button>
      </div>
    </div>

    <!-- Step 2: Live Animated Progress -->
    <div class="screen" id="scr-progress">
      <div class="prog-head">
        <span class="prog-msg" id="prog-msg">جارٍ تجهيز التثبيت...</span>
        <span class="prog-pct" id="prog-pct">0%</span>
      </div>
      <div class="track"><div class="fill" id="prog-fill"></div></div>
      <div class="prog-sub" id="prog-sub"></div>
      <div class="steps">
        <div class="step-row" id="st-1"><span class="st-ico"></span><span>تجهيز مسار التثبيت وإغلاق أي نسخة سابقة</span></div>
        <div class="step-row" id="st-2"><span class="st-ico"></span><span>استخراج ملفات النظام ومحرك بصمة الوجه المحلي</span></div>
        <div class="step-row" id="st-3"><span class="st-ico"></span><span>إنشاء اختصارات سطح المكتب وقائمة ابدأ</span></div>
        <div class="step-row" id="st-4"><span class="st-ico"></span><span>تسجيل التطبيق وإلغاء التثبيت في نظام Windows</span></div>
      </div>
    </div>

    <!-- Step 3: Done Celebration -->
    <div class="screen" id="scr-done">
      <div class="done-hero">
        <div class="confetti-wrap" id="confetti"></div>
        <div class="check-circle">
          <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="20 6 9 17 4 12"/>
          </svg>
        </div>
        <div class="done-title">تم تثبيت نظام VAI بنجاح!</div>
        <div class="done-desc" id="done-desc">يمكنك الآن تسجيل الدخول مباشرة باستخدام اسم المستخدم وكلمة المرور الخاصة بحسابك.<br>يعمل التطبيق داخل القاعة حتى بدون إنترنت ويزامن بياناتك تلقائياً.</div>
      </div>
      <div class="btn-row">
        <button type="button" class="btn btn-primary" id="btn-launch" onclick="finishAndLaunch(true)">فتح نظام VAI الآن</button>
        <button type="button" class="btn btn-ghost" id="btn-close-done" onclick="finishAndLaunch(false)">إغلاق</button>
      </div>
    </div>

    <div class="credit-bar">
      <div class="credit-pill"><b>علي سامي</b> <span dir="ltr">Developed by Ali Sami</span></div>
    </div>
  </div>

<script>
// Subtle ambient particles
(function() {{
  const host = document.getElementById('particles');
  for (let i = 0; i < 16; i++) {{
    const s = document.createElement('span');
    s.className = 'spark';
    s.style.left = (Math.random() * 100) + '%';
    s.style.animationDuration = (9 + Math.random() * 10) + 's';
    s.style.animationDelay = (-Math.random() * 14) + 's';
    s.style.width = s.style.height = (2 + Math.random() * 2.5) + 'px';
    host.appendChild(s);
  }}
}})();

function showScreen(id) {{
  document.querySelectorAll('.screen').forEach(el => el.classList.remove('active'));
  document.getElementById(id).classList.add('active');
}}

function burstConfetti() {{
  const wrap = document.getElementById('confetti');
  const colors = ['#38bdf8', '#6366f1', '#34d399', '#a78bfa', '#facc15', '#f472b6'];
  wrap.innerHTML = '';
  for (let i = 0; i < 24; i++) {{
    const c = document.createElement('span');
    c.className = 'cf';
    const ang = (Math.PI * 2 * i) / 24 + (Math.random() * 0.25);
    const dist = 70 + Math.random() * 110;
    c.style.setProperty('--tx', Math.round(Math.cos(ang) * dist) + 'px');
    c.style.setProperty('--ty', Math.round(Math.sin(ang) * dist - 30) + 'px');
    c.style.setProperty('--rot', Math.round(Math.random() * 540 - 270) + 'deg');
    c.style.background = colors[i % colors.length];
    c.style.animationDelay = (Math.random() * 0.18) + 's';
    wrap.appendChild(c);
  }}
}}

async function loadStatus() {{
  try {{
    const r = await fetch('/api/status').then(x => x.json());
    document.getElementById('install-path').textContent = r.install_dir;
    return r;
  }} catch (_) {{ return null; }}
}}

function updateStepRows(curStep, doneAll) {{
  for (let i = 1; i <= 4; i++) {{
    const row = document.getElementById('st-' + i);
    const ico = row.querySelector('.st-ico');
    row.classList.remove('active', 'done');
    if (doneAll || i < curStep) {{
      row.classList.add('done'); ico.textContent = '✓';
    }} else if (i === curStep) {{
      row.classList.add('active'); ico.textContent = '';
    }} else {{
      ico.textContent = '';
    }}
  }}
}}

let _poll = null;
let _autoLaunchTimer = null;
let _finishing = false;

async function startInstall() {{
  if (_finishing || _poll) return;
  const errBox = document.getElementById('err-box');
  errBox.style.display = 'none';
  const startBtn = document.querySelector('#scr-welcome .btn-primary');
  if (startBtn) startBtn.disabled = true;
  const payload = {{
    desktop_shortcut: document.getElementById('opt-desktop').checked,
    start_menu: document.getElementById('opt-start').checked,
    auto_launch: document.getElementById('opt-launch').checked,
  }};
  showScreen('scr-progress');
  updateStepRows(1, false);
  await fetch('/api/start', {{
    method: 'POST', headers: {{'Content-Type': 'application/json'}}, body: JSON.stringify(payload)
  }});
  if (_poll) clearInterval(_poll);
  _poll = setInterval(async () => {{
    const st = await loadStatus();
    if (!st) return;
    document.getElementById('prog-fill').style.width = st.percent + '%';
    document.getElementById('prog-pct').textContent = st.percent + '%';
    document.getElementById('prog-msg').textContent = st.message || '';
    if (st.files_total > 0) {{
      document.getElementById('prog-sub').textContent = st.files_done + ' / ' + st.files_total + ' files';
    }}
    updateStepRows(st.step, st.phase === 'done');
    if (st.phase === 'done') {{
      clearInterval(_poll); _poll = null;
      setTimeout(() => {{
        showScreen('scr-done');
        burstConfetti();
        if (st.auto_launch && !_finishing) {{
          const dd = document.getElementById('done-desc');
          if (dd) dd.innerHTML = 'جاري فتح نظام VAI تلقائياً خلال لحظات...<br>يعمل التطبيق داخل القاعة حتى بدون إنترنت ويزامن بياناتك تلقائياً.';
          _autoLaunchTimer = setTimeout(() => finishAndLaunch(true), 1400);
        }}
      }}, 350);
    }} else if (st.phase === 'error') {{
      clearInterval(_poll); _poll = null;
      if (startBtn) startBtn.disabled = false;
      errBox.textContent = st.error || st.message;
      errBox.style.display = 'block';
      showScreen('scr-welcome');
    }}
  }}, 180);
}}

async function finishAndLaunch(launch) {{
  if (_autoLaunchTimer) {{ clearTimeout(_autoLaunchTimer); _autoLaunchTimer = null; }}
  if (_finishing) return;
  _finishing = true;
  const b1 = document.getElementById('btn-launch');
  const b2 = document.getElementById('btn-close-done');
  if (b1) b1.disabled = true;
  if (b2) b2.disabled = true;
  await fetch('/api/finish', {{
    method: 'POST', headers: {{'Content-Type': 'application/json'}}, body: JSON.stringify({{ launch }})
  }}).catch(() => {{}});
  try {{ window.close(); }} catch (_) {{}}
}}

async function cancelInstaller() {{
  if (_autoLaunchTimer) {{ clearTimeout(_autoLaunchTimer); _autoLaunchTimer = null; }}
  if (_finishing) return;
  _finishing = true;
  await fetch('/api/cancel', {{ method: 'POST' }}).catch(() => {{}});
  try {{ window.close(); }} catch (_) {{}}
}}

loadStatus();
fetch('/api/ping').catch(() => {{}});
setInterval(() => fetch('/api/ping').catch(() => {{}}), 2000);
document.addEventListener('visibilitychange', () => {{
  if (document.visibilityState === 'visible') fetch('/api/ping').catch(() => {{}});
}});
window.addEventListener('pagehide', () => {{
  try {{ navigator.sendBeacon('/api/bye', '{{}}'); }} catch (_) {{}}
}});
</script>
</body>
</html>
"""


def _find_chromium_runtime() -> str | None:
    if sys.platform == "win32":
        pf86 = Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"))
        pf = Path(os.environ.get("PROGRAMFILES", r"C:\Program Files"))
        local = Path(os.environ.get("LOCALAPPDATA", ""))
        for c in (
            pf86 / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            pf / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            local / "Microsoft" / "Edge" / "Application" / "msedge.exe",
            pf / "Google" / "Chrome" / "Application" / "chrome.exe",
            pf86 / "Google" / "Chrome" / "Application" / "chrome.exe",
            local / "Google" / "Chrome" / "Application" / "chrome.exe",
        ):
            if c.is_file():
                return str(c)
    for name in ("msedge", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    return None


def _prepare_edge_profile(profile_dir: Path, *, clear_sessions: bool = True) -> None:
    """Seed a Chromium/Edge profile so it opens a single clean app window with zero FRE/restore popups."""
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


def _find_visible_windows(title_substr: str) -> list[int]:
    if sys.platform != "win32":
        return []
    user32 = ctypes.windll.user32
    found: list[int] = []
    EnumProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    def _cb(hwnd, _lparam):
        try:
            if not user32.IsWindowVisible(hwnd):
                return True
            n = user32.GetWindowTextLengthW(hwnd)
            if n <= 0:
                return True
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if title_substr in buf.value:
                found.append(hwnd)
        except Exception:
            pass
        return True

    user32.EnumWindows(EnumProc(_cb), 0)
    return found


def _focus_window_by_title(title_substr: str) -> bool:
    if sys.platform != "win32":
        return False
    hwnds = _find_visible_windows(title_substr)
    if not hwnds:
        return False
    user32 = ctypes.windll.user32
    try:
        user32.ShowWindow(hwnds[0], 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnds[0])
        return True
    except Exception:
        return False


def _close_installer_windows() -> None:
    if sys.platform != "win32":
        return
    hwnds = _find_visible_windows("تثبيت نظام VAI")
    if not hwnds:
        return
    user32 = ctypes.windll.user32
    for h in hwnds:
        try:
            user32.PostMessageW(h, 0x0010, 0, 0)  # WM_CLOSE
        except Exception:
            pass
    deadline = time.monotonic() + 1.5
    while time.monotonic() < deadline:
        if not _find_visible_windows("تثبيت نظام VAI"):
            break
        time.sleep(0.1)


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


def _cleanup_old_temp_profiles() -> None:
    tmp_root = Path(tempfile.gettempdir())
    for item in tmp_root.glob("vai_setup_ui_*"):
        try:
            if item.is_dir():
                shutil.rmtree(item, ignore_errors=True)
        except Exception:
            pass


def main() -> int:
    _is_primary, _mutex_handle = _acquire_single_instance_mutex("Local\\VAI_Setup_SingleInstance")
    if not _is_primary and os.environ.get("VAI_INSTALLER_NO_BROWSER") != "1":
        _focus_window_by_title("تثبيت نظام VAI")
        return 0

    state = InstallerState()
    stop_event = threading.Event()
    html_bytes = _INSTALLER_HTML.encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            return

        def _send_json(self, obj, code=200):
            body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _read_body(self) -> dict:
            try:
                n = int(self.headers.get("Content-Length", "0") or "0")
                return json.loads(self.rfile.read(n).decode("utf-8")) if n > 0 else {}
            except Exception:
                return {}

        def do_GET(self):
            if self.path.startswith("/api/ping"):
                state.mark_alive()
                self._send_json({"ok": True})
                return
            if self.path.startswith("/api/status"):
                state.mark_alive()
                self._send_json(state.snapshot())
                return
            state.mark_alive()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html_bytes)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(html_bytes)

        def do_POST(self):
            body = self._read_body()
            if self.path == "/api/start":
                should_start = False
                with state.lock:
                    if state.phase != "running":
                        state.phase = "running"
                        state.step = 1
                        state.percent = 2
                        state.error = ""
                        state.message = "تجهيز التثبيت..."
                        state.auto_launch = bool(body.get("auto_launch", True))
                        should_start = True
                if should_start:
                    t = threading.Thread(
                        target=_run_install_worker,
                        args=(
                            state,
                            bool(body.get("desktop_shortcut", True)),
                            bool(body.get("start_menu", True)),
                            bool(body.get("auto_launch", True)),
                        ),
                        daemon=True,
                    )
                    t.start()
                self._send_json({"ok": True})
                return
            if self.path == "/api/finish":
                do_launch = False
                with state.lock:
                    if not state.launched:
                        state.launched = True
                        do_launch = bool(body.get("launch")) and not os.environ.get("VAI_INSTALLER_TEST_DIR")
                if do_launch:
                    try:
                        _launch_installed_app(Path(state.install_dir))
                    except Exception:
                        pass
                self._send_json({"ok": True})
                threading.Timer(0.35, stop_event.set).start()
                return
            if self.path == "/api/bye":
                state.mark_bye()
                self._send_json({"ok": True})
                return
            if self.path == "/api/cancel":
                self._send_json({"ok": True})
                threading.Timer(0.2, stop_event.set).start()
                return
            self._send_json({"error": "Not found"}, 404)

    try:
        server = ThreadingHTTPServer(("127.0.0.1", PREFERRED_INSTALLER_PORT), Handler)
    except OSError:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)

    port = int(server.server_address[1])
    url = f"http://127.0.0.1:{port}/"
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    # Wait until the local HTTP server is actively accepting connections (bypassing any Windows proxy)
    _opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    ready_deadline = time.monotonic() + 5.0
    while time.monotonic() < ready_deadline:
        try:
            with _opener.open(f"{url}api/status", timeout=0.5) as _r:
                if _r.status == 200:
                    break
        except Exception:
            time.sleep(0.08)
    # Reset connected flag after self-probe so lifecycle only tracks real browser windows
    with state.lock:
        state.connected = False
        state.last_ping_at = None
        state.bye_at = None
        state.started_at = time.monotonic()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, lambda _a, _b: stop_event.set())
        except Exception:
            pass

    prof: Path | None = None
    try:
        if os.environ.get("VAI_INSTALLER_NO_BROWSER") == "1":
            while not stop_event.is_set():
                time.sleep(0.2)
            return 0

        exe = _find_chromium_runtime()
        if exe:
            _cleanup_old_temp_profiles()
            prof = Path(tempfile.mkdtemp(prefix="vai_setup_ui_"))
            _prepare_edge_profile(prof, clear_sessions=True)
            subprocess.Popen(
                [
                    exe,
                    f"--app={url}",
                    f"--user-data-dir={prof}",
                    "--window-size=780,680",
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
                ],
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform == "win32" else 0,
            )
            # Stay alive driven by the browser's /api/ping heartbeat and /api/bye beacon.
            while not stop_event.is_set():
                lc = state.lifecycle()
                now_m = time.monotonic()
                if lc["phase"] != "running":
                    if lc["bye_at"] is not None and (now_m - lc["bye_at"]) >= 4.0:
                        break
                    if lc["connected"] and lc["last_ping_at"] is not None and (now_m - lc["last_ping_at"]) >= 120.0:
                        break
                    if not lc["connected"] and (now_m - lc["started_at"]) >= 180.0:
                        break
                time.sleep(0.2)
        else:
            import webbrowser
            webbrowser.open(url)
            while not stop_event.is_set():
                time.sleep(0.25)
        return 0
    finally:
        # Close Edge gracefully via WM_CLOSE BEFORE stopping the local HTTP server
        # so the user NEVER sees ERR_CONNECTION_REFUSED / "127.0.0.1 رفض الاتصال".
        _close_installer_windows()
        try:
            server.shutdown()
            server.server_close()
        except Exception:
            pass
        if prof is not None and prof.exists():
            shutil.rmtree(prof, ignore_errors=True)
        if _mutex_handle and sys.platform == "win32":
            try:
                ctypes.windll.kernel32.CloseHandle(_mutex_handle)
            except Exception:
                pass


if __name__ == "__main__":
    raise SystemExit(main())
