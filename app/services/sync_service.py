"""Offline-First Two-Way Cloud Sync Engine.

Allows a local SQLite installation (``VAI.exe`` or local server) to work 100%
offline inside lecture halls with zero latency, then automatically synchronize
departments, subjects, sections, students, lectures and attendance records with
a central Cloud PostgreSQL database (e.g. Vercel Neon) whenever internet is
available — with zero duplicates via natural unique keys.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import sys
import threading
from datetime import datetime

from sqlalchemy import select

from app.core.config import _normalise_db_url
from app.core.exceptions import ValidationError
from app.core.permissions import P
from app.database.bootstrap import bootstrap
from app.database.engine import Database
from app.models import Attendance, Department, Lecture, LectureStatus, Section, Setting, Student, Subject
from app.services.base import BaseService

_LEC_RANK = {LectureStatus.SCHEDULED: 0, LectureStatus.ACTIVE: 1, LectureStatus.CLOSED: 2}


class SyncService(BaseService):
    def __init__(self, ctx) -> None:
        super().__init__(ctx)
        self._lock = threading.Lock()
        self._last_sync_at: datetime | None = None
        self._last_status: str = "idle"
        self._last_error: str | None = None

    @staticmethod
    def _bundled_cloud_url() -> str | None:
        """Read pre-configured cloud URL from env or bundled vai_cloud.json (git-ignored)."""
        env_url = os.environ.get("VAI_CLOUD_DATABASE_URL", "").strip()
        if env_url:
            return _normalise_db_url(env_url)
        candidates: list[Path] = []
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / "vai_cloud.json")
        candidates.append(Path(sys.executable).resolve().parent / "vai_cloud.json")
        candidates.append(Path(__file__).resolve().parents[2] / "vai_cloud.json")
        for path in candidates:
            if path.is_file():
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                    raw = str(data.get("cloud_sync_url") or data.get("database_url") or "").strip()
                    if raw:
                        return _normalise_db_url(raw)
                except Exception:
                    continue
        return None

    def _cloud_url(self) -> str | None:
        bundled = self._bundled_cloud_url()
        if bundled:
            return bundled
        raw = str(self.ctx.settings.value("cloud_sync_url") or "").strip()
        if not raw:
            return None
        return _normalise_db_url(raw)

    def status(self) -> dict:
        self.principal()
        preconfigured = bool(self._bundled_cloud_url())
        configured = preconfigured or bool(self._cloud_url())
        return {
            "is_local_sqlite": self.db.is_sqlite,
            "configured": configured,
            "preconfigured": preconfigured,
            "auto_sync": bool(self.ctx.settings.value("auto_sync")),
            "last_sync_at": self._last_sync_at,
            "last_status": self._last_status if configured else "local_only",
            "last_error": self._last_error,
        }

    def sync_now(self, *, remote_url: str | None = None) -> dict:
        """Perform an idempotent two-way sync (Local <-> Cloud).

        If offline / unreachable, returns ``{"online": False, ...}`` cleanly
        without raising an unhandled crash so local offline work is uninterrupted.
        """
        p = self.authorize_any(P.MANAGE_BACKUP, P.MANAGE_SETTINGS, P.RECORD_ATTENDANCE, P.MANAGE_LECTURES)
        if not p.is_platform_developer:
            from app.core.exceptions import PermissionDeniedError
            raise PermissionDeniedError("platform_developer_only")
        target_url = _normalise_db_url(remote_url) if remote_url else self._cloud_url()
        if not target_url:
            raise ValidationError("Cloud database URL is not configured. Add it in Settings -> Cloud Sync.")
        if target_url == self.db.url:
            raise ValidationError("Cloud sync URL must be different from the active local database.")

        if not self._lock.acquire(blocking=False):
            return {"online": True, "status": "busy", "pushed": {}, "pulled": {}}

        remote_db: Database | None = None
        try:
            remote_db = Database(target_url)
            bootstrap(remote_db)
            pushed = self._merge_one_way(self.db, remote_db)
            pulled = self._merge_one_way(remote_db, self.db)
            self._last_sync_at = datetime.now().replace(microsecond=0)
            self._last_status = "synced"
            self._last_error = None
            with self.db.session() as s:
                self.audit(s, "sync.completed", principal=p, entity_type="sync",
                           details={"pushed": pushed, "pulled": pulled})
            return {
                "online": True,
                "status": "synced",
                "synced_at": self._last_sync_at,
                "pushed": pushed,
                "pulled": pulled,
            }
        except Exception as exc:
            self._last_status = "offline"
            self._last_error = str(exc)[:220]
            return {
                "online": False,
                "status": "offline",
                "error": self._last_error,
                "pushed": {},
                "pulled": {},
            }
        finally:
            if remote_db is not None:
                remote_db.dispose()
            self._lock.release()

    @staticmethod
    def _merge_one_way(src_db: Database, dst_db: Database) -> dict[str, int]:
        """Idempotently merge academic entities from ``src_db`` into ``dst_db``."""
        counts = {"departments": 0, "subjects": 0, "sections": 0, "students": 0, "lectures": 0, "attendance": 0, "schedules": 0}
        with src_db.session() as src:
            depts = [{"name": d.name, "code": d.code} for d in src.scalars(select(Department))]
            dept_name_by_id = {d.id: d.name for d in src.scalars(select(Department))}
            subjs = [{"code": x.code, "name": x.name, "instructor_name": x.instructor_name}
                     for x in src.scalars(select(Subject))]
            all_secs = list(src.scalars(select(Section)).unique())
            sec_name_by_id = {x.id: x.name for x in all_secs}
            secs = [{
                "name": x.name,
                "dept_name": x.department.name if x.department else "",
                "subject_codes": [sub.code for sub in x.subjects],
            } for x in all_secs]
            students = [{
                "student_number": st.student_number, "full_name": st.full_name,
                "dept_name": st.department.name if st.department else None,
                "sec_name": st.section.name if st.section else None,
                "stage": st.stage, "gender": st.gender,
                "phone": st.phone, "email": st.email,
                "fingerprint_id": st.fingerprint_id, "nfc_uid": st.nfc_uid,
                "face_descriptor": st.face_descriptor, "status": st.status,
            } for st in src.scalars(select(Student)).unique()]
            schedules = []
            for srow in src.scalars(select(Setting).where(Setting.key.like("sched:d:%"))):
                parts = srow.key.split(":")
                # Expected format: sched:d:{did}:s:{sid}
                if len(parts) == 5 and parts[0] == "sched" and parts[1] == "d" and parts[3] == "s":
                    try:
                        did_i, sid_i = int(parts[2]), int(parts[4])
                    except ValueError:
                        continue
                    d_name = dept_name_by_id.get(did_i)
                    if not d_name:
                        continue
                    s_name = sec_name_by_id.get(sid_i, "") if sid_i else ""
                    if sid_i and not s_name:
                        continue
                    schedules.append({"dept_name": d_name, "sec_name": s_name, "value": srow.value})
            lectures = [{
                "subject_code": l.subject.code,
                "sec_name": l.section.name,
                "dept_name": l.section.department.name if l.section.department else "",
                "instructor_name": l.instructor_name, "date": l.date,
                "start_time": l.start_time, "end_time": l.end_time, "room": l.room,
                "status": l.status, "opened_at": l.opened_at, "closed_at": l.closed_at,
            } for l in src.scalars(select(Lecture)).unique()]
            records = [{
                "student_number": r.student.student_number,
                "subject_code": r.lecture.subject.code,
                "sec_name": r.lecture.section.name,
                "dept_name": r.lecture.section.department.name if r.lecture.section.department else "",
                "lec_date": r.lecture.date, "start_time": r.lecture.start_time,
                "date": r.date, "recorded_at": r.recorded_at, "status": r.status, "method": r.method,
            } for r in src.scalars(select(Attendance)).unique()]

        with dst_db.session() as dst:
            # 1. Departments
            dept_by_name = {d.name.lower(): d for d in dst.scalars(select(Department))}
            for d in depts:
                key = d["name"].lower()
                if key not in dept_by_name:
                    obj = Department(name=d["name"], code=d["code"])
                    dst.add(obj)
                    dst.flush()
                    dept_by_name[key] = obj
                    counts["departments"] += 1

            # 2. Subjects
            subj_by_code = {x.code.upper(): x for x in dst.scalars(select(Subject))}
            for x in subjs:
                key = x["code"].upper()
                if key not in subj_by_code:
                    obj = Subject(code=x["code"], name=x["name"], instructor_name=x["instructor_name"])
                    dst.add(obj)
                    dst.flush()
                    subj_by_code[key] = obj
                    counts["subjects"] += 1

            # 3. Sections + subject links
            sec_by_key = {
                (x.department.name.lower() if x.department else "", x.name.lower()): x
                for x in dst.scalars(select(Section)).unique()
            }
            for x in secs:
                d_obj = dept_by_name.get(x["dept_name"].lower())
                if d_obj is None:
                    continue
                key = (x["dept_name"].lower(), x["name"].lower())
                obj = sec_by_key.get(key)
                if obj is None:
                    obj = Section(name=x["name"], department_id=d_obj.id)
                    dst.add(obj)
                    dst.flush()
                    sec_by_key[key] = obj
                    counts["sections"] += 1
                existing_codes = {sub.code.upper() for sub in obj.subjects}
                for code in x["subject_codes"]:
                    sub = subj_by_code.get(code.upper())
                    if sub and sub.code.upper() not in existing_codes:
                        obj.subjects.append(sub)
                        existing_codes.add(sub.code.upper())

            # 4. Students
            stu_by_num = {st.student_number.lower(): st for st in dst.scalars(select(Student))}
            used_fps = {st.fingerprint_id for st in stu_by_num.values() if st.fingerprint_id}
            used_nfcs = {st.nfc_uid for st in stu_by_num.values() if st.nfc_uid}
            for st in students:
                key = st["student_number"].lower()
                d_obj = dept_by_name.get((st["dept_name"] or "").lower()) if st["dept_name"] else None
                sec_obj = sec_by_key.get(((st["dept_name"] or "").lower(), (st["sec_name"] or "").lower())) if st["sec_name"] else None
                if key not in stu_by_num:
                    fp = st["fingerprint_id"] if (st["fingerprint_id"] and st["fingerprint_id"] not in used_fps) else None
                    if fp:
                        used_fps.add(fp)
                    nfc = st["nfc_uid"] if (st["nfc_uid"] and st["nfc_uid"] not in used_nfcs) else None
                    if nfc:
                        used_nfcs.add(nfc)
                    obj = Student(
                        student_number=st["student_number"], full_name=st["full_name"],
                        department_id=d_obj.id if d_obj else None, section_id=sec_obj.id if sec_obj else None,
                        stage=st["stage"] or "", gender=st["gender"] or "",
                        phone=st["phone"], email=st["email"],
                        fingerprint_id=fp, nfc_uid=nfc,
                        face_descriptor=st["face_descriptor"], status=st["status"],
                    )
                    dst.add(obj)
                    dst.flush()
                    stu_by_num[key] = obj
                    counts["students"] += 1
                else:
                    existing = stu_by_num[key]
                    if not existing.face_descriptor and st["face_descriptor"]:
                        existing.face_descriptor = st["face_descriptor"]
                    if not existing.nfc_uid and st["nfc_uid"] and st["nfc_uid"] not in used_nfcs:
                        existing.nfc_uid = st["nfc_uid"]
                        used_nfcs.add(st["nfc_uid"])
                    if not existing.stage and st["stage"]:
                        existing.stage = st["stage"]
                    if not existing.gender and st["gender"]:
                        existing.gender = st["gender"]

            # 5. Lectures
            lec_by_key = {
                (l.subject.code.upper(), l.section.department.name.lower() if l.section.department else "",
                 l.section.name.lower(), l.date, l.start_time): l
                for l in dst.scalars(select(Lecture)).unique()
            }
            for l in lectures:
                sub = subj_by_code.get(l["subject_code"].upper())
                sec = sec_by_key.get((l["dept_name"].lower(), l["sec_name"].lower()))
                if not sub or not sec:
                    continue
                key = (l["subject_code"].upper(), l["dept_name"].lower(), l["sec_name"].lower(), l["date"], l["start_time"])
                obj = lec_by_key.get(key)
                if obj is None:
                    obj = Lecture(
                        subject_id=sub.id, section_id=sec.id, instructor_name=l["instructor_name"],
                        date=l["date"], start_time=l["start_time"], end_time=l["end_time"], room=l["room"],
                        status=l["status"], opened_at=l["opened_at"], closed_at=l["closed_at"],
                    )
                    dst.add(obj)
                    dst.flush()
                    lec_by_key[key] = obj
                    counts["lectures"] += 1
                elif _LEC_RANK.get(l["status"], 0) > _LEC_RANK.get(obj.status, 0):
                    obj.status = l["status"]
                    obj.opened_at = obj.opened_at or l["opened_at"]
                    obj.closed_at = obj.closed_at or l["closed_at"]

            # 6. Attendance
            existing_att = {
                (r.student_id, r.lecture_id, r.date)
                for r in dst.scalars(select(Attendance))
            }
            for r in records:
                st = stu_by_num.get(r["student_number"].lower())
                lkey = (r["subject_code"].upper(), r["dept_name"].lower(), r["sec_name"].lower(), r["lec_date"], r["start_time"])
                lec = lec_by_key.get(lkey)
                if not st or not lec:
                    continue
                akey = (st.id, lec.id, r["date"])
                if akey not in existing_att:
                    dst.add(Attendance(
                        student_id=st.id, lecture_id=lec.id, date=r["date"],
                        recorded_at=r["recorded_at"], status=r["status"], method=r["method"],
                    ))
                    existing_att.add(akey)
                    counts["attendance"] += 1

            # 7. Weekly Schedules
            for sc in schedules:
                d_obj = dept_by_name.get(sc["dept_name"].lower())
                if d_obj is None:
                    continue
                if sc["sec_name"]:
                    s_obj = sec_by_key.get((sc["dept_name"].lower(), sc["sec_name"].lower()))
                    if s_obj is None:
                        continue
                    dst_key = f"sched:d:{d_obj.id}:s:{s_obj.id}"
                else:
                    dst_key = f"sched:d:{d_obj.id}:s:0"
                if dst.get(Setting, dst_key) is None:
                    dst.add(Setting(key=dst_key, value=sc["value"]))
                    counts["schedules"] += 1

        return counts
