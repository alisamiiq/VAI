"""Database backup/restore and portable JSON export/import."""
from __future__ import annotations

import json
import shutil
import sqlite3
from datetime import date, datetime, time
from pathlib import Path

from sqlalchemy import select

from app.core.exceptions import PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.models import Attendance, Department, Lecture, Section, Setting, Student, Subject
from app.services import scope
from app.services.base import BaseService

_SECRET_SETTING_KEYS = frozenset({
    "telegram_bot_token", "telegram_webhook_secret", "cloud_sync_url",
})


class BackupService(BaseService):
    def backup_database(self, destination: Path | None = None) -> Path:
        p = self.authorize(P.MANAGE_BACKUP)
        if not p.is_platform_developer:
            raise PermissionDeniedError("platform_developer_only")
        src = self.ctx.config.sqlite_path
        if src is None or not src.is_file():
            raise ValidationError("Direct database file backup is only available for SQLite. Use JSON export for cloud PostgreSQL.")
        if destination is None:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            destination = self.ctx.config.backups_dir / f"vai_backup_{stamp}.db"
        destination.parent.mkdir(parents=True, exist_ok=True)
        # Use SQLite's online backup API so WAL state is captured safely.
        src_conn = sqlite3.connect(str(src))
        dst_conn = sqlite3.connect(str(destination))
        try:
            src_conn.backup(dst_conn)
        finally:
            dst_conn.close()
            src_conn.close()
        with self.db.session() as s:
            self.audit(s, "backup.created", principal=p, entity_type="backup", details={"file": destination.name})
        return destination

    def restore_database(self, source: Path) -> None:
        p = self.authorize(P.MANAGE_BACKUP)
        if not p.is_platform_developer:
            raise PermissionDeniedError("platform_developer_only")
        target = self.ctx.config.sqlite_path
        if target is None:
            raise ValidationError("File-level restore is only supported for local SQLite databases.")
        if not source.is_file():
            raise ValidationError("Selected backup file does not exist.")
        # Validate it is a real SQLite database with our schema.
        try:
            with sqlite3.connect(str(source)) as conn:
                tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"users", "students", "attendance"}.issubset(tables):
                raise ValidationError("Selected file is not a valid VAI database backup.")
        except sqlite3.DatabaseError:
            raise ValidationError("Selected file is corrupted or not a SQLite database.") from None

        # Safety snapshot before overwriting.
        safety = self.ctx.config.backups_dir / f"pre_restore_{datetime.now():%Y%m%d_%H%M%S}.db"
        if target.is_file():
            shutil.copy2(target, safety)
        self.db.dispose()
        for suffix in ("-wal", "-shm"):
            sidecar = Path(str(target) + suffix)
            if sidecar.exists():
                sidecar.unlink(missing_ok=True)
        shutil.copy2(source, target)
        self.db.reconnect()
        self.ctx.settings.invalidate()
        self.ctx.auth.invalidate_cache()
        with self.db.session() as s:
            self.audit(s, "backup.restored", principal=p, entity_type="backup", details={"file": source.name})

    def export_json(self, destination: Path) -> Path:
        """Export tenant-scoped academic data to portable JSON (excludes secrets, hashes & sessions)."""
        p = self.authorize(P.MANAGE_BACKUP)
        with self.db.session() as s:
            d_q = select(Department).where(scope.department_filter(s, p))
            sec_ids = scope.section_ids(s, p)
            sec_q = select(Section).where(Section.id.in_(sec_ids or {-1})) if sec_ids is not None else select(Section)
            sub_q = select(Subject).where(scope.subject_tenant_filter(s, p))
            st_q = select(Student)
            if (stp := scope.student_filter(s, p)) is not None:
                st_q = st_q.where(stp)
            lec_q = select(Lecture)
            if (lp := scope.lecture_filter(s, p)) is not None:
                lec_q = lec_q.where(lp)
            lecs_list = list(s.scalars(lec_q))
            lec_ids_set = {x.id for x in lecs_list}
            att_q = select(Attendance).where(Attendance.lecture_id.in_(lec_ids_set or {-1}))

            safe_settings: dict = {}
            if p.is_platform_developer:
                for row in s.scalars(select(Setting)):
                    base_k = row.key.split(":")[-1]
                    if base_k not in _SECRET_SETTING_KEYS:
                        safe_settings[row.key] = json.loads(row.value)

            payload = {
                "format": "VAI-JSON-1",
                "exported_at": datetime.now().isoformat(timespec="seconds"),
                "departments": [{"id": d.id, "name": d.name, "code": d.code} for d in s.scalars(d_q)],
                "sections": [{"id": x.id, "name": x.name, "department_id": x.department_id,
                              "subject_ids": [sub.id for sub in x.subjects]} for x in s.scalars(sec_q)],
                "subjects": [{"id": x.id, "code": x.code, "name": x.name, "instructor_name": x.instructor_name}
                             for x in s.scalars(sub_q)],
                "students": [{"id": x.id, "student_number": x.student_number, "full_name": x.full_name,
                              "department_id": x.department_id, "section_id": x.section_id,
                              "phone": x.phone, "email": x.email, "fingerprint_id": x.fingerprint_id,
                              "status": x.status} for x in s.scalars(st_q)],
                "lectures": [{"id": x.id, "subject_id": x.subject_id, "section_id": x.section_id,
                              "instructor_name": x.instructor_name, "date": x.date.isoformat(),
                              "start_time": x.start_time.isoformat(), "end_time": x.end_time.isoformat(),
                              "room": x.room, "status": x.status} for x in lecs_list],
                "attendance": [{"student_id": x.student_id, "lecture_id": x.lecture_id,
                                "date": x.date.isoformat(), "recorded_at": x.recorded_at.isoformat(),
                                "status": x.status, "method": x.method} for x in s.scalars(att_q)],
                "settings": safe_settings,
            }
            self.audit(s, "backup.exported_json", principal=p, entity_type="backup",
                       details={"file": destination.name, "students": len(payload["students"])})
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return destination

    def import_json(self, source: Path) -> dict[str, int]:
        """Merge academic entities from a VAI JSON export scoped to the caller's tenant."""
        p = self.authorize(P.MANAGE_BACKUP)
        if p.is_university_admin:
            raise PermissionDeniedError("college_admin_only")
        if not source.is_file():
            raise ValidationError("Selected JSON file does not exist.")
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
        except Exception:
            raise ValidationError("Invalid JSON file.") from None
        if data.get("format") != "VAI-JSON-1":
            raise ValidationError("Unrecognised VAI backup format.")

        col_id = p.college_id
        counts = {"departments": 0, "sections": 0, "subjects": 0, "students": 0, "lectures": 0, "attendance": 0}
        with self.db.session() as s:
            dept_map: dict[int, int] = {}
            for d in data.get("departments", []):
                dq = select(Department).where(Department.name == d["name"])
                dq = dq.where(Department.college_id == col_id if col_id is not None else Department.college_id.is_(None))
                obj = s.scalar(dq)
                if obj is None:
                    obj = Department(name=d["name"], code=d.get("code"), college_id=col_id)
                    s.add(obj)
                    s.flush()
                    counts["departments"] += 1
                dept_map[d["id"]] = obj.id

            subj_map: dict[int, Subject] = {}
            for sub in data.get("subjects", []):
                sq = select(Subject).where(Subject.code == sub["code"])
                sq = sq.where(Subject.college_id == col_id if col_id is not None else Subject.college_id.is_(None))
                obj = s.scalar(sq)
                if obj is None:
                    obj = Subject(code=sub["code"], name=sub["name"],
                                  instructor_name=sub.get("instructor_name") or "", college_id=col_id)
                    s.add(obj)
                    s.flush()
                    counts["subjects"] += 1
                subj_map[sub["id"]] = obj

            sec_map: dict[int, int] = {}
            for sec in data.get("sections", []):
                did = dept_map.get(sec["department_id"])
                if not did:
                    continue
                obj = s.scalar(select(Section).where(Section.department_id == did, Section.name == sec["name"]))
                if obj is None:
                    obj = Section(name=sec["name"], department_id=did)
                    s.add(obj)
                    s.flush()
                    counts["sections"] += 1
                for old_sub_id in sec.get("subject_ids", []):
                    if old_sub_id in subj_map and subj_map[old_sub_id] not in obj.subjects:
                        obj.subjects.append(subj_map[old_sub_id])
                sec_map[sec["id"]] = obj.id

            stu_map: dict[int, int] = {}
            for st in data.get("students", []):
                obj = s.scalar(select(Student).where(Student.student_number == st["student_number"]))
                if obj is None:
                    fp = st.get("fingerprint_id")
                    if fp and s.scalar(select(Student.id).where(Student.fingerprint_id == fp)):
                        fp = None
                    obj = Student(student_number=st["student_number"], full_name=st["full_name"],
                                  department_id=dept_map.get(st.get("department_id")),
                                  section_id=sec_map.get(st.get("section_id")),
                                  phone=st.get("phone"), email=st.get("email"), fingerprint_id=fp,
                                  status=st.get("status", "active"))
                    s.add(obj)
                    s.flush()
                    counts["students"] += 1
                stu_map[st["id"]] = obj.id

            lec_map: dict[int, int] = {}
            for l in data.get("lectures", []):
                sub = subj_map.get(l["subject_id"])
                sid = sec_map.get(l["section_id"])
                if not sub or not sid:
                    continue
                day = date.fromisoformat(l["date"])
                st_t = time.fromisoformat(l["start_time"])
                en_t = time.fromisoformat(l["end_time"])
                obj = s.scalar(select(Lecture).where(Lecture.subject_id == sub.id, Lecture.section_id == sid,
                                                     Lecture.date == day, Lecture.start_time == st_t))
                if obj is None:
                    obj = Lecture(subject_id=sub.id, section_id=sid, instructor_name=l.get("instructor_name") or "",
                                  date=day, start_time=st_t, end_time=en_t, room=l.get("room") or "",
                                  status=l.get("status", "scheduled"))
                    s.add(obj)
                    s.flush()
                    counts["lectures"] += 1
                lec_map[l["id"]] = obj.id

            for a in data.get("attendance", []):
                st_id = stu_map.get(a["student_id"])
                l_id = lec_map.get(a["lecture_id"])
                if not st_id or not l_id:
                    continue
                day = date.fromisoformat(a["date"])
                exists = s.scalar(select(Attendance.id).where(Attendance.student_id == st_id,
                                                              Attendance.lecture_id == l_id,
                                                              Attendance.date == day))
                if exists is None:
                    s.add(Attendance(student_id=st_id, lecture_id=l_id, date=day,
                                     recorded_at=datetime.fromisoformat(a["recorded_at"]),
                                     status=a["status"], method=a.get("method", "manual")))
                    counts["attendance"] += 1

            self.audit(s, "backup.imported_json", principal=p, entity_type="backup", details=counts)
        return counts
