"""Dashboard aggregates (scoped to what the principal may see)."""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func, select

from app.core.permissions import P
from app.models import Attendance, AttendanceStatus, Lecture, LectureStatus, Section, Student, StudentStatus, Subject
from app.services import analytics, scope
from app.services.base import BaseService
from app.services.lecture_service import lecture_dict
from app.services.attendance_service import record_dict
from app.utils.formatting import rate


class DashboardService(BaseService):
    def overview(self) -> dict:
        p = self.principal()
        if p.is_student_scoped:
            return {"mode": "student"}
        today = date.today()
        with self.db.session() as s:
            lpred = scope.lecture_filter(s, p)
            spred = scope.student_filter(s, p)
            subj_ids = scope.subject_ids(s, p)

            sq = select(func.count(Student.id)).where(Student.status == StudentStatus.ACTIVE)
            if spred is not None:
                sq = sq.where(spred)
            total_students = s.scalar(sq) or 0

            subjects = s.scalar(select(func.count(Subject.id))) if subj_ids is None else len(subj_ids)

            aq = select(func.count(Lecture.id)).where(Lecture.status == LectureStatus.ACTIVE)
            if lpred is not None:
                aq = aq.where(lpred)
            active_lectures = s.scalar(aq) or 0

            today_facts = analytics.load_facts(s, today, today, lecture_pred=lpred)
            pq = (select(func.count(func.distinct(Attendance.student_id))).join(Attendance.lecture)
                  .where(Attendance.date == today, Attendance.status.in_(AttendanceStatus.ATTENDED)))
            if lpred is not None:
                pq = pq.where(lpred)
            present_today = s.scalar(pq) or 0
            expected_students = self._expected_students_today(s, today_facts)
            absent_today = max(0, expected_students - present_today)

            month = analytics.load_facts(s, today - timedelta(days=29), today, lecture_pred=lpred)
            exp, att, _ = month.totals()
            attendance_rate = rate(att, exp)

            # Daily (14 days)
            daily = []
            by_day = month.group(lambda l: l.date)
            for i in range(13, -1, -1):
                d = today - timedelta(days=i)
                e, a, _ = month.totals(by_day.get(d, []))
                daily.append({"label": d.strftime("%d %b"), "value": rate(a, e) or 0.0, "count": a})

            # Weekly (8 weeks)
            start8 = today - timedelta(days=today.weekday()) - timedelta(weeks=7)
            weeks_facts = analytics.load_facts(s, start8, today, lecture_pred=lpred)
            by_week = weeks_facts.group(lambda l: (l.date - start8).days // 7)
            weekly = []
            for w in range(8):
                e, a, _ = weeks_facts.totals(by_week.get(w, []))
                weekly.append({"label": (start8 + timedelta(weeks=w)).strftime("W%V"), "value": rate(a, e) or 0.0})

            # By section / subject (30 days)
            sec_names = dict(s.execute(select(Section.id, Section.name)).all())
            by_section = [{"label": sec_names.get(k, "?"), "value": rate(*month.totals(v)[1::-1]) or 0.0}
                          for k, v in month.group(lambda l: l.section_id).items()]
            subj_names = dict(s.execute(select(Subject.id, Subject.code)).all())
            by_subject = [{"label": subj_names.get(k, "?"), "value": rate(*month.totals(v)[1::-1]) or 0.0}
                          for k, v in month.group(lambda l: l.subject_id).items()]

            # Today's lectures & recent check-ins
            tq = select(Lecture).where(Lecture.date == today).order_by(Lecture.start_time)
            if lpred is not None:
                tq = tq.where(lpred)
            todays = [lecture_dict(l, today_facts.attended.get(l.id, 0), today_facts.enrolled.get(l.section_id, 0))
                      for l in s.scalars(tq).unique()]
            rq = (select(Attendance).join(Attendance.lecture)
                  .where(Attendance.status.in_(AttendanceStatus.ATTENDED))
                  .order_by(Attendance.recorded_at.desc()).limit(8))
            if lpred is not None:
                rq = rq.where(lpred)
            recent = [record_dict(r) for r in s.scalars(rq).unique()]

            # Absence warnings (10%+ First Warning, 15%+ Final Warning, 20%+ Dismissal Risk)
            at_risk = []
            st_q = select(Student).where(Student.status == StudentStatus.ACTIVE)
            if spred is not None:
                st_q = st_q.where(spred)
            for st in s.scalars(st_q.limit(500)).unique():
                st_s = analytics.student_stats(s, st)
                if st_s["expected"] <= 0 or st_s["absent"] <= 0:
                    continue
                abs_pct = round(100.0 * st_s["absent"] / st_s["expected"], 1)
                if abs_pct >= 10.0:
                    level = "dismissal" if abs_pct >= 20.0 else ("final" if abs_pct >= 15.0 else "first")
                    at_risk.append({
                        "id": st.id, "student_number": st.student_number, "full_name": st.full_name,
                        "section": st.section.name if st.section else "—",
                        "absent": st_s["absent"], "expected": st_s["expected"],
                        "absence_pct": abs_pct, "level": level,
                    })
            at_risk.sort(key=lambda x: -x["absence_pct"])

        return {
            "mode": "staff",
            "kpis": {
                "total_students": total_students, "present_today": present_today, "absent_today": absent_today,
                "attendance_rate": attendance_rate or 0.0, "active_lectures": active_lectures,
                "subjects": subjects or 0,
            },
            "daily": daily, "weekly": weekly,
            "by_section": sorted(by_section, key=lambda x: -x["value"])[:8],
            "by_subject": sorted(by_subject, key=lambda x: -x["value"])[:8],
            "today_lectures": todays, "recent": recent, "at_risk": at_risk[:12],
            "can_record": p.has(P.RECORD_ATTENDANCE),
            "university_name": str(self.ctx.settings.value("university_name") or ""),
            "college_name": str(self.ctx.settings.value("college_name") or ""),
        }

    @staticmethod
    def _expected_students_today(s, facts: analytics.Facts) -> int:
        sections = {l.section_id for l in facts.lectures}
        return sum(facts.enrolled.get(sec, 0) for sec in sections)
