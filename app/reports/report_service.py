"""Reports Center: 7 attendance reports with RBAC and data scoping."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import select

from app.core.exceptions import NotFoundError, PermissionDeniedError
from app.core.permissions import P
from app.models import Attendance, AttendanceStatus, Lecture, Section, Student, StudentStatus, Subject
from app.services import analytics, scope
from app.services.base import BaseService
from app.utils.formatting import fmt_date, fmt_percent, fmt_time, rate


@dataclass
class ReportData:
    key: str
    title: str
    subtitle: str
    columns: list[str]
    rows: list[list]
    summary: dict[str, str] = field(default_factory=dict)


REPORT_TYPES: list[tuple[str, str]] = [
    ("student", "Student Attendance"),
    ("section", "Section Attendance"),
    ("subject", "Subject Attendance"),
    ("daily", "Daily Attendance"),
    ("monthly", "Monthly Attendance"),
    ("absence", "Absence Report"),
    ("percentage", "Attendance Percentage"),
]


class ReportService(BaseService):
    def generate(self, report_key: str, *, date_from: date | None = None, date_to: date | None = None,
                 section_id: int | None = None, subject_id: int | None = None) -> ReportData:
        p = self.authorize(P.VIEW_REPORTS)
        period = f"{fmt_date(date_from)} to {fmt_date(date_to)}" if date_from or date_to else "All Time"
        with self.db.session() as s:
            lpred = scope.lecture_filter(s, p)
            spred = scope.student_filter(s, p)
            facts = analytics.load_facts(s, date_from, date_to, lecture_pred=lpred,
                                         section_id=section_id, subject_id=subject_id)

            if report_key in ("student", "percentage", "absence"):
                sq = select(Student).where(Student.status == StudentStatus.ACTIVE).order_by(Student.full_name)
                if spred is not None:
                    sq = sq.where(spred)
                if section_id:
                    sq = sq.where(Student.section_id == section_id)
                students = list(s.scalars(sq).unique())
                low_cut = int(self.ctx.settings.value("low_attendance_threshold"))
                rows = []
                total_exp = total_att = total_abs = 0
                for st in students:
                    st_stats = analytics.student_stats(s, st, date_from, date_to)
                    if report_key == "absence" and st_stats["absent"] == 0:
                        continue
                    total_exp += st_stats["expected"]
                    total_att += st_stats["attended"]
                    total_abs += st_stats["absent"]
                    pct = st_stats["rate"]
                    if report_key == "absence":
                        abs_pct = round(100.0 * st_stats["absent"] / st_stats["expected"], 1) if st_stats["expected"] else 0.0
                        if abs_pct >= 20.0:
                            standing = "Dismissal Risk (20%+)"
                        elif abs_pct >= 15.0:
                            standing = "Final Warning (15%+)"
                        elif abs_pct >= 10.0:
                            standing = "First Warning (10%+)"
                        else:
                            standing = "Normal"
                        rows.append([
                            st.student_number, st.full_name,
                            st.department.name if st.department else "—",
                            st.section.name if st.section else "—",
                            st_stats["expected"], st_stats["absent"], fmt_percent(pct), standing,
                        ])
                    elif report_key == "percentage":
                        rows.append([
                            st.student_number, st.full_name,
                            st.section.name if st.section else "—",
                            st_stats["attended"], st_stats["expected"], fmt_percent(pct),
                            "Below Threshold" if (pct is not None and pct < low_cut) else "Good Standing",
                        ])
                    else:
                        rows.append([
                            st.student_number, st.full_name,
                            st.section.name if st.section else "—",
                            st_stats["present"], st_stats["late"], st_stats["absent"],
                            st_stats["expected"], fmt_percent(pct),
                        ])
                if report_key == "absence":
                    rows.sort(key=lambda r: (-r[5], r[1]))
                    cols = ["Student ID", "Full Name", "Department", "Section", "Total Lectures", "Absences", "Attendance %", "Standing"]
                    title = "Absence Report"
                elif report_key == "percentage":
                    rows.sort(key=lambda r: (101 if r[5] == "—" else float(r[5].rstrip("%"))))
                    cols = ["Student ID", "Full Name", "Section", "Attended", "Expected", "Attendance %", "Status"]
                    title = "Attendance Percentage"
                else:
                    cols = ["Student ID", "Full Name", "Section", "Present", "Late", "Absent", "Total", "Rate"]
                    title = "Student Attendance Report"
                return ReportData(report_key, title, period, cols, rows, {
                    "Students": str(len(rows)), "Total Attended": str(total_att),
                    "Total Absences": str(total_abs), "Overall Rate": fmt_percent(rate(total_att, total_exp)),
                })

            if report_key == "section":
                sec_map = {sec.id: sec for sec in s.scalars(select(Section))}
                rows = []
                for sid, lecs in sorted(facts.group(lambda l: l.section_id).items(),
                                        key=lambda kv: sec_map[kv[0]].name if kv[0] in sec_map else ""):
                    sec = sec_map.get(sid)
                    exp, att, late = facts.totals(lecs)
                    rows.append([
                        sec.name if sec else "—",
                        sec.department.name if sec and sec.department else "—",
                        facts.enrolled.get(sid, 0), len(lecs), att, late, max(0, exp - att),
                        fmt_percent(rate(att, exp)),
                    ])
                exp, att, _ = facts.totals()
                return ReportData(
                    report_key, "Section Attendance Report", period,
                    ["Section", "Department", "Enrolled", "Lectures", "Attended", "Late", "Absent", "Rate"],
                    rows, {"Sections": str(len(rows)), "Lectures": str(len(facts.lectures)),
                           "Overall Rate": fmt_percent(rate(att, exp))},
                )

            if report_key == "subject":
                sub_map = {sub.id: sub for sub in s.scalars(select(Subject))}
                rows = []
                for sub_id, lecs in sorted(facts.group(lambda l: l.subject_id).items(),
                                           key=lambda kv: sub_map[kv[0]].code if kv[0] in sub_map else ""):
                    sub = sub_map.get(sub_id)
                    exp, att, late = facts.totals(lecs)
                    rows.append([
                        sub.code if sub else "—", sub.name if sub else "—",
                        sub.instructor_name or "—" if sub else "—",
                        len(lecs), att, late, max(0, exp - att), fmt_percent(rate(att, exp)),
                    ])
                exp, att, _ = facts.totals()
                return ReportData(
                    report_key, "Subject Attendance Report", period,
                    ["Code", "Subject", "Instructor", "Lectures", "Attended", "Late", "Absent", "Rate"],
                    rows, {"Subjects": str(len(rows)), "Lectures": str(len(facts.lectures)),
                           "Overall Rate": fmt_percent(rate(att, exp))},
                )

            if report_key == "daily":
                rows = []
                for day, lecs in sorted(facts.group(lambda l: l.date).items(), reverse=True):
                    exp, att, late = facts.totals(lecs)
                    rows.append([fmt_date(day), len(lecs), exp, att, late, max(0, exp - att),
                                 fmt_percent(rate(att, exp))])
                exp, att, _ = facts.totals()
                return ReportData(
                    report_key, "Daily Attendance Report", period,
                    ["Date", "Lectures", "Expected", "Attended", "Late", "Absent", "Rate"],
                    rows, {"Days": str(len(rows)), "Lectures": str(len(facts.lectures)),
                           "Overall Rate": fmt_percent(rate(att, exp))},
                )

            # Monthly
            by_month = defaultdict(list)
            for l in facts.lectures:
                by_month[l.date.strftime("%Y-%m")].append(l)
            rows = []
            for ym, lecs in sorted(by_month.items(), reverse=True):
                exp, att, late = facts.totals(lecs)
                rows.append([ym, len(lecs), exp, att, late, max(0, exp - att), fmt_percent(rate(att, exp))])
            exp, att, _ = facts.totals()
            return ReportData(
                "monthly", "Monthly Attendance Report", period,
                ["Month", "Lectures", "Expected", "Attended", "Late", "Absent", "Rate"],
                rows, {"Months": str(len(rows)), "Lectures": str(len(facts.lectures)),
                       "Overall Rate": fmt_percent(rate(att, exp))},
            )

    def lecture_report(self, lecture_id: int) -> ReportData:
        """Detailed attendance sheet for a single lecture (all students in its section)."""
        p = self.authorize_any(P.VIEW_REPORTS, P.VIEW_ATTENDANCE, P.RECORD_ATTENDANCE)
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None:
                raise NotFoundError("Lecture not found.")
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.VIEW_ATTENDANCE)
            students = list(s.scalars(
                select(Student).where(Student.section_id == lec.section_id, Student.status == StudentStatus.ACTIVE)
                .order_by(Student.full_name)
            ).unique())
            rec_map = {
                r.student_id: r for r in s.scalars(select(Attendance).where(Attendance.lecture_id == lec.id)).unique()
            }
            present = late = excused = absent = 0
            rows = []
            for st in students:
                rec = rec_map.get(st.id)
                if rec is None:
                    status_lbl = "Absent"
                    t_lbl, m_lbl = "—", "—"
                    absent += 1
                else:
                    status_lbl = rec.status.title()
                    t_lbl = fmt_time(rec.recorded_at) if rec.status != AttendanceStatus.ABSENT else "—"
                    m_lbl = rec.method.upper() if rec.method == "qr" else rec.method.title()
                    if rec.status == AttendanceStatus.PRESENT:
                        present += 1
                    elif rec.status == AttendanceStatus.LATE:
                        late += 1
                    elif rec.status == AttendanceStatus.EXCUSED:
                        excused += 1
                    else:
                        absent += 1
                rows.append([st.student_number, st.full_name, lec.section.name, status_lbl, t_lbl, m_lbl])
            total = len(students)
            attended = present + late
            effective_total = max(0, total - excused)
            title = f"{lec.subject.code} — {lec.section.name} ({fmt_date(lec.date)})"
            subtitle = (f"{lec.subject.name} | {fmt_time(lec.start_time)}-{fmt_time(lec.end_time)} "
                        f"| Room: {lec.room or '—'} | Instructor: {lec.instructor_name or lec.subject.instructor_name or '—'}")
            return ReportData(
                f"lecture_{lec.id}", title, subtitle,
                ["Student ID", "Full Name", "Section", "Status", "Check-in Time", "Method"],
                rows,
                {"Enrolled": str(total), "Present": str(present), "Late": str(late),
                 "Excused": str(excused), "Absent": str(absent),
                 "Attendance Rate": fmt_percent(rate(attended, effective_total))},
            )
