"""Audit log queries (requires ``view_audit_logs``)."""
from __future__ import annotations

from datetime import date, datetime, time

from sqlalchemy import or_, select

from app.core.permissions import P
from app.models import AuditLog
from app.services.base import BaseService, clean


class AuditService(BaseService):
    def list_logs(self, *, search: str = "", action: str | None = None, result: str | None = None,
                  date_from: date | None = None, date_to: date | None = None, limit: int = 500) -> list[dict]:
        p = self.authorize(P.VIEW_AUDIT_LOGS)
        with self.db.session() as s:
            q = select(AuditLog).order_by(AuditLog.created_at.desc())
            if not p.is_platform_developer:
                if p.college_id is not None:
                    q = q.where(AuditLog.college_id == p.college_id)
                elif p.university_id is not None:
                    q = q.where(AuditLog.university_id == p.university_id)
            if search := clean(search):
                like = f"%{search}%"
                q = q.where(or_(AuditLog.actor.ilike(like), AuditLog.action.ilike(like),
                                AuditLog.entity_type.ilike(like), AuditLog.details.ilike(like)))
            if action:
                q = q.where(AuditLog.action.ilike(f"{action}%"))
            if result:
                q = q.where(AuditLog.result == result)
            if date_from:
                q = q.where(AuditLog.created_at >= datetime.combine(date_from, time.min))
            if date_to:
                q = q.where(AuditLog.created_at <= datetime.combine(date_to, time.max))
            return [{
                "id": row.id, "actor": row.actor, "action": row.action,
                "entity_type": row.entity_type or "—", "entity_id": row.entity_id or "—",
                "result": row.result, "details": row.details or "", "created_at": row.created_at,
            } for row in s.scalars(q.limit(limit))]
