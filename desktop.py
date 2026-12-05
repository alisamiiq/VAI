"""VAI — Verified Attendance Intelligence entry point."""
from __future__ import annotations

import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app import APP_FULL_NAME, APP_NAME, APP_ORG, APP_VERSION
from app.services.container import ServiceContainer
from app.ui.main_window import MainWindow
from app.ui.pages.splash import SplashScreen
from app.ui.theme import ThemeManager


def main() -> int:
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    qt_app = QApplication(sys.argv)
    qt_app.setApplicationName(APP_NAME)
    qt_app.setApplicationDisplayName(f"{APP_NAME} — {APP_FULL_NAME}")
    qt_app.setOrganizationName(APP_ORG)
    qt_app.setApplicationVersion(APP_VERSION)

    services = ServiceContainer()
    theme = ThemeManager("dark")
    window = MainWindow(services, theme)

    splash = SplashScreen(theme.palette)
    splash.finished.connect(window.show)
    splash.start()

    return qt_app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
