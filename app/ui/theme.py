"""Theme system: Dark Glass (Graphite + Cyan + Violet) and Light Glass (Frosted White + Silver + Cyan)."""
from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QObject, Signal


@dataclass(frozen=True)
class ThemePalette:
    name: str
    is_dark: bool
    bg_base: str
    bg_deep: str
    bg_elevated: str
    glass_surface: str
    glass_surface_hover: str
    glass_sidebar: str
    glass_modal: str
    glass_input: str
    border_subtle: str
    border_strong: str
    border_glow: str
    text_primary: str
    text_secondary: str
    text_muted: str
    cyan: str
    cyan_soft: str
    violet: str
    violet_soft: str
    emerald: str
    emerald_soft: str
    amber: str
    amber_soft: str
    danger: str
    danger_soft: str
    silver: str
    table_row_alt: str
    table_row_hover: str
    grid_line: str


DARK_GLASS = ThemePalette(
    name="dark",
    is_dark=True,
    bg_base="#0B0E14",
    bg_deep="#07090E",
    bg_elevated="#121722",
    glass_surface="rgba(22, 28, 40, 178)",
    glass_surface_hover="rgba(30, 39, 56, 210)",
    glass_sidebar="rgba(14, 18, 28, 215)",
    glass_modal="rgba(17, 22, 33, 240)",
    glass_input="rgba(12, 16, 25, 195)",
    border_subtle="rgba(226, 232, 240, 26)",
    border_strong="rgba(226, 232, 240, 52)",
    border_glow="rgba(56, 189, 248, 120)",
    text_primary="#F1F5F9",
    text_secondary="#CBD5E1",
    text_muted="#7C8BA1",
    cyan="#38BDF8",
    cyan_soft="rgba(56, 189, 248, 36)",
    violet="#A78BFA",
    violet_soft="rgba(167, 139, 250, 36)",
    emerald="#34D399",
    emerald_soft="rgba(52, 211, 153, 36)",
    amber="#FBBF24",
    amber_soft="rgba(251, 191, 36, 36)",
    danger="#F87171",
    danger_soft="rgba(248, 113, 113, 36)",
    silver="#94A3B8",
    table_row_alt="rgba(255, 255, 255, 7)",
    table_row_hover="rgba(56, 189, 248, 22)",
    grid_line="rgba(148, 163, 184, 16)",
)

LIGHT_GLASS = ThemePalette(
    name="light",
    is_dark=False,
    bg_base="#EDF2F8",
    bg_deep="#E2E8F0",
    bg_elevated="#FFFFFF",
    glass_surface="rgba(255, 255, 255, 192)",
    glass_surface_hover="rgba(255, 255, 255, 230)",
    glass_sidebar="rgba(248, 250, 252, 215)",
    glass_modal="rgba(255, 255, 255, 245)",
    glass_input="rgba(255, 255, 255, 210)",
    border_subtle="rgba(15, 23, 42, 22)",
    border_strong="rgba(15, 23, 42, 42)",
    border_glow="rgba(2, 132, 199, 120)",
    text_primary="#0F172A",
    text_secondary="#334155",
    text_muted="#64748B",
    cyan="#0284C7",
    cyan_soft="rgba(2, 132, 199, 26)",
    violet="#7C3AED",
    violet_soft="rgba(124, 58, 237, 26)",
    emerald="#059669",
    emerald_soft="rgba(5, 150, 105, 26)",
    amber="#D97706",
    amber_soft="rgba(217, 119, 6, 26)",
    danger="#DC2626",
    danger_soft="rgba(220, 38, 38, 26)",
    silver="#64748B",
    table_row_alt="rgba(15, 23, 42, 6)",
    table_row_hover="rgba(2, 132, 199, 18)",
    grid_line="rgba(15, 23, 42, 14)",
)


