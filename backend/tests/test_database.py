from app.config import get_settings
from app.database import check_database, database_name


def test_check_database_requires_configuration(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "  ")

    assert check_database() == "DATABASE_URL is not configured"
    assert database_name(get_settings().database_url) is None


def test_check_database_rejects_invalid_url_without_connecting(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "not-a-database-url")

    error = check_database()

    assert error is not None
    assert "secret" not in error
