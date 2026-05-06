import pytest
from pydantic import ValidationError
from api.schemas import ScrapeRequest, TtsRequest


# ---------------------------------------------------------------------------
# ScrapeRequest
# ---------------------------------------------------------------------------

def test_scrape_request_requires_url():
    with pytest.raises(ValidationError):
        ScrapeRequest()


def test_scrape_request_stores_url():
    req = ScrapeRequest(url="https://www.royalroad.com/fiction/12345/my-story")
    assert req.url == "https://www.royalroad.com/fiction/12345/my-story"


def test_scrape_request_chapters_defaults_to_none():
    req = ScrapeRequest(url="https://example.com")
    assert req.chapters is None


def test_scrape_request_accepts_positive_chapter_count():
    req = ScrapeRequest(url="https://example.com", chapters=5)
    assert req.chapters == 5


def test_scrape_request_accepts_chapter_count_of_one():
    req = ScrapeRequest(url="https://example.com", chapters=1)
    assert req.chapters == 1


# ---------------------------------------------------------------------------
# TtsRequest
# ---------------------------------------------------------------------------

def test_tts_request_requires_url():
    with pytest.raises(ValidationError):
        TtsRequest()


def test_tts_request_stores_url():
    req = TtsRequest(url="https://www.royalroad.com/fiction/12345/my-story")
    assert req.url == "https://www.royalroad.com/fiction/12345/my-story"


def test_tts_request_chapters_defaults_to_none():
    req = TtsRequest(url="https://example.com")
    assert req.chapters is None


def test_tts_request_accepts_positive_chapter_count():
    req = TtsRequest(url="https://example.com", chapters=10)
    assert req.chapters == 10
