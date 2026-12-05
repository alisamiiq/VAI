# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for building VAI.exe (Windows desktop executable)."""
from pathlib import Path

_datas = []
if Path("vai_cloud.json").is_file():
    _datas.append(("vai_cloud.json", "."))

a = Analysis(
    ["desktop.py"],
    pathex=[],
    binaries=[],
    datas=_datas,
    hiddenimports=[
        "argon2",
        "_cffi_backend",
        "sqlalchemy.dialects.sqlite",
        "sqlalchemy.dialects.postgresql",
        "psycopg",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    upx=True,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="VAI",
)
