# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for building modern offline-first VAI.exe (Windows)."""
from pathlib import Path

_datas = [
    ("app/web/static", "app/web/static"),
]
if Path("vai_cloud.json").is_file():
    _datas.append(("vai_cloud.json", "."))

a = Analysis(
    ["vai_desktop.py"],
    pathex=[],
    binaries=[],
    datas=_datas,
    hiddenimports=[
        "argon2",
        "_cffi_backend",
        "sqlalchemy.dialects.sqlite",
        "sqlalchemy.dialects.postgresql",
        "psycopg",
        "psycopg_binary",
        "openpyxl",
        "app.web.server",
        "app.services.cloud_bridge",
        "app.services.sync_service",
        "app.utils.qrcode_svg",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PySide6",
        "tkinter",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="VAI",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    icon="app/web/static/vai-icon.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name="VAI",
)
