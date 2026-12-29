"""SQLAlchemy engine and unit-of-work session factory.

Works with SQLite (single machine) and PostgreSQL (multi-device). SQLite gets
foreign-key enforcement, WAL journaling and a busy timeout.
"""
from __future__ import annotations

import re
from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine, event, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

_SCHEMA_RE = re.compile(r"^[a-z_][a-z0-9_]{0,30}$")


class Database:
    def __init__(self, url: str, *, echo: bool = False, schema: str | None = None) -> None:
        self.url = url
        self._echo = echo
        if schema is not None and not _SCHEMA_RE.match(schema):
            raise ValueError(f"Invalid database schema name: {schema!r}")
        self.schema = schema if (schema and not url.startswith("sqlite")) else None
        self.engine: Engine = self._create_engine()
        self._factory = sessionmaker(bind=self.engine, expire_on_commit=False, future=True)

    def _create_engine(self) -> Engine:
        kwargs: dict = {"echo": self._echo, "future": True}
        if self.url.startswith("sqlite"):
            kwargs["connect_args"] = {"check_same_thread": False, "timeout": 15}
        else:
            kwargs.update(pool_pre_ping=True, pool_size=2, max_overflow=3, pool_recycle=300)
            kwargs["connect_args"] = {"connect_timeout": 10}
            if self.schema:
                kwargs["execution_options"] = {"schema_translate_map": {None: self.schema}}
        engine = create_engine(self.url, **kwargs)
        if self.url.startswith("sqlite"):
            @event.listens_for(engine, "connect")
            def _sqlite_pragmas(dbapi_conn, _record):  # pragma: no cover - driver hook
                cur = dbapi_conn.cursor()
                cur.execute("PRAGMA foreign_keys=ON")
                cur.execute("PRAGMA journal_mode=WAL")
                cur.execute("PRAGMA synchronous=NORMAL")
                cur.close()
        return engine

    @property
    def is_sqlite(self) -> bool:
        return self.url.startswith("sqlite")

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Transactional scope: commit on success, rollback on error."""
        s = self._factory()
        try:
            yield s
            s.commit()
        except Exception:
            s.rollback()
            raise
        finally:
            s.close()

    def create_schema(self) -> None:
        from app.models import Base  # local import to avoid cycles
        if self.schema:
            with self.engine.begin() as conn:
                conn.execute(text(f'CREATE SCHEMA IF NOT EXISTS "{self.schema}"'))
                Base.metadata.create_all(conn)
        else:
            Base.metadata.create_all(self.engine)

    def reconnect(self) -> None:
        """Dispose pooled connections (used after a file-level restore)."""
        self.engine.dispose()
        self.engine = self._create_engine()
        self._factory.configure(bind=self.engine)

    def dispose(self) -> None:
        self.engine.dispose()
