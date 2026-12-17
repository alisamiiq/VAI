"""Formatted Excel (.xlsx) exporter with full Unicode / Arabic support."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from app.reports.report_service import ReportData

_BAD_SHEET_CHARS = re.compile(r"[\[\]:*?/\\]")
_FORMULA_LEAD = ("=", "+", "-", "@", "\t", "\r")


def _safe_sheet_title(name: str) -> str:
    cleaned = _BAD_SHEET_CHARS.sub("-", (name or "Sheet").strip()).strip("'")
    return (cleaned or "Sheet")[:31]


def _safe_cell_value(val):
    """Neutralize Spreadsheet Formula Injection (CSV/Excel Injection) on string cells."""
    if isinstance(val, str) and val and val != "—" and val.startswith(_FORMULA_LEAD):
        return "'" + val
    return val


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

    ncols = max(1, len(report.columns))
    end_col = get_column_letter(ncols)

    # Banner
    ws.merge_cells(f"A1:{end_col}1")
    ws["A1"] = _safe_cell_value(f"VAI — {report.title}")
    ws["A1"].font = title_font
    ws["A1"].fill = banner_fill
    ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[1].height = 30

    ws.merge_cells(f"A2:{end_col}2")
    ws["A2"] = _safe_cell_value(f"{university_name}  |  Period: {report.subtitle}  |  Generated: {datetime.now():%Y-%m-%d %H:%M}")
    ws["A2"].font = sub_font
    ws["A2"].fill = banner_fill
    ws["A2"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[2].height = 20

    # Summary statistics row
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
        cell = ws.cell(row=row_idx, column=col_i, value=col_name)
        cell.font = hdr_font
        cell.fill = hdr_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = border
    ws.row_dimensions[row_idx].height = 24
    ws.freeze_panes = f"A{row_idx + 1}"

    # Data rows
    for r_offset, r_vals in enumerate(report.rows, start=1):
        r_num = row_idx + r_offset
        ws.row_dimensions[r_num].height = 20
        for col_i, val in enumerate(r_vals, start=1):
            cell = ws.cell(row=r_num, column=col_i, value=_safe_cell_value(val))
            cell.font = cell_font
            if r_offset % 2 == 0:
                cell.fill = zebra_fill
            cell.border = border
            cell.alignment = Alignment(horizontal="center" if isinstance(val, (int, float)) else "left",
                                       vertical="center")

    # Auto-fit column widths
    for col_i in range(1, ncols + 1):
        letter = get_column_letter(col_i)
        max_len = max(
            [len(str(ws.cell(row=r, column=col_i).value or "")) for r in range(row_idx, ws.max_row + 1)] or [10]
        )
        ws.column_dimensions[letter].width = min(42, max(14, max_len + 5))

    destination.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(destination))
    return destination


def export_full_workbook(sheets: list[tuple[str, list[str], list[list]]], destination: Path, *,
                         university_name: str = "VAI") -> Path:
    """Export all system entities into a single multi-sheet formatted Excel workbook."""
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
        ws["A1"] = _safe_cell_value(f"VAI — {sheet_name}  |  {university_name}  |  {datetime.now():%Y-%m-%d %H:%M}")
        ws["A1"].font = title_font
        ws["A1"].fill = banner_fill
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center", indent=1)
        ws.row_dimensions[1].height = 28

        for ci, name in enumerate(columns, start=1):
            c = ws.cell(row=3, column=ci, value=name)
            c.font, c.fill, c.border = hdr_font, hdr_fill, border
            c.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[3].height = 23
        ws.freeze_panes = "A4"

        for ri, rvals in enumerate(rows, start=1):
            rnum = 3 + ri
            ws.row_dimensions[rnum].height = 20
            for ci, val in enumerate(rvals, start=1):
                c = ws.cell(row=rnum, column=ci, value=_safe_cell_value(val))
                c.font, c.border = cell_font, border
                if ri % 2 == 0:
                    c.fill = zebra_fill
                c.alignment = Alignment(horizontal="center" if isinstance(val, (int, float)) else "left",
                                        vertical="center")

        for ci in range(1, ncols + 1):
            letter = get_column_letter(ci)
            max_len = max([len(str(ws.cell(row=r, column=ci).value or "")) for r in range(3, ws.max_row + 1)] or [10])
            ws.column_dimensions[letter].width = min(42, max(14, max_len + 5))

    destination.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(destination))
    return destination


def export_report_to_html(report: ReportData, *, university_name: str = "VAI") -> str:
    """Self-contained printable RTL HTML report (opens in any browser, Save as PDF)."""
    import html as _h
    stats = "".join(
        f'<div class="stat"><div class="k">{_h.escape(k)}</div><div class="v">{_h.escape(v)}</div></div>'
        for k, v in report.summary.items()
    )
    ths = "".join(f"<th>{_h.escape(c)}</th>" for c in report.columns)
    trs = "".join(
        "<tr>" + "".join(f"<td>{_h.escape(str(v))}</td>" for v in r) + "</tr>"
        for r in report.rows
    ) or f'<tr><td colspan="{len(report.columns)}" style="text-align:center;color:#64748b">لا توجد بيانات</td></tr>'
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="UTF-8"><title>VAI — {_h.escape(report.title)}</title>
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
.bar{{display:flex;justify-content:flex-end;gap:10px;margin-bottom:14px}}
.btn{{padding:8px 16px;border-radius:9px;border:none;background:#0284c7;color:#fff;font-weight:600;cursor:pointer}}
@media print{{.bar{{display:none}}body{{margin:0;background:#fff}}}}</style></head>
<body><div class="bar"><button class="btn" onclick="window.print()">طباعة / حفظ PDF</button></div>
<div class="banner"><div><h1>VAI — {_h.escape(report.title)}</h1><p>{_h.escape(university_name)} | {_h.escape(report.subtitle)} | {datetime.now():%Y-%m-%d %H:%M}</p></div></div>
<div class="stats">{stats}</div>
<table><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></body></html>"""
