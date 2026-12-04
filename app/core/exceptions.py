"""Domain exceptions. The UI translates these into friendly messages."""
from __future__ import annotations


class VAIError(Exception):
    """Base class for all expected (user-facing) errors."""

    def __init__(self, message: str, *, field: str | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.field = field


class ValidationError(VAIError):
    """Input failed validation."""


class NotFoundError(VAIError):
    """Requested entity does not exist."""


class ConflictError(VAIError):
    """Unique constraint / state conflict (e.g. duplicate username)."""


class AuthenticationError(VAIError):
    """Invalid credentials or locked account."""


class SessionExpiredError(AuthenticationError):
    """The session is missing, revoked or timed out."""


class PermissionDeniedError(VAIError):
    """The authenticated principal lacks a required permission."""

    def __init__(self, permission: str) -> None:
        super().__init__(f"You do not have permission to perform this action ({permission}).")
        self.permission = permission
