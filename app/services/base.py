"""Shared service infrastructure: token stores, context and base class."""
from __future__ import annotations

import contextvars
import json
import threading
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Protocol

from sqlalchemy.orm import Session

from app.core.config import AppConfig
from app.core.permissions import Principal
from app.database.engine import Database
from app.models import AuditLog

if TYPE_CHECKING:
    from app.services.auth_service import AuthService
    from app.services.settings_service import SettingsService


class TokenStore(Protocol):
    """Where the current session token lives. Never persisted to disk."""

    def get(self) -> str | None: ...
    def set(self, token: str | None) -> None: ...


class MemoryTokenStore:
    """Desktop client: one signed-in user per process, shared by worker threads."""

    def __init__(self) -> None:
        self._token: str | None = None
        self._lock = threading.Lock()

    def get(self) -> str | None:
        with self._lock:
            return self._token

    def set(self, token: str | None) -> None:
        with self._lock:
            self._token = token


class ContextTokenStore:
    """API server: token bound to the current request context."""

    _var: contextvars.ContextVar[str | None] = contextvars.ContextVar("vai_token", default=None)

    def get(self) -> str | None:
        return self._var.get()

    def set(self, token: str | None) -> None:
        self._var.set(token)


@dataclass
class ServiceContext:
    config: AppConfig
    db: Database
    tokens: TokenStore
    auth: "AuthService" = None  # type: ignore[assignment]
    settings: "SettingsService" = None  # type: ignore[assignment]


class BaseService:
    def __init__(self, ctx: ServiceContext) -> None:
        self.ctx = ctx

    @property
    def db(self) -> Database:
        return self.ctx.db

    # ---- authorisation ------------------------------------------------
    def principal(self) -> Principal:
        """Validated principal for the current session (raises if invalid)."""
        return self.ctx.auth.current_principal()

    def authorize(self, *perms: str) -> Principal:
        p = self.principal()
        p.require(*perms)
        return p

    def authorize_any(self, *perms: str) -> Principal:
        p = self.principal()
        p.require_any(*perms)
        return p

    # ---- audit ----------------------------------------------------------
    @staticmethod
    def audit(s: Session, action: str, *, principal: Principal | None = None, entity_type: str | None = None,
              entity_id: Any = None, result: str = "success", details: dict | str | None = None,
              actor: str | None = None) -> None:
        """Append an audit entry inside the caller's transaction.

        ``details`` must never contain secrets (passwords, tokens, hashes).
        """
        if isinstance(details, dict):
            details = json.dumps(details, ensure_ascii=False, default=str)
        s.add(AuditLog(
            user_id=principal.user_id if principal else None,
            university_id=principal.university_id if principal else None,
            college_id=principal.college_id if principal else None,
            actor=actor or (principal.username if principal else "system"),
            action=action,
            entity_type=entity_type,
            entity_id=None if entity_id is None else str(entity_id),
            result=result,
            details=details,
        ))


def clean(value: Any) -> str:
    return (value or "").strip() if isinstance(value, str) or value is None else str(value).strip()


def optional(value: Any) -> str | None:
    v = clean(value)
    return v or None
