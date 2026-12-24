from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, now


class Setting(TimestampMixin, Base):
    """Key/value store; values are JSON-encoded."""

    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(64), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)


class TelegramLink(TimestampMixin, Base):
    """Maps a Telegram chat_id to a VAI user account and tracks interactive bot state."""

    __tablename__ = "telegram_links"

    chat_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    telegram_username: Mapped[str] = mapped_column(String(120), default="", nullable=False)
    telegram_name: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    state: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    state_data: Mapped[str] = mapped_column(Text, default="{}", nullable=False)
    last_interaction_at: Mapped[datetime] = mapped_column(DateTime, default=now, nullable=False)


class PushSubscription(TimestampMixin, Base):
    """Browser/PWA Web Push subscription bound to a VAI user and academic tenant scope."""

    __tablename__ = "push_subscriptions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    college_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    department_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    section_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    student_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    role_name: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    endpoint_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    endpoint: Mapped[str] = mapped_column(Text, nullable=False)
    p256dh: Mapped[str] = mapped_column(String(255), nullable=False)
    auth: Mapped[str] = mapped_column(String(128), nullable=False)
    user_agent: Mapped[str] = mapped_column(String(255), default="", nullable=False)
    last_used_at: Mapped[datetime] = mapped_column(DateTime, default=now, nullable=False)


class Notification(TimestampMixin, Base):
    """Broadcast or targeted announcement stored for In-App inbox and Web Push delivery."""

    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    sender_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), index=True)
    sender_name: Mapped[str] = mapped_column(String(160), default="", nullable=False)
    sender_role: Mapped[str] = mapped_column(String(64), default="", nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    url: Mapped[str] = mapped_column(String(255), default="/student", nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="normal", nullable=False)  # normal | urgent
    target_type: Mapped[str] = mapped_column(String(32), default="college", nullable=False)
    target_college_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    target_department_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    target_section_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    target_student_id: Mapped[int | None] = mapped_column(Integer, index=True, nullable=True)
    target_label: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    push_sent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    push_failed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    telegram_sent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class NotificationRead(Base):
    """Tracks which users have read a given Notification."""

    __tablename__ = "notification_reads"

    notification_id: Mapped[int] = mapped_column(
        ForeignKey("notifications.id", ondelete="CASCADE"), primary_key=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    read_at: Mapped[datetime] = mapped_column(DateTime, default=now, nullable=False)
