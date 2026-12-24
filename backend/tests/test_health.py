"""Health endpoint behavior with a reachable database, an unreachable one, and Postgres."""

import os

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


def test_health_ok_when_database_accepts_select() -> None:
    """A database that answers SELECT 1 is reported as healthy.

    Input: in-memory SQLite URL (same check the API uses for Postgres).
    Expected: HTTP 200 and {"status": "ok", "database": "ok"}.
    Catches a bug that marks the API degraded even when the query succeeds,
    including SQLite connections used from FastAPI's worker thread.
    """
    app = create_app("sqlite+pysqlite:///:memory:")

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_health_is_not_mounted_at_the_unversioned_path() -> None:
    """Clients must use the versioned path.

    Input: GET /health
    Expected: HTTP 404.
    Catches a router mounted at the wrong prefix.
    """
    app = create_app("sqlite+pysqlite:///:memory:")

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 404


def test_health_reports_unavailable_database_without_leaking_the_url() -> None:
    """A refused connection is a degraded dependency, and the response stays generic.

    Input: Postgres URL whose port refuses connections. The password is a marker.
    Expected: HTTP 503, database "unavailable", and no password or URL in the body.
    Catches a bug that returns 200 when the database is down, and a bug that
    copies the driver exception (which contains the URL) into the response.
    """
    app = create_app(
        "postgresql+psycopg://devintel:supersecret@127.0.0.1:1/devintel"
    )

    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "database": "unavailable"}
    assert "supersecret" not in response.text
    assert "postgresql" not in response.text


@pytest.mark.integration
def test_health_against_configured_postgres() -> None:
    """The API can run SELECT 1 on the database named by DATABASE_URL.

    Input: DATABASE_URL from the environment. Skipped when that variable is unset.
    Expected: HTTP 200 and database "ok".
    Catches a wrong driver, a bad URL, or a Postgres that is not actually reachable.
    This does not run unless the variable is set, so a missing local database
    does not look like a passing connection.
    """
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        pytest.skip("DATABASE_URL is not set")

    app = create_app(database_url)
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}
