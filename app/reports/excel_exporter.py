"""Formatted Arabic RTL Excel (.xlsx) exporter with color-coded attendance badges."""
from __future__ import annotations

from pathlib import Path
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.reports.report_service import ReportData
from app.utils.formatting import fmt_date, fmt_time, iraq_now

_BAD_SHEET_CHARS = re.compile(r"[\[\]:*?/\\]")
_BAD_FILE_CHARS = re.compile(r'[<>:"/\\|?*\r\n\t]+')
_FORMULA_LEAD = ("=", "+", "-", "@", "\t", "\r")

# Semantic badge styles (soft background + bold readable text)
_GREEN_FONT = Font(name="Segoe UI", size=10, bold=True, color="FF15803D")
_GREEN_FILL = PatternFill("solid", fgColor="FFDCFCE7")
_RED_FONT = Font(name="Segoe UI", size=10, bold=True, color="FFB91C1C")
_RED_FILL = PatternFill("solid", fgColor="FFFEE2E2")
_AMBER_FONT = Font(name="Segoe UI", size=10, bold=True, color="FFB45309")
_AMBER_FILL = PatternFill("solid", fgColor="FFFEF3C7")
_BLUE_FONT = Font(name="Segoe UI", size=10, bold=True, color="FF1D4ED8")
_BLUE_FILL = PatternFill("solid", fgColor="FFDBEAFE")

_ATTENDANCE_LABELS = {
    "present": "✔ حاضر",
    "حاضر": "✔ حاضر",
    "✔ حاضر": "✔ حاضر",
    "absent": "✖ غائب",
    "غائب": "✖ غائب",
    "✖ غائب": "✖ غائب",
    "late": "⏰ متأخر",
    "متأخر": "⏰ متأخر",
    "⏰ متأخر": "⏰ متأخر",
    "excused": "📝 مجاز",
    "مجاز": "📝 مجاز",
    "📝 مجاز": "📝 مجاز",
}

_METHOD_LABELS = {
    "qr": "رمز QR",
    "nfc": "بطاقة NFC",
    "face": "بصمة الوجه",
    "manual": "يدوي",
    "auto": "تلقائي",
    "fingerprint": "بصمة الإصبع",
    "biometric": "بصمة الإصبع",
    "—": "—",
    "": "—",
}

_ROLE_LABELS = {
    "administrator": "مدير",
    "admin": "مدير",
    "professor": "أستاذ",
    "doctor": "دكتور",
    "instructor": "تدريسي",
    "teacher": "تدريسي",
    "student": "طالب",
}

_LECTURE_STATUS_LABELS = {
    "active": "🟢 جارية",
    "scheduled": "⏳ مجدولة",
    "closed": "🔴 مغلقة",
}

_GREEN_BADGES = frozenset({
    "✔ حاضر", "✔ نشط", "✔ مفعّل", "✔ طبيعي", "✔ وضع جيد", "🟢 جارية",
})
_RED_BADGES = frozenset({
    "✖ غائب", "✖ موقوف", "✖ معطّل", "✖ أقل من الحد المطلوب", "✖ خطر حرمان (20%+)", "🔴 مغلقة",
})
_AMBER_BADGES = frozenset({
    "⏰ متأخر", "⏳ مجدولة", "⚠️ إنذار أول (10%+)", "⚠️ إنذار نهائي (15%+)",
})
_BLUE_BADGES = frozenset({
    "📝 مجاز",
})


def ar_attendance_status(val) -> str:
    s = str(val or "").strip()
    return _ATTENDANCE_LABELS.get(s.lower(), _ATTENDANCE_LABELS.get(s, s or "—"))


def ar_method(val) -> str:
    s = str(val or "").strip()
    if not s or s == "—":
        return "—"
    return _METHOD_LABELS.get(s.lower(), s)


def ar_role(val) -> str:
    s = str(val or "").strip()
    return _ROLE_LABELS.get(s.lower(), s or "—")


def ar_lecture_status(val) -> str:
    s = str(val or "").strip()
    return _LECTURE_STATUS_LABELS.get(s.lower(), s or "—")


def ar_entity_status(val, *, active_label: str = "✔ نشط", inactive_label: str = "✖ موقوف") -> str:
    if isinstance(val, bool):
        return active_label if val else inactive_label
    s = str(val or "").strip().lower()
    if s in ("active", "true", "1", "نشط", "مفعل", "مفعّل"):
        return active_label
    if s in ("inactive", "disabled", "suspended", "false", "0", "موقوف", "معطل", "معطّل"):
        return inactive_label
    return str(val or "—")


