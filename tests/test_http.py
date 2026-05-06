import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from utils.http import fetch


def _make_mock_session(response_text: str):
    """Return a mock aiohttp session whose .get() yields response_text."""
    mock_resp = AsyncMock()
    mock_resp.text.return_value = response_text

    mock_cm = MagicMock()
    mock_cm.__aenter__ = AsyncMock(return_value=mock_resp)
    mock_cm.__aexit__ = AsyncMock(return_value=False)

    mock_session = MagicMock()
    mock_session.get.return_value = mock_cm
    return mock_session


# ---------------------------------------------------------------------------
# Successful fetch
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_fetch_returns_response_text():
    session = _make_mock_session("<html>content</html>")
    result = await fetch(session, "https://example.com")
    assert result == "<html>content</html>"


@pytest.mark.asyncio
async def test_fetch_passes_url_to_session_get():
    session = _make_mock_session("ok")
    await fetch(session, "https://example.com/page")
    session.get.assert_called_once_with("https://example.com/page")


# ---------------------------------------------------------------------------
# Session management when session=None
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_fetch_creates_session_when_none_provided(monkeypatch):
    mock_resp = AsyncMock()
    mock_resp.text.return_value = "<html/>"

    mock_cm = MagicMock()
    mock_cm.__aenter__ = AsyncMock(return_value=mock_resp)
    mock_cm.__aexit__ = AsyncMock(return_value=False)

    mock_session = MagicMock()
    mock_session.get.return_value = mock_cm
    mock_session.close = AsyncMock()

    monkeypatch.setattr("utils.http.aiohttp.ClientSession", lambda: mock_session)
    result = await fetch(None, "https://example.com")
    assert result == "<html/>"


@pytest.mark.asyncio
async def test_fetch_closes_internally_created_session(monkeypatch):
    mock_resp = AsyncMock()
    mock_resp.text.return_value = "text"

    mock_cm = MagicMock()
    mock_cm.__aenter__ = AsyncMock(return_value=mock_resp)
    mock_cm.__aexit__ = AsyncMock(return_value=False)

    mock_session = MagicMock()
    mock_session.get.return_value = mock_cm
    mock_session.close = AsyncMock()

    monkeypatch.setattr("utils.http.aiohttp.ClientSession", lambda: mock_session)
    await fetch(None, "https://example.com")
    mock_session.close.assert_awaited_once()


@pytest.mark.asyncio
async def test_fetch_does_not_close_caller_provided_session():
    session = _make_mock_session("ok")
    session.close = AsyncMock()
    await fetch(session, "https://example.com")
    session.close.assert_not_awaited()


# ---------------------------------------------------------------------------
# Retry on exception
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_fetch_retries_once_after_exception(monkeypatch):
    call_count = 0
    mock_resp = AsyncMock()
    mock_resp.text.return_value = "recovered"

    async def flaky_aenter():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise ConnectionError("transient error")
        return mock_resp

    mock_cm = MagicMock()
    mock_cm.__aenter__ = AsyncMock(side_effect=flaky_aenter)
    mock_cm.__aexit__ = AsyncMock(return_value=False)

    session = MagicMock()
    session.get.return_value = mock_cm

    monkeypatch.setattr("utils.http.asyncio.sleep", AsyncMock())
    result = await fetch(session, "https://example.com")
    assert result == "recovered"
    assert call_count == 2


@pytest.mark.asyncio
async def test_fetch_sleeps_before_retry(monkeypatch):
    call_count = 0
    mock_resp = AsyncMock()
    mock_resp.text.return_value = "ok"

    async def flaky_aenter():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise ConnectionError("error")
        return mock_resp

    mock_cm = MagicMock()
    mock_cm.__aenter__ = AsyncMock(side_effect=flaky_aenter)
    mock_cm.__aexit__ = AsyncMock(return_value=False)

    session = MagicMock()
    session.get.return_value = mock_cm

    mock_sleep = AsyncMock()
    monkeypatch.setattr("utils.http.asyncio.sleep", mock_sleep)
    await fetch(session, "https://example.com")
    mock_sleep.assert_awaited_once()
