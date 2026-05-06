import pytest
from utils.formatting import format_title_from_url, title_from_chapter_url


# ---------------------------------------------------------------------------
# format_title_from_url
# ---------------------------------------------------------------------------

def test_format_title_capitalizes_each_word():
    assert format_title_from_url("https://www.royalroad.com/fiction/12345/the-last-hero") == "The Last Hero"


def test_format_title_handles_trailing_slash():
    assert format_title_from_url("https://www.royalroad.com/fiction/12345/my-great-story/") == "My Great Story"


def test_format_title_single_word_slug():
    assert format_title_from_url("https://example.com/stories/wanderer") == "Wanderer"


def test_format_title_uses_last_path_segment_only():
    assert format_title_from_url("https://example.com/a/b/c/final-slug") == "Final Slug"


def test_format_title_already_capitalized_stays_capitalized():
    assert format_title_from_url("https://example.com/fiction/HERO-story") == "Hero Story"


# ---------------------------------------------------------------------------
# title_from_chapter_url
# ---------------------------------------------------------------------------

def test_chapter_title_extracts_slug_from_deep_url():
    url = "https://www.royalroad.com/fiction/12345/story/chapter/1505366/chapter-1-it-begins"
    assert title_from_chapter_url(url) == "Chapter 1 It Begins"


def test_chapter_title_handles_trailing_slash():
    url = "https://www.royalroad.com/fiction/12345/story/chapter/1505366/chapter-1-it-begins/"
    assert title_from_chapter_url(url) == "Chapter 1 It Begins"


def test_chapter_title_single_segment():
    assert title_from_chapter_url("https://example.com/prologue") == "Prologue"


def test_chapter_title_capitalizes_all_words():
    url = "https://example.com/chapter/99/the-end-of-all-things"
    assert title_from_chapter_url(url) == "The End Of All Things"