def safe_xlsx_filename(name: str, fallback: str = "تقرير_VAI") -> str:
    cleaned = _BAD_FILE_CHARS.sub(" ", str(name or "").strip())
    cleaned = re.sub(r"\s+", "_", cleaned).strip("._-")
    if not cleaned:
        cleaned = fallback
    if cleaned.lower().endswith(".xlsx"):
        cleaned = cleaned[:-5]
    return f"{cleaned[:90]}.xlsx"


def _safe_sheet_title(name: str) -> str:
    cleaned = _BAD_SHEET_CHARS.sub("-", (name or "ورقة").strip()).strip("'")
    return (cleaned or "ورقة")[:31]


def _safe_cell_value(val):
    """Neutralize Spreadsheet Formula Injection (CSV/Excel Injection) on string cells."""
    if isinstance(val, str) and val and val != "—" and val.startswith(_FORMULA_LEAD):
        return "'" + val
    return val


_STATUS_COL_HINTS = (
    "حالة", "الحالة", "حضور", "الحضور", "طريقة", "الطريقة", "تسجيل", "تقييم", "إنذار", "انذار",
    "status", "attendance", "method", "standing", "result", "state",
)


def _is_status_col(col_name: str) -> bool:
    cname = str(col_name or "").strip().lower()
    return any(h in cname for h in _STATUS_COL_HINTS)


def _apply_semantic_style(cell, raw_val, default_font: Font, zebra_fill: PatternFill, is_even: bool,
                          *, allow_translate: bool = True) -> None:
    """Apply safe value sanitization, Arabic token normalization, and green/red/amber/blue badges."""
    if isinstance(raw_val, str) and raw_val and raw_val != "—" and raw_val.startswith(_FORMULA_LEAD):
        cell.value = "'" + raw_val
        cell.font = default_font
        if is_even:
            cell.fill = zebra_fill
        cell.alignment = Alignment(horizontal="right", vertical="center")
        return

    display_val = raw_val
    if allow_translate and isinstance(raw_val, str):
        key = raw_val.strip().lower()
        if key in _ATTENDANCE_LABELS:
            display_val = _ATTENDANCE_LABELS[key]
        elif raw_val.strip() in _ATTENDANCE_LABELS:
            display_val = _ATTENDANCE_LABELS[raw_val.strip()]
        elif key in _LECTURE_STATUS_LABELS:
            display_val = _LECTURE_STATUS_LABELS[key]
        elif key in _METHOD_LABELS and key not in ("", "—"):
            display_val = _METHOD_LABELS[key]

    cell.value = display_val
    text = str(display_val).strip() if isinstance(display_val, str) else ""

    if text in _GREEN_BADGES:
        cell.font = _GREEN_FONT
        cell.fill = _GREEN_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    elif text in _RED_BADGES:
        cell.font = _RED_FONT
        cell.fill = _RED_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    elif text in _AMBER_BADGES:
        cell.font = _AMBER_FONT
        cell.fill = _AMBER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    elif text in _BLUE_BADGES:
        cell.font = _BLUE_FONT
        cell.fill = _BLUE_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
    else:
        cell.font = default_font
        if is_even:
            cell.fill = zebra_fill
        is_centered = (
            isinstance(display_val, (int, float))
            or text == "—"
            or text.endswith("%")
            or bool(re.fullmatch(r"[\d\-/: صمAMP]+", text))
        )
        cell.alignment = Alignment(horizontal="center" if is_centered else "right", vertical="center")


def _export_timestamp() -> str:
    now = iraq_now()
    return f"{fmt_date(now.date())} - {fmt_time(now)}"


