"""Attendance recording and records management.

Device-agnostic: callers pass an identity (fingerprint template id or student
id). Which biometric hardware produced it is irrelevant here.
"""
from __future__ import annotations

import enum
import json
import math
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ConflictError, NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.models import (
    Attendance, AttendanceMethod, AttendanceStatus, Lecture, LectureStatus, Student, StudentStatus, Subject,
)
from app.services import scope
from app.services.base import BaseService, clean
from app.services.lecture_service import lecture_dict
from app.utils.formatting import iraq_now
from app.services.student_service import _parse_stored_descriptors, _validate_face_descriptor, student_dict
from app.utils.qrcode_svg import parse_student_qr


class ScanOutcome(str, enum.Enum):
    SUCCESS = "success"
    NOT_FOUND = "not_found"
    NOT_ASSIGNED = "not_assigned"
    DUPLICATE = "duplicate"
    INACTIVE = "inactive"
    NO_SESSION = "no_session"


OUTCOME_TITLES = {
    ScanOutcome.SUCCESS: "Attendance Recorded",
    ScanOutcome.NOT_FOUND: "Student Not Found",
    ScanOutcome.NOT_ASSIGNED: "Student Not Assigned to This Section",
    ScanOutcome.DUPLICATE: "Attendance Already Recorded",
    ScanOutcome.INACTIVE: "Student Account Inactive",
    ScanOutcome.NO_SESSION: "No Active Session",
}


@dataclass
class ScanResult:
    outcome: ScanOutcome
    title: str
    message: str = ""
    student: dict | None = None
    lecture: dict | None = None
    status: str | None = None
    recorded_at: datetime | None = None
    extra: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.outcome is ScanOutcome.SUCCESS


def record_dict(r: Attendance) -> dict:
    l = r.lecture
    return {
        "id": r.id, "student_id": r.student_id, "student": r.student.full_name,
        "student_number": r.student.student_number, "subject": l.subject.name, "subject_code": l.subject.code,
        "subject_id": l.subject_id, "section": l.section.name, "section_id": l.section_id,
        "lecture_id": l.id, "lecture": f"{l.subject.code} {l.start_time:%H:%M}-{l.end_time:%H:%M}",
        "date": r.date, "time": r.recorded_at, "status": r.status, "method": r.method,
    }


