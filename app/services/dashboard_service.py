"""Dashboard aggregates (scoped to what the principal may see)."""
from __future__ import annotations

from datetime import date, timedelta

from sqlalchemy import func, select

from app.core.exceptions import PermissionDeniedError
from app.core.permissions import P
from app.models import (
    Attendance, AttendanceStatus, AuditLog, Department, Lecture, LectureStatus,
    Section, Student, StudentStatus, Subject, User,
)
from app.services import analytics, scope
from app.services.base import BaseService
from app.services.lecture_service import lecture_dict
from app.services.attendance_service import record_dict
from app.utils.formatting import iraq_now, rate


class DashboardService(BaseService):
    def overview(self) -> dict:
        p = self.principal()
        if p.role == "Student" or p.is_student_scoped:
            return {"mode": "student"}
        today = iraq_now().date()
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

            # Absence warnings (10%+ First Warning, 15%+ Final Warning, 20%+ Dismissal Risk) — bulk queries (no N+1)
            at_risk = []
            st_q = select(Student).where(Student.status == StudentStatus.ACTIVE)
            if spred is not None:
                st_q = st_q.where(spred)
            active_students = list(s.scalars(st_q).unique())
            if active_students:
                stu_ids = [st.id for st in active_students]
                sec_ids = list({st.section_id for st in active_students if st.section_id})
                held_q = (
                    select(Lecture.section_id, func.count(Lecture.id))
                    .where(Lecture.section_id.in_(sec_ids), Lecture.status.in_(analytics.HELD))
                    .group_by(Lecture.section_id)
                )
                if lpred is not None:
                    held_q = held_q.where(lpred)
                held_by_sec = dict(s.execute(held_q).all()) if sec_ids else {}

                att_q = (
                    select(Attendance.student_id, Attendance.status, func.count(Attendance.id))
                    .join(Lecture, Attendance.lecture_id == Lecture.id)
                    .where(Attendance.student_id.in_(stu_ids))
                    .group_by(Attendance.student_id, Attendance.status)
                )
                if lpred is not None:
                    att_q = att_q.where(lpred)
                stu_att: dict[int, dict[str, int]] = {}
                for sid_a, st_code, cnt in s.execute(att_q).all():
                    stu_att.setdefault(sid_a, {})[st_code] = cnt

                for st in active_students:
                    by_st = stu_att.get(st.id, {})
                    present_c = by_st.get(AttendanceStatus.PRESENT, 0)
                    late_c = by_st.get(AttendanceStatus.LATE, 0)
                    excused_c = by_st.get(AttendanceStatus.EXCUSED, 0)
                    absent_rec = by_st.get(AttendanceStatus.ABSENT, 0)
                    attended_c = present_c + late_c
                    held_c = held_by_sec.get(st.section_id, 0) if st.section_id else 0
                    expected_c = max(held_c, attended_c + excused_c + absent_rec)
                    absent_c = max(0, expected_c - attended_c - excused_c)
                    eff_exp = max(0, expected_c - excused_c)
                    if eff_exp <= 0 or absent_c <= 0:
                        continue
                    abs_pct = round(100.0 * absent_c / eff_exp, 1)
                    if abs_pct >= 10.0:
                        level = "dismissal" if abs_pct >= 20.0 else ("final" if abs_pct >= 15.0 else "first")
                        at_risk.append({
                            "id": st.id, "student_number": st.student_number, "full_name": st.full_name,
                            "section": st.section.name if st.section else "—",
                            "absent": absent_c, "expected": expected_c,
                            "absence_pct": abs_pct, "level": level,
                        })
            at_risk.sort(key=lambda x: -x["absence_pct"])

        with self.db.session() as s:
            uni_name, col_name = scope.tenant_institution_names(s, p, self.ctx.settings)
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
            "can_record": p.role != "Student" and p.has(P.RECORD_ATTENDANCE),
            "can_manage_settings": p.has(P.MANAGE_SETTINGS),
            "university_name": uni_name,
            "college_name": col_name,
            "college_named": bool(self.ctx.settings.raw_college_value(p.college_id, "college_name")) if p.college_id is not None else True,
        }

    @staticmethod
    def _expected_students_today(s, facts: analytics.Facts) -> int:
        sections = {l.section_id for l in facts.lectures}
        return sum(facts.enrolled.get(sec, 0) for sec in sections)

    def master_overview(
        self,
        *,
        department_id: int | None = None,
        date_from: date | None = None,
        date_to: date | None = None,
    ) -> dict:
        """Primary-Administrator-only command center across all departments, sections,
        professors, lectures, attendance/absences, and accounts/synced installations."""
        p = self.principal()
        if not p.is_primary:
            raise PermissionDeniedError("Primary administrator access required.")

        d_to = date_to or iraq_now().date()
        d_from = date_from or (d_to - timedelta(days=365))

        with self.db.session() as s:
            users = list(s.scalars(select(User).where(scope.user_tenant_filter(s, p)).order_by(User.id.asc())).unique())
            user_by_id = {u.id: u for u in users}
            all_depts = list(s.scalars(select(Department).where(scope.department_filter(s, p)).order_by(Department.name)).unique())
            dept_filter_list = [d for d in all_depts if department_id is None or d.id == department_id]
            dept_ids = {d.id for d in dept_filter_list}

            sections = list(s.scalars(select(Section).order_by(Section.department_id, Section.name)).unique())
            sec_by_dept: dict[int, list[Section]] = {}
            for sec in sections:
                if sec.department_id in dept_ids:
                    sec_by_dept.setdefault(sec.department_id, []).append(sec)

            st_pred = scope.student_filter(s, p)
            st_q = select(Student).order_by(Student.full_name)
            if st_pred is not None:
                st_q = st_q.where(st_pred)
            students = list(s.scalars(st_q).unique())
            students_by_sec: dict[int, list[Student]] = {}
            for st in students:
                if st.section_id is not None:
                    students_by_sec.setdefault(st.section_id, []).append(st)

            lq = select(Lecture).where(Lecture.date >= d_from, Lecture.date <= d_to).order_by(
                Lecture.date.desc(), Lecture.start_time.desc()
            )
            lectures = list(s.scalars(lq).unique())
            lectures_by_sec: dict[int, list[Lecture]] = {}
            lec_ids_in_scope: set[int] = set()
            for lec in lectures:
                if lec.section and lec.section.department_id in dept_ids:
                    lectures_by_sec.setdefault(lec.section_id, []).append(lec)
                    lec_ids_in_scope.add(lec.id)

            att_by_lec: dict[int, dict[str, int]] = {}
            att_by_student: dict[int, dict[str, int]] = {}
            if lec_ids_in_scope:
                att_rows = list(s.scalars(
                    select(Attendance).where(Attendance.lecture_id.in_(lec_ids_in_scope))
                ))
                for a in att_rows:
                    lb = att_by_lec.setdefault(a.lecture_id, {"present": 0, "late": 0, "excused": 0, "absent": 0})
                    sb = att_by_student.setdefault(a.student_id, {"present": 0, "late": 0, "excused": 0, "absent": 0})
                    if a.status == AttendanceStatus.PRESENT:
                        lb["present"] += 1
                        sb["present"] += 1
                    elif a.status == AttendanceStatus.LATE:
                        lb["late"] += 1
                        sb["late"] += 1
                    elif a.status == AttendanceStatus.EXCUSED:
                        lb["excused"] += 1
                        sb["excused"] += 1
                    elif a.status == AttendanceStatus.ABSENT:
                        lb["absent"] += 1
                        sb["absent"] += 1

            departments_out: list[dict] = []
            g_sections = g_students = g_lectures = g_present = g_late = g_absent = g_expected = 0

            for dept in dept_filter_list:
                d_secs = sec_by_dept.get(dept.id, [])
                d_students = d_lectures = d_present = d_late = d_absent = d_expected = 0
                sections_out: list[dict] = []

                for sec in d_secs:
                    s_students = students_by_sec.get(sec.id, [])
                    active_count = sum(1 for st in s_students if st.status == StudentStatus.ACTIVE)
                    s_lectures = lectures_by_sec.get(sec.id, [])
                    s_present = s_late = s_absent = s_expected = 0

                    lectures_out: list[dict] = []
                    for lec in s_lectures:
                        lc = att_by_lec.get(lec.id, {"present": 0, "late": 0, "excused": 0, "absent": 0})
                        att_cnt = lc["present"] + lc["late"]
                        exc_cnt = lc.get("excused", 0)
                        exp_cnt = max(active_count, att_cnt + exc_cnt + lc["absent"])
                        abs_cnt = max(lc["absent"], max(0, exp_cnt - att_cnt - exc_cnt)) if lec.status == LectureStatus.CLOSED else lc["absent"]
                        s_present += lc["present"]
                        s_late += lc["late"]
                        s_absent += abs_cnt
                        s_expected += max(0, exp_cnt - exc_cnt)
                        instr_name = lec.instructor_name or (lec.subject.instructor_name if lec.subject else "")
                        if not instr_name and lec.subject and lec.subject.instructor_user_id:
                            iu = user_by_id.get(lec.subject.instructor_user_id)
                            instr_name = iu.name if iu else ""
                        lectures_out.append({
                            "id": lec.id,
                            "date": lec.date.isoformat(),
                            "start_time": lec.start_time.strftime("%H:%M"),
                            "end_time": lec.end_time.strftime("%H:%M"),
                            "room": lec.room or "—",
                            "subject_code": lec.subject.code if lec.subject else "—",
                            "subject_name": lec.subject.name if lec.subject else "—",
                            "instructor": instr_name or "—",
                            "status": str(lec.status),
                            "enrolled": active_count,
                            "present": lc["present"],
                            "late": lc["late"],
                            "absent": abs_cnt,
                            "attendance_rate": rate(att_cnt, max(0, exp_cnt - exc_cnt)) or 0.0,
                        })

                    subjects_out: list[dict] = []
                    for sub in sorted(sec.subjects, key=lambda x: x.code):
                        iu = user_by_id.get(sub.instructor_user_id) if sub.instructor_user_id else None
                        iname = sub.instructor_name or (iu.name if iu else "—")
                        iuser = iu.username if iu else ""
                        subjects_out.append({
                            "id": sub.id,
                            "code": sub.code,
                            "name": sub.name,
                            "instructor_name": iname,
                            "instructor_username": iuser,
                        })

                    students_out: list[dict] = []
                    lec_count = len(s_lectures)
                    closed_count = sum(1 for l in s_lectures if l.status == LectureStatus.CLOSED)
                    for st in s_students:
                        sc = att_by_student.get(st.id, {"present": 0, "late": 0, "excused": 0, "absent": 0})
                        st_att = sc["present"] + sc["late"]
                        st_exc = sc.get("excused", 0)
                        st_exp = max(closed_count, st_att + st_exc + sc["absent"])
                        st_abs = max(sc["absent"], max(0, st_exp - st_att - st_exc))
                        st_eff_exp = max(0, st_exp - st_exc)
                        students_out.append({
                            "id": st.id,
                            "student_number": st.student_number,
                            "full_name": st.full_name,
                            "status": str(st.status),
                            "present": sc["present"],
                            "late": sc["late"],
                            "excused": st_exc,
                            "absent": st_abs,
                            "expected": st_exp,
                            "attendance_rate": rate(st_att, st_eff_exp) or 0.0,
                        })

                    d_students += len(s_students)
                    d_lectures += lec_count
                    d_present += s_present
                    d_late += s_late
                    d_absent += s_absent
                    d_expected += s_expected

                    sections_out.append({
                        "id": sec.id,
                        "name": sec.name,
                        "student_count": len(s_students),
                        "lecture_count": lec_count,
                        "present": s_present,
                        "late": s_late,
                        "absent": s_absent,
                        "attendance_rate": rate(s_present + s_late, s_expected) or 0.0,
                        "subjects": subjects_out,
                        "lectures": lectures_out[:40],
                        "students": students_out,
                    })

                g_sections += len(d_secs)
                g_students += d_students
                g_lectures += d_lectures
                g_present += d_present
                g_late += d_late
                g_absent += d_absent
                g_expected += d_expected

                departments_out.append({
                    "id": dept.id,
                    "name": dept.name,
                    "section_count": len(d_secs),
                    "student_count": d_students,
                    "lecture_count": d_lectures,
                    "present": d_present,
                    "late": d_late,
                    "absent": d_absent,
                    "attendance_rate": rate(d_present + d_late, d_expected) or 0.0,
                    "sections": sections_out,
                })

            all_subjects = list(s.scalars(select(Subject)).unique())
            subj_by_user: dict[int, list[Subject]] = {}
            for sub in all_subjects:
                if sub.instructor_user_id:
                    subj_by_user.setdefault(sub.instructor_user_id, []).append(sub)

            rec_counts = dict(s.execute(
                select(Attendance.recorded_by, func.count(Attendance.id))
                .where(Attendance.recorded_by.is_not(None))
                .group_by(Attendance.recorded_by)
            ).all())
            lec_by_sub_id = dict(s.execute(
                select(Lecture.subject_id, func.count(Lecture.id))
                .where(Lecture.date >= d_from, Lecture.date <= d_to)
                .group_by(Lecture.subject_id)
            ).all())

            accounts_out: list[dict] = []
            for u in users:
                if u.role and u.role.name == "Student":
                    continue
                u_subs = subj_by_user.get(u.id, [])
                u_lecs = sum(lec_by_sub_id.get(sub.id, 0) for sub in u_subs)
                accounts_out.append({
                    "id": u.id,
                    "name": u.name,
                    "username": u.username,
                    "role": u.role.name,
                    "is_active": u.is_active,
                    "last_login_at": u.last_login_at,
                    "subjects_count": len(u_subs),
                    "subjects_list": [f"{sub.code} — {sub.name}" for sub in u_subs],
                    "lectures_count": u_lecs,
                    "attendance_recorded": int(rec_counts.get(u.id, 0)),
                })

            user_ids_set = set(user_by_id.keys())
            logs_q = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(25)
            if p.college_id is not None or p.university_id is not None:
                logs_q = select(AuditLog).where(AuditLog.user_id.in_(user_ids_set or {-1})).order_by(AuditLog.created_at.desc()).limit(25)
            logs = list(s.scalars(logs_q))
            activity_out = [{
                "created_at": lg.created_at,
                "actor": lg.actor or "system",
                "action": lg.action,
                "entity_type": lg.entity_type,
                "entity_id": lg.entity_id,
                "result": lg.result,
                "details": lg.details,
            } for lg in logs]

        return {
            "date_from": d_from.isoformat(),
            "date_to": d_to.isoformat(),
            "all_departments": [{"id": d.id, "name": d.name} for d in all_depts],
            "kpis": {
                "departments": len(departments_out),
                "sections": g_sections,
                "students": g_students,
                "accounts": len(accounts_out),
                "lectures": g_lectures,
                "present": g_present,
                "late": g_late,
                "absent": g_absent,
                "attendance_rate": rate(g_present + g_late, g_expected) or 0.0,
            },
            "departments": departments_out,
            "accounts": accounts_out,
            "recent_activity": activity_out,
        }