def export_report_to_excel(report: ReportData, destination: Path, *, university_name: str = "VAI") -> Path:
    wb = Workbook()
    ws = wb.active
    ws.title = _safe_sheet_title(report.title)
    ws.views.sheetView[0].showGridLines = True
    ws.views.sheetView[0].rightToLeft = True

    title_font = Font(name="Segoe UI", size=16, bold=True, color="FFFFFFFF")
    sub_font = Font(name="Segoe UI", size=10, color="FFC8D6E5")
    hdr_font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFFFF")
    cell_font = Font(name="Segoe UI", size=10, color="FF1E293B")
    stat_label = Font(name="Segoe UI", size=9, bold=True, color="FF475569")
    stat_val = Font(name="Segoe UI", size=11, bold=True, color="FF0F172A")

    banner_fill = PatternFill("solid", fgColor="FF0F172A")
    hdr_fill = PatternFill("solid", fgColor="FF1E293B")
    zebra_fill = PatternFill("solid", fgColor="FFF8FAFC")
    stat_fill = PatternFill("solid", fgColor="FFEFF6FF")

    thin = Side(style="thin", color="FFE2E8F0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    ncols = max(1, len(report.columns), len(report.summary))
    end_col = get_column_letter(ncols)

    # Banner (Arabic RTL)
    ws.merge_cells(f"A1:{end_col}1")
    ws["A1"] = _safe_cell_value(f"نظام VAI — {report.title}")
    ws["A1"].font = title_font
    ws["A1"].fill = banner_fill
    ws["A1"].alignment = Alignment(horizontal="right", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    ws.merge_cells(f"A2:{end_col}2")
    ws["A2"] = _safe_cell_value(f"{university_name}  |  {report.subtitle}  |  تاريخ التصدير: {_export_timestamp()}")
    ws["A2"].font = sub_font
    ws["A2"].fill = banner_fill
    ws["A2"].alignment = Alignment(horizontal="right", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20

    # Summary statistics row (kept at row 4..5 so empty-summary reports start data at A5)
    row_idx = 4
    if report.summary:
        for col_i, (k, v) in enumerate(report.summary.items(), start=1):
            c1 = ws.cell(row=row_idx, column=col_i, value=_safe_cell_value(k))
            c2 = ws.cell(row=row_idx + 1, column=col_i, value=_safe_cell_value(v))
            c1.font, c2.font = stat_label, stat_val
            c1.fill = c2.fill = stat_fill
            c1.alignment = c2.alignment = Alignment(horizontal="center", vertical="center")
            c1.border = c2.border = border
        ws.row_dimensions[row_idx].height = 18
        ws.row_dimensions[row_idx + 1].height = 22
        row_idx += 3

    # Table header
    for col_i, col_name in enumerate(report.columns, start=1):
        cell = ws.cell(row=row_idx, column=col_i, value=_safe_cell_value(col_name))
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
    ws.row_dimensions[row_idx].height = 24
    ws.freeze_panes = f"A{row_idx + 1}"

    # Data rows
    for r_offset, r_vals in enumerate(report.rows, start=1):
        r_num = row_idx + r_offset
        ws.row_dimensions[r_num].height = 22
        is_even = r_offset % 2 == 0
        for col_i, val in enumerate(r_vals, start=1):
            cell = ws.cell(row=r_num, column=col_i)
            col_hdr = report.columns[col_i - 1] if col_i - 1 < len(report.columns) else ""
            _apply_semantic_style(cell, val, cell_font, zebra_fill, is_even, allow_translate=_is_status_col(col_hdr))
            cell.border = border

    # Auto-fit column widths across summary, header and data rows
    start_fit_row = 4 if report.summary else row_idx
    for col_i in range(1, ncols + 1):
        letter = get_column_letter(col_i)
        max_len = max(
            [len(str(ws.cell(row=r, column=col_i).value or "")) for r in range(start_fit_row, ws.max_row + 1)] or [10]
        )
        ws.column_dimensions[letter].width = min(44, max(14, max_len + 6))

    destination.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(destination))
    return destination


def export_full_workbook(sheets: list[tuple[str, list[str], list[list]]], destination: Path, *,
                         university_name: str = "VAI") -> Path:
    """Export all system entities into a single multi-sheet formatted Arabic RTL Excel workbook."""
    wb = Workbook()
    banner_fill = PatternFill("solid", fgColor="FF0F172A")
    hdr_fill = PatternFill("solid", fgColor="FF1E293B")
    zebra_fill = PatternFill("solid", fgColor="FFF8FAFC")
    title_font = Font(name="Segoe UI", size=14, bold=True, color="FFFFFFFF")
    hdr_font = Font(name="Segoe UI", size=10, bold=True, color="FFFFFFFF")
    cell_font = Font(name="Segoe UI", size=10, color="FF1E293B")
    thin = Side(style="thin", color="FFE2E8F0")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for idx, (sheet_name, columns, rows) in enumerate(sheets):
        ws = wb.active if idx == 0 else wb.create_sheet()
        ws.title = _safe_sheet_title(sheet_name)
        ws.views.sheetView[0].showGridLines = True
        ws.views.sheetView[0].rightToLeft = True
        ncols = max(1, len(columns))
        end_col = get_column_letter(ncols)

        ws.merge_cells(f"A1:{end_col}1")
        ws["A1"] = _safe_cell_value(f"نظام VAI — {sheet_name}  |  {university_name}  |  تاريخ التصدير: {_export_timestamp()}")
        ws["A1"].font = title_font
        ws["A1"].fill = banner_fill
        ws["A1"].alignment = Alignment(horizontal="right", vertical="center", indent=1)
        ws.row_dimensions[1].height = 28

        for ci, name in enumerate(columns, start=1):
            c = ws.cell(row=3, column=ci, value=_safe_cell_value(name))
            c.font, c.fill, c.border = hdr_font, hdr_fill, border
            c.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[3].height = 23
        ws.freeze_panes = "A4"

        for ri, rvals in enumerate(rows, start=1):
            rnum = 3 + ri
            ws.row_dimensions[rnum].height = 22
            is_even = ri % 2 == 0
            for ci, val in enumerate(rvals, start=1):
                c = ws.cell(row=rnum, column=ci)
                col_hdr = columns[ci - 1] if ci - 1 < len(columns) else ""
                _apply_semantic_style(c, val, cell_font, zebra_fill, is_even, allow_translate=_is_status_col(col_hdr))
                c.border = border

        for ci in range(1, ncols + 1):
            letter = get_column_letter(ci)
            max_len = max([len(str(ws.cell(row=r, column=ci).value or "")) for r in range(3, ws.max_row + 1)] or [10])
            ws.column_dimensions[letter].width = min(44, max(14, max_len + 6))

    destination.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(destination))
    return destination


def _html_cell(val) -> str:
    import html as _h
    s = str(val)
    if s in _GREEN_BADGES:
        return f'<td><span class="pill pill-green">{_h.escape(s)}</span></td>'
    if s in _RED_BADGES:
        return f'<td><span class="pill pill-red">{_h.escape(s)}</span></td>'
    if s in _AMBER_BADGES:
        return f'<td><span class="pill pill-amber">{_h.escape(s)}</span></td>'
    if s in _BLUE_BADGES:
        return f'<td><span class="pill pill-blue">{_h.escape(s)}</span></td>'
    return f"<td>{_h.escape(s)}</td>"


def export_report_to_html(report: ReportData, *, university_name: str = "VAI") -> str:
    """Self-contained printable RTL HTML report (opens in any browser, Save as PDF)."""
    import html as _h
    stats = "".join(
        f'<div class="stat"><div class="k">{_h.escape(k)}</div><div class="v">{_h.escape(v)}</div></div>'
        for k, v in report.summary.items()
    )
    ths = "".join(f"<th>{_h.escape(c)}</th>" for c in report.columns)
    trs = "".join(
        "<tr>" + "".join(_html_cell(v) for v in r) + "</tr>"
        for r in report.rows
    ) or f'<tr><td colspan="{len(report.columns)}" style="text-align:center;color:#64748b">لا توجد بيانات</td></tr>'
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><title>نظام VAI — {_h.escape(report.title)}</title>
<style>*{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
body{{font-family:"Segoe UI",Tahoma,sans-serif;margin:24px;color:#0f172a;background:#f8fafc}}
.banner{{background:linear-gradient(135deg,#0f172a,#1e293b);color:#fff;padding:20px 24px;border-radius:14px;display:flex;justify-content:space-between;align-items:center}}
.banner h1{{margin:0;font-size:20px}}.banner p{{margin:4px 0 0;color:#cbd5e1;font-size:12.5px}}
.stats{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:16px 0}}
.stat{{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px 14px;text-align:center}}
.stat .k{{font-size:11px;color:#64748b;font-weight:600}}.stat .v{{font-size:18px;font-weight:700;color:#0284c7;margin-top:4px}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden;border:1px solid #e2e8f0}}
th{{background:#1e293b;color:#fff;padding:10px 12px;font-size:12px;text-align:right}}
td{{padding:9px 12px;border-bottom:1px solid #e2e8f0;font-size:13px}}
tr:nth-child(even) td{{background:#f8fafc}}
.pill{{display:inline-block;padding:3px 10px;border-radius:999px;font-weight:700;font-size:12px}}
.pill-green{{background:#dcfce7;color:#15803d}}.pill-red{{background:#fee2e2;color:#b91c1c}}
.pill-amber{{background:#fef3c7;color:#b45309}}.pill-blue{{background:#dbeafe;color:#1d4ed8}}
.bar{{display:flex;justify-content:flex-end;gap:10px;margin-bottom:14px}}
.btn{{padding:8px 16px;border-radius:9px;border:none;background:#0284c7;color:#fff;font-weight:600;cursor:pointer}}
@media print{{.bar{{display:none}}body{{margin:0;background:#fff}}}}</style></head>
<body><div class="bar"><button class="btn" onclick="window.print()">طباعة / حفظ PDF</button></div>
<div class="banner"><div><h1>نظام VAI — {_h.escape(report.title)}</h1><p>{_h.escape(university_name)} | {_h.escape(report.subtitle)} | تاريخ التصدير: {_h.escape(_export_timestamp())}</p></div></div>
<div class="stats">{stats}</div>
<table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></body></html>"""
