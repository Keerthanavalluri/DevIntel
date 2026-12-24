import re

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, make_url

from app.config import get_settings

_engine: Engine | None = None
_CREDENTIALS = re.compile(r"(://[^/\s:]+:)([^@\s]+)@")


def public_error(exc: BaseException) -> str:
    """Return an error string that does not include a database password."""
    message = _CREDENTIALS.sub(r"\1***@", " ".join(str(exc).split()))
    if len(message) > 240:
        message = message[:240] + "..."
    if not message:
        return exc.__class__.__name__
    return f"{exc.__class__.__name__}: {message}"


def database_name(url: str) -> str | None:
    if not url.strip():
        return None
    try:
        return make_url(url).database
    except Exception:
        return None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        settings = get_settings()
        _engine = create_engine(
            settings.database_url,
            pool_pre_ping=True,
            connect_args={"connect_timeout": 5},
        )
    return _engine


def reset_engine() -> None:
    """Drop the cached engine. Used by tests and after configuration changes."""
    global _engine
    if _engine is not None:
        _engine.dispose()
        _engine = None


def check_database() -> str | None:
    """Return None when PostgreSQL accepts SELECT 1, otherwise a public error."""
    settings = get_settings()
    if not settings.database_url.strip():
        return "DATABASE_URL is not configured"
    try:
        with get_engine().connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception as exc:
        return public_error(exc)
    return None
