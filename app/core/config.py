"""Runtime configuration.

Configuration is resolved from environment variables (optionally loaded from a
``.env`` file next to the executable / project root). Secrets never live in code.

Variables
---------
VAI_DATABASE_URL / DATABASE_URL
    SQLAlchemy URL. Defaults to a local SQLite file in the user data directory.
    For multi-device deployments point every client (and the optional API
    server) at the same PostgreSQL database, e.g.
    ``postgresql+psycopg://user:pass@host:5432/vai``.
VAI_DATA_DIR
    Overrides the data directory (database, backups, logs).
VAI_BIOMETRIC_PROVIDER
    ``mock`` (default) or ``windows``.
AUTH_SECRET / JWT_SECRET
    Used only by the optional API server to sign tokens.
"""
from __future__ import annotations

import hashlib
import os
import secrets
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path


def _project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def _load_dotenv(path: Path) -> None:
    """Minimal ``.env`` loader (no dependency). Existing env vars win."""
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def _default_data_dir() -> Path:
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return Path(tempfile.gettempdir()) / "VAI"
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA")
    if base:
        return Path(base) / "VAI"
    return Path.home() / ".vai"


def resource_path(*parts: str) -> Path:
    """Absolute path to a bundled resource (works with PyInstaller)."""
    base = Path(getattr(sys, "_MEIPASS", _project_root()))
    return base.joinpath(*parts)


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path
    database_url: str
    biometric_provider: str = "mock"
    auth_secret: str | None = None
    debug: bool = False
    study_mode: str = "morning"
    db_schema: str | None = None
    backups_dir: Path = field(init=False)
    logs_dir: Path = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "backups_dir", self.data_dir / "backups")
        object.__setattr__(self, "logs_dir", self.data_dir / "logs")

    @property
    def is_sqlite(self) -> bool:
        return self.database_url.startswith("sqlite")

    @property
    def sqlite_path(self) -> Path | None:
        if not self.is_sqlite:
            return None
        return Path(self.database_url.split("///", 1)[1])

    def ensure_dirs(self) -> None:
        for d in (self.data_dir, self.backups_dir, self.logs_dir):
            d.mkdir(parents=True, exist_ok=True)


def _resolve_auth_secret(data_dir: Path, db_url: str) -> str:
    """Return configured secret, deterministic cloud fallback, or local 256-bit key."""
    env_secret = os.environ.get("AUTH_SECRET") or os.environ.get("JWT_SECRET")
    if env_secret and len(env_secret.strip()) >= 16:
        return env_secret.strip()
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        # Deterministic across serverless cold starts if AUTH_SECRET wasn't set yet.
        return hashlib.sha256(f"vai-cloud::{db_url}".encode("utf-8")).hexdigest()
    data_dir.mkdir(parents=True, exist_ok=True)
    key_file = data_dir / ".vai_secret"
    if key_file.is_file():
        stored = key_file.read_text(encoding="utf-8").strip()
        if len(stored) >= 32:
            return stored
    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
    return generated


def _normalise_db_url(url: str) -> str:
    url = url.strip()
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


def resolve_raw_db_url() -> str | None:
    for key in ("VAI_DATABASE_URL", "DATABASE_URL", "POSTGRES_URL", "NEON_DATABASE_URL", "POSTGRES_URL_NON_POOLING"):
        val = os.environ.get(key)
        if val and val.strip():
            return val.strip()
    return None


def resolve_raw_evening_db_url() -> str | None:
    for key in ("VAI_EVENING_DATABASE_URL", "DATABASE_URL_EVENING", "POSTGRES_URL_EVENING"):
        val = os.environ.get(key)
        if val and val.strip():
            return val.strip()
    return None


def normalise_study_mode(mode: str | None) -> str:
    return "evening" if (mode or "").strip().lower() == "evening" else "morning"


def load_config(study_mode: str = "morning") -> AppConfig:
    _load_dotenv(_project_root() / ".env")
    mode = normalise_study_mode(study_mode)
    data_dir = Path(os.environ.get("VAI_DATA_DIR") or _default_data_dir())
    raw_url = resolve_raw_db_url()
    primary_url = _normalise_db_url(raw_url) if raw_url else f"sqlite:///{(data_dir / 'vai.db').as_posix()}"

    db_schema: str | None = None
    if mode == "evening":
        ev_raw = resolve_raw_evening_db_url()
        if ev_raw:
            url = _normalise_db_url(ev_raw)
        elif raw_url:
            norm_primary = _normalise_db_url(raw_url)
            if norm_primary.startswith("sqlite:///"):
                p_db = Path(norm_primary[len("sqlite:///"):])
                url = f"sqlite:///{(p_db.with_name(p_db.stem + '_evening' + p_db.suffix)).as_posix()}"
            else:
                url = primary_url
                db_schema = "evening"
        else:
            url = f"sqlite:///{(data_dir / 'vai_evening.db').as_posix()}"
    else:
        url = primary_url

    config = AppConfig(
        data_dir=data_dir,
        database_url=url,
        biometric_provider=os.environ.get("VAI_BIOMETRIC_PROVIDER", "mock").lower(),
        auth_secret=_resolve_auth_secret(data_dir, primary_url),
        debug=os.environ.get("VAI_DEBUG", "0") == "1",
        study_mode=mode,
        db_schema=db_schema,
    )
    config.ensure_dirs()
    return config
