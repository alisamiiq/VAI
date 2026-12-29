"""Lectures and attendance session lifecycle."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta

from sqlalchemy import and_, func, select

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P, Principal
from app.models import (
    Attendance, AttendanceMethod, AttendanceStatus, Lecture, LectureStatus, Section, Student, StudentStatus,
    Subject, User,
)
from app.services import scope
from app.services.base import BaseService, clean
from app.utils import validators as v
from app.utils.formatting import iraq_now


def lecture_dict(l: Lecture, attended: int = 0, enrolled: int = 0) -> dict:
    return {
        "id": l.id, "subject_id": l.subject_id, "subject": l.subject.name, "subject_code": l.subject.code,
        "section_id": l.section_id, "section": l.section.name,
        "department": l.section.department.name if l.section.department else "",
        "instructor": l.instructor_name or l.subject.instructor_name or "—",
        "instructor_name": l.instructor_name, "instructor_user_id": l.instructor_user_id,
        "date": l.date, "start_time": l.start_time, "end_time": l.end_time, "room": l.room or "—",
        "attendance_timing": l.attendance_timing or "",
        "status": l.status, "opened_at": l.opened_at, "closed_at": l.closed_at,
        "attended": attended, "enrolled": enrolled,
        "label": f"{l.subject.code} · {l.section.name} · {l.date:%Y-%m-%d} {l.start_time:%H:%M}",
    }


class LectureService(BaseService):
    VIEW = (P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES, P.VIEW_ASSIGNED_SUBJECTS, P.RECORD_ATTENDANCE,
            P.VIEW_ATTENDANCE, P.VIEW_DEPARTMENT_DATA)

    def list_lectures(self, *, date_from: date | None = None, date_to: date | None = None,
                      status: str | None = None, subject_id: int | None = None, section_id: int | None = None,
                      search: str = "") -> list[dict]:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            q = select(Lecture).join(Subject).order_by(Lecture.date.desc(), Lecture.start_time.desc())
            pred = scope.lecture_filter(s, p)
            if pred is not None:
                q = q.where(pred)
            if date_from:
                q = q.where(Lecture.date >= date_from)
            if date_to:
                q = q.where(Lecture.date <= date_to)
            if status:
                q = q.where(Lecture.status == status)
            if subject_id:
                q = q.where(Lecture.subject_id == subject_id)
            if section_id:
                q = q.where(Lecture.section_id == section_id)
            if search := clean(search):
                like = f"%{search}%"
                q = q.where(Subject.name.ilike(like) | Subject.code.ilike(like) | Lecture.room.ilike(like))
            lectures = list(s.scalars(q.limit(1000)).unique())
            return self._decorate(s, lectures)

    def get(self, lecture_id: int) -> dict:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            lec = self._lecture(s, lecture_id)
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.VIEW_ATTENDANCE)
            return self._decorate(s, [lec])[0]

    def save_lecture(self, lecture_id: int | None, data: dict) -> int:
        p = self.authorize_any(P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES)
        subject_id = v.to_int(data.get("subject_id"), "Subject", "subject_id")
        section_id = v.to_int(data.get("section_id"), "Section", "section_id")
        instant = bool(data.get("instant") or data.get("ignore_time"))
        if instant:
            now_dt = iraq_now().replace(second=0, microsecond=0)
            day = v.to_date(data.get("date")) if data.get("date") else now_dt.date()
            start = now_dt.time()
            end_dt = now_dt + timedelta(minutes=90)
            end = time(23, 59) if end_dt.date() > now_dt.date() else end_dt.time()
            if end <= start:
                start = time(0, 0)
                end = time(23, 59)
        else:
            day = v.to_date(data.get("date"))
            start = v.to_time(data.get("start_time"), "start_time")
            end = v.to_time(data.get("end_time"), "end_time")
            if end <= start:
                raise ValidationError("End time must be after start time.", field="end_time")
        instructor_user_id = v.to_int(data.get("instructor_user_id"), "Instructor", "instructor_user_id",
                                      optional=True)
        with self.db.session() as s:
            subject = s.get(Subject, subject_id)
            section = s.get(Section, section_id)
            if subject is None or subject.college_id != p.college_id:
                raise ValidationError("Select a subject.", field="subject_id")
            if section is None or (section.department and section.department.college_id != p.college_id):
                raise ValidationError("Select a section.", field="section_id")
            if section not in subject.sections:
                subject.sections.append(section)
            locked_inst = scope.is_subject_locked_instructor(s, p)
            if locked_inst or not p.has(P.MANAGE_LECTURES):
                if subject.instructor_user_id != p.user_id:
                    raise PermissionDeniedError("لا يمكنك إنشاء محاضرة إلا للمواد المرتبطة بحسابك فقط.")
                instructor = s.get(User, p.user_id)
            else:
                self._require_manage(s, p, subject_id=subject.id, instructor_user_id=instructor_user_id)
                instructor = (
                    s.scalar(select(User).where(User.id == instructor_user_id, scope.user_tenant_filter(s, p)))
                    if instructor_user_id else None
                )
            overlap = select(Lecture.id).where(
                Lecture.section_id == section.id, Lecture.date == day,
                and_(Lecture.start_time < end, Lecture.end_time > start))
            if instant:
                overlap = overlap.where(Lecture.status == LectureStatus.ACTIVE)
            else:
                overlap = overlap.where(Lecture.status != LectureStatus.CLOSED)
            if lecture_id:
                overlap = overlap.where(Lecture.id != lecture_id)
            if s.scalar(overlap) is not None:
                raise ConflictError("This section already has a lecture during that time.", field="start_time")
            if lecture_id:
                lec = self._lecture(s, lecture_id)
                if not scope.can_access_lecture(s, p, lec):
                    raise PermissionDeniedError(P.MANAGE_LECTURES)
                if lec.status == LectureStatus.CLOSED:
                    raise ConflictError("Closed lectures cannot be edited.")
            else:
                lec = Lecture(status=LectureStatus.SCHEDULED)
                s.add(lec)
            lec.subject_id, lec.section_id, lec.date = subject.id, section.id, day
            lec.start_time, lec.end_time = start, end
            lec.room = clean(data.get("room"))[:48]
            t_mode = clean(data.get("attendance_timing"))
            lec.attendance_timing = t_mode if t_mode in ("start", "end") else ""
            lec.instructor_user_id = instructor.id if instructor else subject.instructor_user_id
            lec.instructor_name = (clean(data.get("instructor_name")) or (instructor.name if instructor else "")
                                   or subject.instructor_name)
            s.flush()
            self.audit(s, "lecture.edited" if lecture_id else "lecture.created", principal=p,
                       entity_type="lecture", entity_id=lec.id,
                       details={"subject": subject.code, "section": section.name, "date": day.isoformat()})
            return lec.id

    def delete_lecture(self, lecture_id: int) -> None:
        p = self.authorize_any(P.MANAGE_LECTURES, P.MANAGE_ASSIGNED_LECTURES)
        with self.db.session() as s:
            lec = self._lecture(s, lecture_id)
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.MANAGE_LECTURES)
            self._require_manage(s, p, subject_id=lec.subject_id, instructor_user_id=lec.instructor_user_id)
            records = s.scalar(select(func.count(Attendance.id)).where(Attendance.lecture_id == lecture_id))
            if records and not p.has(P.MANAGE_ATTENDANCE):
                raise PermissionDeniedError(P.MANAGE_ATTENDANCE)
            s.delete(lec)
            self.audit(s, "lecture.deleted", principal=p, entity_type="lecture", entity_id=lecture_id,
                       details={"attendance_records_removed": records})

    # ---- session lifecycle ---------------------------------------------
    def quick_start(self, data: dict) -> dict:
        """1-step shortcut from Dashboard: pick Professor + Subject + Section + Timing and go LIVE immediately."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        subject_id = v.to_int(data.get("subject_id"), "Subject", "subject_id")
        section_id = v.to_int(data.get("section_id"), "Section", "section_id")
        instructor_user_id = v.to_int(data.get("instructor_user_id"), "Professor", "instructor_user_id", optional=True)
        timing = clean(data.get("attendance_timing"))
        if timing not in ("start", "end"):
            timing = str(self.ctx.settings.value("attendance_timing") or "start")
        now_dt = iraq_now().replace(second=0, microsecond=0)
        start_t = now_dt.time()
        end_dt = now_dt + timedelta(minutes=90)
        end_t = time(23, 59) if end_dt.date() > now_dt.date() else end_dt.time()
        if end_t <= start_t:
            start_t = time(0, 0)
            end_t = time(23, 59)

        with self.db.session() as s:
            subject = s.get(Subject, subject_id)
            section = s.get(Section, section_id)
            if subject is None or subject.college_id != p.college_id:
                raise ValidationError("Select a subject.", field="subject_id")
            if section is None or (section.department and section.department.college_id != p.college_id):
                raise ValidationError("Select a section.", field="section_id")
            if section not in subject.sections:
                subject.sections.append(section)
            locked_inst = scope.is_subject_locked_instructor(s, p)
            if locked_inst or not p.has(P.MANAGE_LECTURES):
                if subject.instructor_user_id != p.user_id:
                    raise PermissionDeniedError("لا يمكنك بدء محاضرة إلا للمواد المرتبطة بحسابك فقط.")
                instructor = s.get(User, p.user_id)
            else:
                instructor = (
                    s.scalar(select(User).where(User.id == instructor_user_id, scope.user_tenant_filter(s, p)))
                    if instructor_user_id else None
                )

            # Reuse any currently active lecture for this same subject+section today if present,
            # otherwise create a fresh live session cleanly.
            lec = s.scalar(select(Lecture).where(
                Lecture.subject_id == subject.id, Lecture.section_id == section.id,
                Lecture.date == now_dt.date(), Lecture.status == LectureStatus.ACTIVE,
            ))
            if lec is None:
                lec = Lecture(
                    subject_id=subject.id, section_id=section.id, date=now_dt.date(),
                    start_time=start_t, end_time=end_t,
                    room=clean(data.get("room"))[:48],
                    attendance_timing=timing,
                    instructor_user_id=instructor.id if instructor else subject.instructor_user_id,
                    instructor_name=(clean(data.get("instructor_name")) or (instructor.name if instructor else "")
                                         or subject.instructor_name),
                    status=LectureStatus.ACTIVE, opened_at=now_dt,
                )
                s.add(lec)
                s.flush()
            else:
                lec.attendance_timing = timing
                if instructor is not None:
                    lec.instructor_user_id = instructor.id
                    lec.instructor_name = instructor.name
            self.audit(s, "lecture.quick_started", principal=p, entity_type="lecture", entity_id=lec.id,
                       details={"subject": subject.code, "section": section.name, "timing": timing})
            lid = lec.id
        return self.get(lid)

    def start_session(self, lecture_id: int) -> dict:
        p = self.authorize(P.RECORD_ATTENDANCE)
        with self.db.session() as s:
            lec = self._lecture(s, lecture_id)
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            if lec.status == LectureStatus.CLOSED:
                raise ConflictError("This lecture session is already closed.")
            if lec.status != LectureStatus.ACTIVE:
                lec.status = LectureStatus.ACTIVE
                lec.opened_at = iraq_now().replace(microsecond=0)
                self.audit(s, "lecture.session_started", principal=p, entity_type="lecture", entity_id=lec.id)
        return self.get(lecture_id)

    def close_session(self, lecture_id: int) -> dict:
        """Close the session; optionally auto-mark non-attending students absent."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        auto_absent = bool(self.ctx.settings.value("auto_mark_absent"))
        with self.db.session() as s:
            lec = self._lecture(s, lecture_id)
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            if lec.status != LectureStatus.ACTIVE:
                raise ConflictError("This lecture session is not active.")
            lec.status = LectureStatus.CLOSED
            lec.closed_at = iraq_now().replace(microsecond=0)
            marked = 0
            if auto_absent:
                from sqlalchemy.exc import IntegrityError
                recorded = set(s.scalars(select(Attendance.student_id).where(Attendance.lecture_id == lec.id)))
                for sid in s.scalars(select(Student.id).where(Student.section_id == lec.section_id,
                                                              Student.status == StudentStatus.ACTIVE)):
                    if sid not in recorded:
                        try:
                            with s.begin_nested():
                                s.add(Attendance(student_id=sid, lecture_id=lec.id, date=lec.date,
                                                 status=AttendanceStatus.ABSENT, method=AttendanceMethod.SYSTEM,
                                                 recorded_by=p.user_id, recorded_at=lec.closed_at))
                                s.flush()
                            marked += 1
                        except IntegrityError:
                            pass
            self.audit(s, "lecture.session_closed", principal=p, entity_type="lecture", entity_id=lec.id,
                       details={"absent_marked": marked})
        tg = getattr(self.ctx, "telegram", None)
        if tg is not None:
            tg.notify_lecture_closed(lecture_id, closed_by_user_id=p.user_id)
        nt = getattr(self.ctx, "notifications", None)
        if nt is not None:
            nt.notify_lecture_closed_push(lecture_id)
        return self.get(lecture_id)

    # ---- helpers ------------------------------------------------------------
    def _decorate(self, s, lectures: list[Lecture]) -> list[dict]:
        if not lectures:
            return []
        ids = [l.id for l in lectures]
        attended = dict(s.execute(
            select(Attendance.lecture_id, func.count(Attendance.id))
            .where(Attendance.lecture_id.in_(ids), Attendance.status.in_(AttendanceStatus.ATTENDED))
            .group_by(Attendance.lecture_id)).all())
        enrolled = dict(s.execute(
            select(Student.section_id, func.count(Student.id)).where(Student.status == StudentStatus.ACTIVE)
            .group_by(Student.section_id)).all())
        return [lecture_dict(l, attended.get(l.id, 0), enrolled.get(l.section_id, 0)) for l in lectures]

    @staticmethod
    def _lecture(s, lecture_id: int) -> Lecture:
        lec = s.get(Lecture, lecture_id)
        if lec is None:
            raise NotFoundError("Lecture not found.")
        return lec

    @staticmethod
    def _require_manage(s, p: Principal, *, subject_id: int, instructor_user_id: int | None) -> None:
        if p.has(P.MANAGE_LECTURES) and not scope.is_subject_locked_instructor(s, p):
            return
        if p.has_any(P.MANAGE_ASSIGNED_LECTURES, P.MANAGE_LECTURES):
            assigned = scope.subject_ids(s, p) or set()
            if subject_id in assigned:
                return
        raise PermissionDeniedError("لا يمكنك إدارة محاضرة لمادة غير مرتبطة بحسابك.")
