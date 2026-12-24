import pytest

from app.config import get_settings
from app.database import reset_engine


@pytest.fixture(autouse=True)
def isolated_settings():
    get_settings.cache_clear()
    reset_engine()
    yield
    get_settings.cache_clear()
    reset_engine()
