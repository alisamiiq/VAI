# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for building single-file animated VAI_Setup.exe."""

a = Analysis(
    ["vai_installer.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("build/VAI_app.zip", "."),
        ("app/web/static/vai-icon.ico", "."),
    ],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PySide6",
        "sqlalchemy",
        "openpyxl",
        "psycopg",
        "psycopg_binary",
        "argon2",
        "tkinter",
        "unittest",
        "pydoc",
    ],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="VAI_Setup",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    icon="app/web/static/vai-icon.ico",
)
