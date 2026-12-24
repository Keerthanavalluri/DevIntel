"""Database engine and the connectivity check used by the health endpoint."""

import logging

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError

logger = logging.getLogger(__name__)


def make_engine(database_url: str) -> Engine:
    connect_args: dict[str, object] = {}
    if database_url.startswith("postgresql"):
        # Fail fast when Postgres is down so health checks do not hang.
        connect_args["connect_timeout"] = 3
    elif database_url.startswith("sqlite"):
        # FastAPI runs sync endpoints on a worker thread.
        connect_args["check_same_thread"] = False
    return create_engine(
        database_url,
        pool_pre_ping=True,
        connect_args=connect_args,
    )


def check_database(engine: Engine) -> bool:
    """Return True when the database accepts a connection and answers SELECT 1."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return True
    except SQLAlchemyError as exc:
        logger.warning("Database health check failed: %s", type(exc).__name__)
        return False
