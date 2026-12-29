"""Department materials & PDF handouts service."""
from __future__ import annotations

from pathlib import Path

from sqlalchemy import or_, select

from app.core.exceptions import NotFoundError, PermissionDeniedError, ValidationError
from app.core.permissions import P
from app.models import Department, DepartmentMaterial, Subject
from app.services import scope
from app.services.base import BaseService, clean
from app.utils import validators as v

MAX_MATERIAL_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTS = {".pdf", ".pptx", ".ppt", ".docx", ".doc", ".zip"}


def _material_dict(m: DepartmentMaterial) -> dict:
    return {
        "id": m.id,
        "department_id": m.department_id,
        "department": m.department.name if m.department else "—",
        "subject_id": m.subject_id,
        "subject": f"{m.subject.code} — {m.subject.name}" if m.subject else "",
        "title": m.title,
        "description": m.description or "",
        "filename": m.filename,
        "mime_type": m.mime_type,
        "file_size": m.file_size,
        "uploaded_by": m.uploaded_by,
        "uploader_name": m.uploader_name or "—",
        "downloads_count": m.downloads_count,
        "created_at": m.created_at,
    }


class MaterialService(BaseService):
    UPLOAD_PERMS = (
        P.MANAGE_SECTIONS, P.MANAGE_SUBJECTS, P.MANAGE_LECTURES,
        P.MANAGE_ASSIGNED_LECTURES, P.RECORD_ATTENDANCE,
    )

    def _student_department_id(self, s, p) -> int | None:
        if not (p.role == "Student" or p.is_student_scoped):
            return None
        st = scope.own_student(s, p)
        if st is None:
            return -1
        return st.department_id or (st.section.department_id if st.section else None) or -1

    def list_materials(self, department_id: int | None = None, search: str = "") -> list[dict]:
        p = self.principal()
        with self.db.session() as s:
            q = select(DepartmentMaterial).order_by(DepartmentMaterial.created_at.desc(), DepartmentMaterial.id.desc())
            stu_dept_id = self._student_department_id(s, p)
            if stu_dept_id is not None:
                q = q.where(DepartmentMaterial.department_id == stu_dept_id)
            else:
                q = q.where(DepartmentMaterial.department_id.in_(
                    select(Department.id).where(scope.department_filter(s, p))
                ))
                if department_id:
                    q = q.where(DepartmentMaterial.department_id == department_id)
            if txt := clean(search):
                like = f"%{txt}%"
                q = q.where(or_(
                    DepartmentMaterial.title.ilike(like),
                    DepartmentMaterial.filename.ilike(like),
                    DepartmentMaterial.description.ilike(like),
                ))
            return [_material_dict(m) for m in s.scalars(q).unique()]

    def upload_material(
        self,
        department_id: int,
        title: str,
        filename: str,
        content_bytes: bytes,
        *,
        mime_type: str = "application/pdf",
        description: str = "",
        subject_id: int | None = None,
    ) -> dict:
        p = self.authorize_any(*self.UPLOAD_PERMS)
        dept_id = v.to_int(department_id, "Department", "department_id")
        clean_title = v.required(title, "Title", "title", 200)
        raw_name = Path(clean(filename) or "material.pdf").name[:255]
        ext = Path(raw_name).suffix.lower()
        if ext not in ALLOWED_EXTS:
            raise ValidationError("يُسمح برفع ملفات PDF أو مستندات المحاضرات فقط (.pdf, .pptx, .docx, .zip).",
                                  field="file")
        if not content_bytes:
            raise ValidationError("الملف فارغ.", field="file")
        if len(content_bytes) > MAX_MATERIAL_BYTES:
            raise ValidationError("حجم الملف يتجاوز الحد الأقصى المسموح (10 MB).", field="file")
        if ext == ".pdf" and not content_bytes.lstrip()[:5].startswith(b"%PDF-"):
            raise ValidationError("الملف المرفوع ليس ملف PDF صالحاً.", field="file")

        _EXT_MIME = {
            ".pdf": "application/pdf",
            ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
            ".ppt": "application/vnd.ms-powerpoint",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".doc": "application/msword",
            ".zip": "application/zip",
        }
        safe_mime = _EXT_MIME.get(ext, "application/octet-stream")
        with self.db.session() as s:
            dept = s.scalar(select(Department).where(Department.id == dept_id, scope.department_filter(s, p)))
            if dept is None:
                raise NotFoundError("Department not found.")
            subj = (
                s.scalar(select(Subject).where(Subject.id == subject_id, scope.subject_tenant_filter(s, p)))
                if subject_id else None
            )
            mat = DepartmentMaterial(
                department_id=dept.id,
                subject_id=subj.id if subj else None,
                title=clean_title,
                description=clean(description)[:1000],
                filename=raw_name,
                mime_type=safe_mime,
                file_size=len(content_bytes),
                content=content_bytes,
                uploaded_by=p.user_id,
                uploader_name=p.name,
            )
            s.add(mat)
            s.flush()
            self.audit(s, "material.uploaded", principal=p, entity_type="material", entity_id=mat.id,
                       details={"department": dept.name, "title": clean_title, "size": len(content_bytes)})
            s.refresh(mat)
            return _material_dict(mat)

    def download_material(self, material_id: int) -> tuple[str, str, bytes]:
        p = self.principal()
        with self.db.session() as s:
            mat = s.get(DepartmentMaterial, material_id)
            if mat is None:
                raise NotFoundError("File not found.")
            stu_dept_id = self._student_department_id(s, p)
            if stu_dept_id is not None:
                if mat.department_id != stu_dept_id:
                    raise PermissionDeniedError("material_department_mismatch")
            elif s.scalar(select(Department.id).where(Department.id == mat.department_id, scope.department_filter(s, p))) is None:
                raise PermissionDeniedError("material_department_mismatch")
            mat.downloads_count += 1
            return mat.filename, mat.mime_type, bytes(mat.content)

    def delete_material(self, material_id: int) -> None:
        p = self.principal()
        with self.db.session() as s:
            mat = s.get(DepartmentMaterial, material_id)
            if mat is None:
                raise NotFoundError("File not found.")
            if s.scalar(select(Department.id).where(Department.id == mat.department_id, scope.department_filter(s, p))) is None:
                raise PermissionDeniedError("material_department_mismatch")
            if mat.uploaded_by != p.user_id and not p.has_any(P.MANAGE_SECTIONS, P.MANAGE_LECTURES):
                raise PermissionDeniedError(P.MANAGE_SECTIONS)
            title = mat.title
            s.delete(mat)
            self.audit(s, "material.deleted", principal=p, entity_type="material", entity_id=material_id,
                       details={"title": title})
