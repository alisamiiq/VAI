from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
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
