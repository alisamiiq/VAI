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
    ("student", "حضور الطلبة"),
    ("section", "حضور الشعب"),
    ("subject", "حضور المواد"),
    ("daily", "الحضور اليومي"),
    ("monthly", "الحضور الشهري"),
    ("absence", "تقرير الغيابات والإنذارات"),
    ("percentage", "نسب الحضور"),
]


class ReportService(BaseService):
    def generate(self, report_key: str, *, date_from: date | None = None, date_to: date | None = None,
                 section_id: int | None = None, subject_id: int | None = None) -> ReportData:
        p = self.authorize(P.VIEW_REPORTS)
        period = f"من {fmt_date(date_from)} إلى {fmt_date(date_to)}" if date_from or date_to else "كامل الفترة"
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
                stats_map = analytics.bulk_student_stats(s, students, date_from, date_to)
                raw_rows = []
                total_exp = total_att = total_abs = 0
                for st in students:
                    st_stats = stats_map[st.id]
                    if report_key == "absence" and st_stats["absent"] == 0:
                        continue
                    eff_exp = max(0, st_stats["expected"] - st_stats.get("excused", 0))
                    total_exp += eff_exp
                    total_att += st_stats["attended"]
                    total_abs += st_stats["absent"]
                    pct = st_stats["rate"]
                    if report_key == "absence":
                        abs_pct = round(100.0 * st_stats["absent"] / eff_exp, 1) if eff_exp else 0.0
                        if abs_pct >= 20.0:
                            standing = "✖ خطر حرمان (20%+)"
                        elif abs_pct >= 15.0:
                            standing = "⚠️ إنذار نهائي (15%+)"
                        elif abs_pct >= 10.0:
                            standing = "⚠️ إنذار أول (10%+)"
                        else:
                            standing = "✔ طبيعي"
                        raw_rows.append([
                            st.student_number, st.full_name,
                            st.department.name if st.department else "—",
                            st.section.name if st.section else "—",
                            st_stats["expected"], st_stats["absent"], fmt_percent(pct), standing,
                        ])
                    elif report_key == "percentage":
                        raw_rows.append([
                            st.student_number, st.full_name,
                            st.section.name if st.section else "—",
                            st_stats["attended"], st_stats["expected"], fmt_percent(pct),
                            "✖ أقل من الحد المطلوب" if (pct is not None and pct < low_cut) else "✔ وضع جيد",
                        ])
                    else:
                        raw_rows.append([
                            st.student_number, st.full_name,
                            st.section.name if st.section else "—",
                            st_stats["present"], st_stats["late"], st_stats["absent"],
                            st_stats["expected"], fmt_percent(pct),
                        ])
                if report_key == "absence":
                    raw_rows.sort(key=lambda r: (-r[5], r[1]))
                    cols = ["التسلسل", "الرقم الجامعي", "اسم الطالب", "القسم", "الشعبة", "إجمالي المحاضرات", "عدد الغيابات", "نسبة الحضور", "مستوى الإنذار"]
                    title = "تقرير الغيابات والإنذارات"
                elif report_key == "percentage":
                    raw_rows.sort(key=lambda r: (101 if r[5] == "—" else float(r[5].rstrip("%"))))
                    cols = ["التسلسل", "الرقم الجامعي", "اسم الطالب", "الشعبة", "مرات الحضور", "إجمالي المحاضرات", "نسبة الحضور", "التقييم"]
                    title = "تقرير نسب الحضور"
                else:
                    cols = ["التسلسل", "الرقم الجامعي", "اسم الطالب", "الشعبة", "حاضر", "متأخر", "غائب", "إجمالي المحاضرات", "نسبة الحضور"]
                    title = "تقرير حضور الطلبة"
                rows = [[i, *r] for i, r in enumerate(raw_rows, start=1)]
                return ReportData(report_key, title, period, cols, rows, {
                    "عدد الطلبة": str(len(rows)), "إجمالي الحضور": str(total_att),
                    "إجمالي الغيابات": str(total_abs), "نسبة الحضور العامة": fmt_percent(rate(total_att, total_exp)),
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
                    report_key, "تقرير حضور الشعب", period,
                    ["الشعبة", "القسم", "عدد الطلبة", "عدد المحاضرات", "حاضر", "متأخر", "غائب", "نسبة الحضور"],
                    rows, {"عدد الشعب": str(len(rows)), "عدد المحاضرات": str(len(facts.lectures)),
                           "نسبة الحضور العامة": fmt_percent(rate(att, exp))},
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
                    report_key, "تقرير حضور المواد", period,
                    ["رمز المادة", "اسم المادة", "التدريسي", "عدد المحاضرات", "حاضر", "متأخر", "غائب", "نسبة الحضور"],
                    rows, {"عدد المواد": str(len(rows)), "عدد المحاضرات": str(len(facts.lectures)),
                           "نسبة الحضور العامة": fmt_percent(rate(att, exp))},
                )

            if report_key == "daily":
                rows = []
                for day, lecs in sorted(facts.group(lambda l: l.date).items(), reverse=True):
                    exp, att, late = facts.totals(lecs)
                    rows.append([fmt_date(day), len(lecs), exp, att, late, max(0, exp - att),
                                 fmt_percent(rate(att, exp))])
                exp, att, _ = facts.totals()
                return ReportData(
                    report_key, "تقرير الحضور اليومي", period,
                    ["التاريخ", "عدد المحاضرات", "المتوقع حضورهم", "حاضر", "متأخر", "غائب", "نسبة الحضور"],
                    rows, {"عدد الأيام": str(len(rows)), "عدد المحاضرات": str(len(facts.lectures)),
                           "نسبة الحضور العامة": fmt_percent(rate(att, exp))},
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
                "monthly", "تقرير الحضور الشهري", period,
                ["الشهر", "عدد المحاضرات", "المتوقع حضورهم", "حاضر", "متأخر", "غائب", "نسبة الحضور"],
                rows, {"عدد الأشهر": str(len(rows)), "عدد المحاضرات": str(len(facts.lectures)),
                       "نسبة الحضور العامة": fmt_percent(rate(att, exp))},
            )

    def lecture_report(self, lecture_id: int) -> ReportData:
        """Detailed Arabic attendance sheet for a single lecture (all students in its section)."""
        from app.reports.excel_exporter import ar_attendance_status, ar_method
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
            for idx, st in enumerate(students, start=1):
                rec = rec_map.get(st.id)
                if rec is None:
                    status_lbl = ar_attendance_status("absent")
                    t_lbl, m_lbl = "—", "—"
                    absent += 1
                else:
                    status_lbl = ar_attendance_status(rec.status)
                    t_lbl = fmt_time(rec.recorded_at) if rec.status != AttendanceStatus.ABSENT else "—"
                    m_lbl = ar_method(rec.method) if rec.status != AttendanceStatus.ABSENT else "—"
                    if rec.status == AttendanceStatus.PRESENT:
                        present += 1
                    elif rec.status == AttendanceStatus.LATE:
                        late += 1
                    elif rec.status == AttendanceStatus.EXCUSED:
                        excused += 1
                    else:
                        absent += 1
                rows.append([idx, st.student_number, st.full_name, lec.section.name, status_lbl, t_lbl, m_lbl])
            total = len(students)
            attended = present + late
            effective_total = max(0, total - excused)
            title = f"حضور {lec.subject.name} — {lec.section.name}"
            subtitle = (
                f"المادة: {lec.subject.code} — {lec.subject.name} | الشعبة: {lec.section.name} "
                f"| التاريخ: {fmt_date(lec.date)} | الوقت: {fmt_time(lec.start_time)} - {fmt_time(lec.end_time)} "
                f"| القاعة: {lec.room or '—'} | التدريسي: {lec.instructor_name or lec.subject.instructor_name or '—'}"
            )
            return ReportData(
                f"lecture_{lec.id}", title, subtitle,
                ["التسلسل", "الرقم الجامعي", "اسم الطالب", "الشعبة", "الحضور", "وقت التسجيل", "طريقة التسجيل"],
                rows,
                {"عدد الطلبة": str(total), "حاضر": str(present), "متأخر": str(late),
                 "مجاز": str(excused), "غائب": str(absent),
                 "نسبة الحضور": fmt_percent(rate(attended, effective_total))},
            )
