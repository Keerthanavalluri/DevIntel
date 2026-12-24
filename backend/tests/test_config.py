"""Settings parsing."""

from app.config import Settings


def test_cors_origins_are_split_and_trimmed() -> None:
    """Spaces around comma-separated origins must not be sent to the browser.

    Input: " http://localhost:5173, http://127.0.0.1:5173 "
    Expected: two origins with no surrounding space.
    Catches a CORS bug where the browser rejects an origin that only looks allowed.
    """
    settings = Settings(cors_origins=" http://localhost:5173, http://127.0.0.1:5173 ")

    assert settings.cors_origin_list == [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


def test_blank_cors_entries_are_dropped() -> None:
    """An empty entry from a trailing comma must not become an allow-list item.

    Input: "http://localhost:5173,"
    Expected: a single origin.
    Catches a bug that allows the empty origin.
    """
    settings = Settings(cors_origins="http://localhost:5173,")

    assert settings.cors_origin_list == ["http://localhost:5173"]