class AttendanceService(BaseService):
    VIEW = (P.VIEW_ATTENDANCE, P.MANAGE_ATTENDANCE, P.RECORD_ATTENDANCE, P.VIEW_OWN_RECORDS,
            P.VIEW_OWN_ATTENDANCE, P.VIEW_DEPARTMENT_DATA)

    # ---- recording -------------------------------------------------------
    def record_by_fingerprint(self, lecture_id: int, fingerprint_id: str) -> ScanResult:
        return self._record(lecture_id, AttendanceMethod.BIOMETRIC,
                            lambda s: s.scalar(select(Student).where(Student.fingerprint_id == fingerprint_id)),
                            identity=fingerprint_id)

    def record_manual(self, lecture_id: int, student_id: int) -> ScanResult:
        return self._record(lecture_id, AttendanceMethod.MANUAL, lambda s: s.get(Student, student_id),
                            identity=str(student_id))

    def record_by_qr(self, lecture_id: int | None, qr_payload: str) -> ScanResult:
        """Record attendance from a Student ID QR code.

        If ``lecture_id`` is ``None``, automatically resolves the currently
        active lecture open for the instructor / student's section.
        """
        p = self.authorize(P.RECORD_ATTENDANCE)
        secret = self.ctx.config.auth_secret or "VAI-QR-KEY"
        student_num, sig_ok = parse_student_qr(qr_payload, secret=secret)
        if student_num and not sig_ok:
            import hmac as _hmac
            with self.db.session() as s:
                st_chk = s.scalar(select(Student).where(func.lower(Student.student_number) == student_num.lower()))
                if st_chk is not None and st_chk.qr_payload and _hmac.compare_digest(st_chk.qr_payload.strip(), qr_payload.strip()):
                    sig_ok = True
        if not student_num or not sig_ok:
            return ScanResult(ScanOutcome.NOT_FOUND, OUTCOME_TITLES[ScanOutcome.NOT_FOUND],
                              "Invalid or tampered Student QR Code.")

        if lecture_id is None:
            with self.db.session() as s:
                q = select(Lecture).where(Lecture.status == LectureStatus.ACTIVE).order_by(Lecture.opened_at.desc())
                pred = scope.lecture_filter(s, p)
                if pred is not None:
                    q = q.where(pred)
                active = list(s.scalars(q).unique())
                if not active:
                    return ScanResult(ScanOutcome.NO_SESSION, OUTCOME_TITLES[ScanOutcome.NO_SESSION],
                                      "No active lecture session is currently open.")
                st = s.scalar(select(Student).where(func.lower(Student.student_number) == student_num.lower()))
                match = next((l for l in active if st and l.section_id == st.section_id), active[0])
                lecture_id = match.id

        return self._record(
            lecture_id,
            AttendanceMethod.QR,
            lambda s: s.scalar(select(Student).where(func.lower(Student.student_number) == student_num.lower())),
            identity=student_num,
        )

    def record_by_nfc(self, lecture_id: int | None, *, nfc_uid: str = "", qr_payload: str = "") -> ScanResult:
        """Record attendance via NFC card tap (hardware UID or signed NDEF VAI payload)."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        uid = clean(nfc_uid)
        payload = clean(qr_payload)
        if not uid and not payload:
            raise ValidationError("Tap a valid NFC card or enter NFC UID.")

        lookup_num: str | None = None
        if payload and payload.upper().startswith("VAI:STU:"):
            secret = self.ctx.config.auth_secret or "VAI-QR-KEY"
            num, sig_ok = parse_student_qr(payload, secret=secret)
            if num and not sig_ok:
                import hmac as _hmac
                with self.db.session() as s:
                    st_chk = s.scalar(select(Student).where(func.lower(Student.student_number) == num.lower()))
                    if st_chk is not None and st_chk.qr_payload and _hmac.compare_digest(st_chk.qr_payload.strip(), payload.strip()):
                        sig_ok = True
            if not num or not sig_ok:
                return ScanResult(ScanOutcome.NOT_FOUND, OUTCOME_TITLES[ScanOutcome.NOT_FOUND],
                                  "Invalid or tampered NFC NDEF signature.")
            lookup_num = num

        if lecture_id is None:
            with self.db.session() as s:
                q = select(Lecture).where(Lecture.status == LectureStatus.ACTIVE).order_by(Lecture.opened_at.desc())
                pred = scope.lecture_filter(s, p)
                if pred is not None:
                    q = q.where(pred)
                active = list(s.scalars(q).unique())
                if not active:
                    return ScanResult(ScanOutcome.NO_SESSION, OUTCOME_TITLES[ScanOutcome.NO_SESSION],
                                      "No active lecture session is currently open.")
                st_match = None
                if lookup_num is not None:
                    st_match = s.scalar(select(Student).where(func.lower(Student.student_number) == lookup_num.lower()))
                else:
                    lk = (uid or payload).strip().lower()
                    st_match = s.scalar(select(Student).where(
                        or_(func.lower(Student.nfc_uid) == lk, func.lower(Student.student_number) == lk)
                    ))
                match = next((l for l in active if st_match and l.section_id == st_match.section_id), active[0])
                lecture_id = match.id

        if lookup_num is not None:
            return self._record(
                lecture_id, AttendanceMethod.NFC,
                lambda s: s.scalar(select(Student).where(func.lower(Student.student_number) == lookup_num.lower())),
                identity=lookup_num,
            )

        lookup = (uid or payload).strip()
        return self._record(
            lecture_id, AttendanceMethod.NFC,
            lambda s: s.scalar(select(Student).where(
                or_(func.lower(Student.nfc_uid) == lookup.lower(),
                    func.lower(Student.student_number) == lookup.lower())
            )),
            identity=lookup,
        )

    def face_descriptors_for_lecture(self, lecture_id: int) -> dict:
        """Return enrolled 128-D face descriptors for active students in the lecture's section."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None or not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            all_students = list(s.scalars(
                select(Student).where(
                    Student.section_id == lec.section_id,
                    Student.status == StudentStatus.ACTIVE,
                ).order_by(Student.full_name)
            ))
            faces: list[dict] = []
            for st in all_students:
                if not st.face_descriptor:
                    continue
                templates = _parse_stored_descriptors(st.face_descriptor)
                if templates:
                    faces.append({
                        "student_id": st.id,
                        "student_number": st.student_number,
                        "full_name": st.full_name,
                        "descriptor": templates[0],
                        "descriptors": templates,
                    })
            return {
                "lecture_id": lec.id,
                "section": lec.section.name if lec.section else "—",
                "enrolled_total": len(all_students),
                "enrolled_faces": len(faces),
                "faces": faces,
            }

    def record_by_face(self, lecture_id: int | None, descriptor: list[float], *, threshold: float = 0.58) -> ScanResult:
        """Verify a 128-D face descriptor server-side via Euclidean distance and record attendance."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        probe = _validate_face_descriptor(descriptor)
        with self.db.session() as s:
            if lecture_id is None:
                q = select(Lecture).where(Lecture.status == LectureStatus.ACTIVE).order_by(Lecture.opened_at.desc())
                pred = scope.lecture_filter(s, p)
                if pred is not None:
                    q = q.where(pred)
                lec = s.scalars(q).first()
                if lec is None:
                    return ScanResult(ScanOutcome.NO_SESSION, OUTCOME_TITLES[ScanOutcome.NO_SESSION],
                                      "No active lecture session is currently open.")
                lecture_id = lec.id
            else:
                lec = s.get(Lecture, lecture_id)
                if lec is None or not scope.can_access_lecture(s, p, lec):
                    raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            ldict = lecture_dict(lec)
            if lec.status != LectureStatus.ACTIVE:
                return ScanResult(ScanOutcome.NO_SESSION, OUTCOME_TITLES[ScanOutcome.NO_SESSION],
                                  "Start the lecture session before scanning.", lecture=ldict)
            candidates = list(s.scalars(
                select(Student).where(
                    Student.section_id == lec.section_id,
                    Student.status == StudentStatus.ACTIVE,
                    Student.face_descriptor.is_not(None),
                )
            ))
            best_dist = float("inf")
            second_dist = float("inf")
            best_student_id: int | None = None
            best_student_number = ""
            for st in candidates:
                templates = _parse_stored_descriptors(st.face_descriptor)
                if not templates:
                    continue
                min_dist = min(
                    math.sqrt(sum((a - b) ** 2 for a, b in zip(probe, stored)))
                    for stored in templates
                )
                if min_dist < best_dist:
                    second_dist = best_dist
                    best_dist = min_dist
                    best_student_id = st.id
                    best_student_number = st.student_number
                elif min_dist < second_dist:
                    second_dist = min_dist
            if (
                best_student_id is None
                or best_dist > threshold
                or (second_dist < float("inf") and (second_dist - best_dist) < 0.035)
            ):
                return ScanResult(
                    ScanOutcome.NOT_FOUND, OUTCOME_TITLES[ScanOutcome.NOT_FOUND],
                    "No matching enrolled face found in this section.", lecture=ldict,
                )
        return self._record(
            lecture_id, AttendanceMethod.FACE,
            lambda s: s.get(Student, best_student_id),
            identity=best_student_number,
        )

    def _record(self, lecture_id: int, method: str, find_student, *, identity: str) -> ScanResult:
        p = self.authorize(P.RECORD_ATTENDANCE)
        default_timing = str(self.ctx.settings.value("attendance_timing") or "start")
        late_after = int(self.ctx.settings.value("late_threshold_minutes"))
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None or not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            timing = (lec.attendance_timing or "") or default_timing
            ldict = lecture_dict(lec)
            if lec.status != LectureStatus.ACTIVE:
                return ScanResult(ScanOutcome.NO_SESSION, OUTCOME_TITLES[ScanOutcome.NO_SESSION],
                                  "Start the lecture session before scanning.", lecture=ldict)
            st = find_student(s)
            if st is not None:
                st_pred = scope.student_filter(s, p)
                if st_pred is not None and s.scalar(select(Student.id).where(Student.id == st.id, st_pred)) is None:
                    st = None
            if st is None:
                self.audit(s, "attendance.rejected", principal=p, entity_type="lecture", entity_id=lec.id,
                           result="failure", details={"reason": "not_found", "method": method})
                return ScanResult(ScanOutcome.NOT_FOUND, OUTCOME_TITLES[ScanOutcome.NOT_FOUND],
                                  "No matching student record was found.", lecture=ldict)
            sdict = student_dict(st)
            if st.status != StudentStatus.ACTIVE:
                return ScanResult(ScanOutcome.INACTIVE, OUTCOME_TITLES[ScanOutcome.INACTIVE],
                                  f"Student status is {st.status}.", student=sdict, lecture=ldict)
            if st.section_id != lec.section_id:
                self.audit(s, "attendance.rejected", principal=p, entity_type="student", entity_id=st.id,
                           result="failure", details={"reason": "not_assigned", "lecture": lec.id})
                return ScanResult(ScanOutcome.NOT_ASSIGNED, OUTCOME_TITLES[ScanOutcome.NOT_ASSIGNED],
                                  f"{st.full_name} belongs to section {sdict['section']}, "
                                  f"not {lec.section.name}.", student=sdict, lecture=ldict)
            existing = s.scalar(select(Attendance).where(Attendance.student_id == st.id,
                                                         Attendance.lecture_id == lec.id,
                                                         Attendance.date == lec.date))
            if existing is not None:
                return ScanResult(ScanOutcome.DUPLICATE, OUTCOME_TITLES[ScanOutcome.DUPLICATE],
                                  f"Already recorded at {existing.recorded_at:%H:%M}.", student=sdict,
                                  lecture=ldict, status=existing.status, recorded_at=existing.recorded_at)

            now = iraq_now().replace(microsecond=0)
            starts = datetime.combine(lec.date, lec.start_time)
            if timing == "end":
                status = AttendanceStatus.PRESENT
            else:
                status = (AttendanceStatus.LATE if now > starts + timedelta(minutes=late_after)
                          else AttendanceStatus.PRESENT)
            rec = Attendance(student_id=st.id, lecture_id=lec.id, date=lec.date, recorded_at=now,
                             status=status, method=method, recorded_by=p.user_id)
            try:
                with s.begin_nested():
                    s.add(rec)
                    s.flush()
            except IntegrityError:
                # Lost a race with another device: the DB constraint is authoritative.
                return ScanResult(ScanOutcome.DUPLICATE, OUTCOME_TITLES[ScanOutcome.DUPLICATE],
                                  "Recorded moments ago on another device.", student=sdict, lecture=ldict)
            self.audit(s, "attendance.recorded", principal=p, entity_type="attendance", entity_id=rec.id,
                       details={"student": st.student_number, "lecture": lec.id, "status": status,
                                "method": method})
            return ScanResult(ScanOutcome.SUCCESS, OUTCOME_TITLES[ScanOutcome.SUCCESS],
                              "Late arrival" if status == AttendanceStatus.LATE else "On time",
                              student=sdict, lecture=ldict, status=status, recorded_at=now)

    # ---- queries ---------------------------------------------------------
    def list_records(self, *, date_from: date | None = None, date_to: date | None = None,
                     subject_id: int | None = None, section_id: int | None = None, status: str | None = None,
                     lecture_id: int | None = None, student_id: int | None = None, search: str = "",
                     limit: int = 5000) -> list[dict]:
        p = self.authorize_any(*self.VIEW)
        with self.db.session() as s:
            q = (select(Attendance).join(Attendance.lecture).join(Attendance.student)
                 .order_by(Attendance.recorded_at.desc()))
            lpred = scope.lecture_filter(s, p)
            if lpred is not None:
                q = q.where(lpred)
            spred = scope.student_filter(s, p) if p.is_student_scoped else None
            if spred is not None:
                q = q.where(spred)
            if date_from:
                q = q.where(Attendance.date >= date_from)
            if date_to:
                q = q.where(Attendance.date <= date_to)
            if subject_id:
                q = q.where(Lecture.subject_id == subject_id)
            if section_id:
                q = q.where(Lecture.section_id == section_id)
            if status:
                q = q.where(Attendance.status == status)
            if lecture_id:
                q = q.where(Attendance.lecture_id == lecture_id)
            if student_id:
                q = q.where(Attendance.student_id == student_id)
            if search := clean(search):
                like = f"%{search}%"
                q = q.where(or_(Student.full_name.ilike(like), Student.student_number.ilike(like),
                                Lecture.subject.has(or_(Subject.name.ilike(like), Subject.code.ilike(like)))))
            return [record_dict(r) for r in s.scalars(q.limit(limit)).unique()]

    def session_snapshot(self, lecture_id: int) -> dict:
        """Live data for the scanner screen."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None:
                raise NotFoundError("Lecture not found.")
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            enrolled = s.scalar(select(func.count(Student.id)).where(
                Student.section_id == lec.section_id, Student.status == StudentStatus.ACTIVE)) or 0
            recs = list(s.scalars(select(Attendance).where(Attendance.lecture_id == lec.id)
                                  .order_by(Attendance.recorded_at.desc())).unique())
            present = sum(r.status == AttendanceStatus.PRESENT for r in recs)
            late = sum(r.status == AttendanceStatus.LATE for r in recs)
            excused = sum(r.status == AttendanceStatus.EXCUSED for r in recs)
            return {
                "lecture": lecture_dict(lec, present + late, enrolled),
                "enrolled": enrolled, "present": present, "late": late, "excused": excused,
                "remaining": max(0, enrolled - present - late - excused),
                "feed": [record_dict(r) for r in recs if r.status != AttendanceStatus.ABSENT][:30],
            }

    def roster(self, lecture_id: int) -> dict:
        """Full section student roster with current attendance status for Quick Roll-Call."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None:
                raise NotFoundError("Lecture not found.")
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            students = list(s.scalars(
                select(Student).where(Student.section_id == lec.section_id, Student.status == StudentStatus.ACTIVE)
                .order_by(Student.full_name)
            ).unique())
            recs = {
                r.student_id: r
                for r in s.scalars(select(Attendance).where(Attendance.lecture_id == lec.id))
            }
            items = []
            counts = {"present": 0, "late": 0, "excused": 0, "absent": 0, "unmarked": 0}
            for st in students:
                r = recs.get(st.id)
                st_val = r.status if r else "unmarked"
                counts[st_val] = counts.get(st_val, 0) + 1
                items.append({
                    "student_id": st.id,
                    "student_number": st.student_number,
                    "full_name": st.full_name,
                    "status": st_val,
                    "record_id": r.id if r else None,
                    "method": r.method if r else "",
                    "recorded_at": r.recorded_at if r else None,
                })
            return {
                "lecture": lecture_dict(lec, counts["present"] + counts["late"], len(students)),
                "counts": counts,
                "students": items,
            }

    def mark_student(self, lecture_id: int, student_id: int, status: str) -> dict:
        """1-click Quick Roll-Call upsert (present / late / excused / absent)."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        if status not in AttendanceStatus.ALL:
            raise ValidationError("Invalid status.")
        with self.db.session() as s:
            lec = s.get(Lecture, lecture_id)
            if lec is None:
                raise NotFoundError("Lecture not found.")
            if not scope.can_access_lecture(s, p, lec):
                raise PermissionDeniedError(P.RECORD_ATTENDANCE)
            if lec.status == LectureStatus.CLOSED and not p.has(P.MANAGE_ATTENDANCE):
                raise ConflictError("Closed lectures can only be modified by an administrator.")
            st = s.get(Student, student_id)
            if st is None or st.section_id != lec.section_id:
                raise ValidationError("Student does not belong to this lecture's section.")
            now_dt = iraq_now().replace(microsecond=0)
            rec = s.scalar(select(Attendance).where(
                Attendance.student_id == st.id, Attendance.lecture_id == lec.id, Attendance.date == lec.date
            ))
            if rec is None:
                from sqlalchemy.exc import IntegrityError
                rec = Attendance(
                    student_id=st.id, lecture_id=lec.id, date=lec.date,
                    recorded_at=now_dt, status=status, method=AttendanceMethod.MANUAL, recorded_by=p.user_id,
                )
                try:
                    with s.begin_nested():
                        s.add(rec)
                        s.flush()
                except IntegrityError:
                    rec = s.scalar(select(Attendance).where(
                        Attendance.student_id == st.id, Attendance.lecture_id == lec.id, Attendance.date == lec.date
                    ))
                    if rec is not None:
                        rec.status = status
                        rec.method = AttendanceMethod.MANUAL
                        rec.recorded_at = now_dt
                        rec.recorded_by = p.user_id
            else:
                rec.status = status
                rec.method = AttendanceMethod.MANUAL
                rec.recorded_at = now_dt
                rec.recorded_by = p.user_id
            self.audit(s, "attendance.marked_manual", principal=p, entity_type="attendance", entity_id=rec.id,
                       details={"student": st.student_number, "lecture": lec.id, "status": status})
            return {"ok": True, "record_id": rec.id, "student_id": st.id, "status": status}

    def scan_candidates(self) -> list[dict]:
        """Students offered by the mock scanner (scoped to caller's tenant)."""
        p = self.authorize(P.RECORD_ATTENDANCE)
        with self.db.session() as s:
            q = select(Student).order_by(Student.full_name)
            pred = scope.student_filter(s, p)
            if pred is not None:
                q = q.where(pred)
            return [{"id": st.id, "label": f"{st.full_name} · {st.student_number}",
                     "fingerprint_id": st.fingerprint_id, "section": st.section.name if st.section else "—"}
                    for st in s.scalars(q).unique()]

    # ---- modification ------------------------------------------------------
    def update_status(self, record_id: int, status: str) -> None:
        p = self.authorize(P.MANAGE_ATTENDANCE)
        if status not in AttendanceStatus.ALL:
            raise ValidationError("Invalid status.")
        with self.db.session() as s:
            rec = s.get(Attendance, record_id)
            if rec is None:
                raise NotFoundError("Record not found.")
            if not scope.can_access_lecture(s, p, rec.lecture):
                raise PermissionDeniedError(P.MANAGE_ATTENDANCE)
            old = rec.status
            rec.status = status
            rec.method = AttendanceMethod.MANUAL if old == AttendanceStatus.ABSENT else rec.method
            self.audit(s, "attendance.modified", principal=p, entity_type="attendance", entity_id=rec.id,
                       details={"from": old, "to": status, "student": rec.student.student_number})

    def delete_record(self, record_id: int) -> None:
        p = self.authorize(P.MANAGE_ATTENDANCE)
        with self.db.session() as s:
            rec = s.get(Attendance, record_id)
            if rec is None:
                raise NotFoundError("Record not found.")
            if not scope.can_access_lecture(s, p, rec.lecture):
                raise PermissionDeniedError(P.MANAGE_ATTENDANCE)
            details = {"student": rec.student.student_number, "lecture": rec.lecture_id, "status": rec.status}
            s.delete(rec)
            self.audit(s, "attendance.deleted", principal=p, entity_type="attendance", entity_id=record_id,
                       details=details)