def build_stylesheet(p: ThemePalette) -> str:
    return f"""
    QWidget {{
        color: {p.text_primary};
        font-family: "Segoe UI", "Inter", sans-serif;
        font-size: 13px;
    }}
    QMainWindow, QDialog {{
        background: {p.bg_base};
    }}
    QLabel {{
        background: transparent;
    }}
    QLabel[role="title"] {{
        font-size: 24px;
        font-weight: 700;
        letter-spacing: -0.3px;
        color: {p.text_primary};
    }}
    QLabel[role="subtitle"] {{
        font-size: 13px;
        color: {p.text_muted};
    }}
    QLabel[role="section"] {{
        font-size: 15px;
        font-weight: 600;
        color: {p.text_primary};
    }}
    QLabel[role="muted"] {{
        font-size: 12px;
        color: {p.text_muted};
    }}
    QLabel[role="kpi-label"] {{
        font-size: 11px;
        font-weight: 600;
        color: {p.text_muted};
        letter-spacing: 0.6px;
    }}
    QLabel[role="kpi-value"] {{
        font-size: 28px;
        font-weight: 700;
        color: {p.text_primary};
    }}
    QLabel[role="error"] {{
        color: {p.danger};
        font-size: 12px;
        font-weight: 500;
    }}

    /* Inputs */
    QLineEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox, QTextEdit {{
        background: {p.glass_input};
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
        padding: 8px 12px;
        color: {p.text_primary};
        selection-background-color: {p.cyan};
    }}
    QLineEdit:hover, QComboBox:hover, QDateEdit:hover, QTimeEdit:hover, QSpinBox:hover {{
        border: 1px solid {p.border_strong};
    }}
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus, QTextEdit:focus {{
        border: 1px solid {p.cyan};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}
    QComboBox QAbstractItemView {{
        background: {p.bg_elevated};
        border: 1px solid {p.border_strong};
        border-radius: 8px;
        selection-background-color: {p.cyan_soft};
        selection-color: {p.text_primary};
        padding: 4px;
    }}

    /* Buttons */
    QPushButton {{
        background: {p.glass_surface};
        border: 1px solid {p.border_subtle};
        border-radius: 10px;
        padding: 8px 16px;
        font-weight: 600;
        color: {p.text_primary};
    }}
    QPushButton:hover {{
        background: {p.glass_surface_hover};
        border: 1px solid {p.border_strong};
    }}
    QPushButton:pressed {{
        background: {p.cyan_soft};
    }}
    QPushButton:disabled {{
        opacity: 0.45;
        color: {p.text_muted};
    }}
    QPushButton[variant="primary"] {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {p.cyan}, stop:1 {p.violet});
        border: none;
        color: #FFFFFF;
    }}
    QPushButton[variant="primary"]:hover {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #56CCF2, stop:1 #B79BFF);
    }}
    QPushButton[variant="emerald"] {{
        background: {p.emerald_soft};
        border: 1px solid {p.emerald};
        color: {p.emerald};
    }}
    QPushButton[variant="emerald"]:hover {{
        background: {p.emerald};
        color: #06281E;
    }}
    QPushButton[variant="danger"] {{
        background: {p.danger_soft};
        border: 1px solid {p.danger};
        color: {p.danger};
    }}
    QPushButton[variant="danger"]:hover {{
        background: {p.danger};
        color: #FFFFFF;
    }}
    QPushButton[variant="ghost"] {{
        background: transparent;
        border: 1px solid transparent;
        color: {p.text_secondary};
    }}
    QPushButton[variant="ghost"]:hover {{
        background: {p.glass_surface};
        border: 1px solid {p.border_subtle};
        color: {p.text_primary};
    }}

    /* Scrollbars */
    QScrollArea {{
        border: none;
        background: transparent;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 4px 0;
    }}
    QScrollBar::handle:vertical {{
        background: {p.border_strong};
        border-radius: 4px;
        min-height: 28px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {p.cyan};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: none;
        height: 0;
    }}
    QScrollBar:horizontal {{
        background: transparent;
        height: 8px;
    }}
    QScrollBar::handle:horizontal {{
        background: {p.border_strong};
        border-radius: 4px;
    }}
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0;
    }}

    /* Tables */
    QTableWidget {{
        background: transparent;
        border: none;
        gridline-color: transparent;
        alternate-background-color: {p.table_row_alt};
        selection-background-color: {p.table_row_hover};
        selection-color: {p.text_primary};
        outline: 0;
    }}
    QHeaderView::section {{
        background: transparent;
        color: {p.text_muted};
        font-size: 11px;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        padding: 10px 12px;
        border: none;
        border-bottom: 1px solid {p.border_subtle};
    }}
    QTableWidget::item {{
        padding: 10px 12px;
        border-bottom: 1px solid {p.border_subtle};
    }}
    QTableWidget::item:hover {{
        background: {p.table_row_hover};
    }}

    /* Checkboxes */
    QCheckBox {{
        spacing: 8px;
        color: {p.text_secondary};
    }}
    QCheckBox::indicator {{
        width: 17px;
        height: 17px;
        border-radius: 5px;
        border: 1px solid {p.border_strong};
        background: {p.glass_input};
    }}
    QCheckBox::indicator:checked {{
        background: {p.cyan};
        border-color: {p.cyan};
    }}

    /* Tab widget */
    QTabWidget::pane {{
        border: none;
        background: transparent;
    }}
    QTabBar::tab {{
        background: transparent;
        color: {p.text_muted};
        padding: 8px 18px;
        margin-right: 4px;
        border-radius: 9px;
        font-weight: 600;
    }}
    QTabBar::tab:selected {{
        background: {p.cyan_soft};
        color: {p.cyan};
        border: 1px solid {p.border_glow};
    }}
    QTabBar::tab:hover:!selected {{
        color: {p.text_primary};
        background: {p.glass_surface};
    }}
    """


class ThemeManager(QObject):
    changed = Signal(object)

    def __init__(self, initial: str = "dark") -> None:
        super().__init__()
        self._palette = DARK_GLASS if initial == "dark" else LIGHT_GLASS

    @property
    def palette(self) -> ThemePalette:
        return self._palette

    def set_theme(self, name: str) -> None:
        target = DARK_GLASS if name == "dark" else LIGHT_GLASS
        if target.name != self._palette.name:
            self._palette = target
            self.changed.emit(target)

    def toggle(self) -> None:
        self.set_theme("light" if self._palette.is_dark else "dark")
