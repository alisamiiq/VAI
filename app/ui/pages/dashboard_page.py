"""Dashboard page: greeting, 6 animated Glass KPI cards, 4 animated charts, today's lectures & recent scans."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget,
)

from app.ui.animations import AnimatedCounterLabel, stagger_widgets
from app.ui.pages.base_page import BasePage
from app.ui.theme import ThemePalette
from app.ui.widgets.charts import BarChart, LineAreaChart
from app.ui.widgets.glass import GlassCard, StatusBadge
from app.utils.formatting import fmt_time


def _greeting() -> str:
    h = datetime.now().hour
    if h < 12:
        return "Good Morning"
    if h < 18:
        return "Good Afternoon"
    return "Good Evening"


class DashboardPage(BasePage):
    open_scanner_for = Signal(int)  # lecture_id

    def __init__(self, services, theme, parent=None) -> None:
        super().__init__(services, theme, parent)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer.addWidget(scroll)

        body = QWidget()
        body.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        scroll.setWidget(body)
        self.lay = QVBoxLayout(body)
        self.lay.setContentsMargins(4, 4, 12, 24)
        self.lay.setSpacing(18)

        # Greeting bar
        hdr = QHBoxLayout()
        self.greet_title = QLabel("Welcome to VAI")
        self.greet_title.setProperty("role", "title")
        self.greet_sub = QLabel("Verified Attendance Intelligence — Real-time overview")
        self.greet_sub.setProperty("role", "subtitle")
        left = QVBoxLayout()
        left.setSpacing(2)
        left.addWidget(self.greet_title)
        left.addWidget(self.greet_sub)
        hdr.addLayout(left)
        hdr.addStretch()
        refresh_btn = QPushButton("Refresh")
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.refresh)
        hdr.addWidget(refresh_btn)
        self.lay.addLayout(hdr)

        # 6 KPI Glass Cards
        kpi_grid = QGridLayout()
        kpi_grid.setSpacing(14)
        self._kpi_cards: list[GlassCard] = []
        self._counters: dict[str, AnimatedCounterLabel] = {}
        specs = [
            ("total_students", "TOTAL STUDENTS", "", 0, self.pal.cyan),
            ("present_today", "PRESENT TODAY", "", 0, self.pal.emerald),
            ("absent_today", "ABSENT TODAY", "", 0, self.pal.amber),
            ("attendance_rate", "ATTENDANCE RATE", "%", 1, self.pal.violet),
            ("active_lectures", "ACTIVE LECTURES", "", 0, self.pal.cyan),
            ("subjects", "SUBJECTS", "", 0, self.pal.silver),
        ]
        for idx, (key, label, suffix, dec, accent) in enumerate(specs):
            card = GlassCard(palette=self.pal, radius=16, hover_glow=True, accent=accent)
            cl = QVBoxLayout(card)
            cl.setContentsMargins(18, 16, 18, 16)
            cl.setSpacing(6)
            top = QHBoxLayout()
            lbl = QLabel(label)
            lbl.setProperty("role", "kpi-label")
            dot = QLabel("●")
            dot.setStyleSheet(f"color: {accent}; font-size: 9px;")
            top.addWidget(lbl)
            top.addStretch()
            top.addWidget(dot)
            counter = AnimatedCounterLabel(suffix=suffix, decimals=dec)
            cl.addLayout(top)
            cl.addWidget(counter)
            kpi_grid.addWidget(card, idx // 3, idx % 3)
            self._kpi_cards.append(card)
            self._counters[key] = counter
        self.lay.addLayout(kpi_grid)

        # 4 Charts Grid (2x2)
        charts_grid = QGridLayout()
        charts_grid.setSpacing(14)
        self.chart_daily = LineAreaChart(accent=self.pal.cyan, palette=self.pal)
        self.chart_weekly = LineAreaChart(accent=self.pal.violet, palette=self.pal)
        self.chart_section = BarChart(start_color=self.pal.cyan, end_color=self.pal.emerald, palette=self.pal)
        self.chart_subject = BarChart(start_color=self.pal.violet, end_color=self.pal.cyan, palette=self.pal)

        for pos, (title, sub, chart) in enumerate((
            ("Daily Attendance", "Last 14 days attendance rate", self.chart_daily),
            ("Weekly Attendance", "8-week attendance trajectory", self.chart_weekly),
            ("Attendance by Section", "30-day performance per section", self.chart_section),
            ("Attendance by Subject", "30-day performance per subject", self.chart_subject),
        )):
            card = GlassCard(palette=self.pal, radius=16)
            vl = QVBoxLayout(card)
            vl.setContentsMargins(18, 16, 18, 14)
            vl.setSpacing(2)
            t = QLabel(title)
            t.setProperty("role", "section")
            s = QLabel(sub)
            s.setProperty("role", "muted")
            vl.addWidget(t)
            vl.addWidget(s)
            vl.addSpacing(6)
            vl.addWidget(chart)
            charts_grid.addWidget(card, pos // 2, pos % 2)
        self.lay.addLayout(charts_grid)

        # Bottom split: Today's Lectures + Recent Scans
        bottom = QHBoxLayout()
        bottom.setSpacing(14)

        self.lec_card = GlassCard(palette=self.pal, radius=16)
        self.lec_lay = QVBoxLayout(self.lec_card)
        self.lec_lay.setContentsMargins(18, 16, 18, 16)
        self.lec_lay.setSpacing(10)
        lt = QLabel("Today's Lectures")
        lt.setProperty("role", "section")
        self.lec_lay.addWidget(lt)
        self.lec_list_box = QVBoxLayout()
        self.lec_list_box.setSpacing(8)
        self.lec_lay.addLayout(self.lec_list_box)
        self.lec_lay.addStretch()

        self.rec_card = GlassCard(palette=self.pal, radius=16)
        self.rec_lay = QVBoxLayout(self.rec_card)
        self.rec_lay.setContentsMargins(18, 16, 18, 16)
        self.rec_lay.setSpacing(10)
        rt = QLabel("Recent Check-Ins")
        rt.setProperty("role", "section")
        self.rec_lay.addWidget(rt)
        self.rec_list_box = QVBoxLayout()
        self.rec_list_box.setSpacing(8)
        self.rec_lay.addLayout(self.rec_list_box)
        self.rec_lay.addStretch()

        bottom.addWidget(self.lec_card, 1)
        bottom.addWidget(self.rec_card, 1)
        self.lay.addLayout(bottom)

    def apply_theme(self, palette: ThemePalette) -> None:
        super().apply_theme(palette)
        for ch in (self.chart_daily, self.chart_weekly, self.chart_section, self.chart_subject):
            ch.set_palette(palette)

    @staticmethod
    def _clear_box(box: QVBoxLayout) -> None:
        while box.count():
            item = box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def refresh(self) -> None:
        try:
            p = self.services.auth.current_principal()
            self.greet_title.setText(f"{_greeting()}, {p.name}")
            data = self.services.dashboard.overview()
        except Exception as exc:
            self.handle_error(exc)
            return

        if data.get("mode") == "student":
            self.greet_sub.setText("Student Portal — Open your profile or attendance records from the sidebar.")
            return

        kpis = data["kpis"]
        for key, counter in self._counters.items():
            counter.animate_to(kpis.get(key, 0))
        stagger_widgets(self._kpi_cards, step_ms=40, dy=14)

        self.chart_daily.set_data(data["daily"], animate=True)
        self.chart_weekly.set_data(data["weekly"], animate=True)
        self.chart_section.set_data(data["by_section"], animate=True)
        self.chart_subject.set_data(data["by_subject"], animate=True)

        # Today's lectures
        self._clear_box(self.lec_list_box)
        todays = data["today_lectures"]
        if not todays:
            lbl = QLabel("No lectures scheduled for today.")
            lbl.setProperty("role", "muted")
            self.lec_list_box.addWidget(lbl)
        else:
            for lec in todays[:6]:
                row_w = QWidget()
                rl = QHBoxLayout(row_w)
                rl.setContentsMargins(0, 2, 0, 2)
                info = QLabel(f"<b>{lec['subject_code']}</b> · {lec['section']}  "
                              f"<span style='color:{self.pal.text_muted}'>"
                              f"{fmt_time(lec['start_time'])}-{fmt_time(lec['end_time'])} · {lec['room']}</span>")
                rl.addWidget(info, 1)
                rl.addWidget(StatusBadge(lec["status"].title(), lec["status"]))
                if data["can_record"] and lec["status"] in ("scheduled", "active"):
                    btn = QPushButton("Open" if lec["status"] == "active" else "Start")
                    btn.setProperty("variant", "emerald" if lec["status"] == "active" else "ghost")
                    btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    btn.clicked.connect(lambda _=False, lid=lec["id"]: self.open_scanner_for.emit(lid))
                    rl.addWidget(btn)
                self.lec_list_box.addWidget(row_w)

        # Recent check-ins
        self._clear_box(self.rec_list_box)
        recent = data["recent"]
        if not recent:
            lbl = QLabel("No attendance check-ins recorded yet.")
            lbl.setProperty("role", "muted")
            self.rec_list_box.addWidget(lbl)
        else:
            for rec in recent:
                row_w = QWidget()
                rl = QHBoxLayout(row_w)
                rl.setContentsMargins(0, 2, 0, 2)
                info = QLabel(f"<b>{rec['student']}</b>  "
                              f"<span style='color:{self.pal.text_muted}'>"
                              f"{rec['subject_code']} · {fmt_time(rec['time'])}</span>")
                rl.addWidget(info, 1)
                rl.addWidget(StatusBadge(rec["status"].title(), rec["status"]))
                self.rec_list_box.addWidget(row_w)
