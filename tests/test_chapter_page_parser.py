import pytest
from parsers.chapter_page import clean_chapter_text

_CONTAINER = "chapter-inner chapter-content"


def _wrap(inner: str) -> str:
    return f'<html><body><div class="{_CONTAINER}">{inner}</div></body></html>'


# ---------------------------------------------------------------------------
# Happy path
# ---------------------------------------------------------------------------

def test_extracts_paragraph_text():
    html = _wrap("<p>First paragraph.</p>")
    assert "First paragraph." in clean_chapter_text(html)


def test_joins_paragraphs_with_double_newline():
    html = _wrap("<p>First.</p><p>Second.</p>")
    result = clean_chapter_text(html)
    assert "First.\n\nSecond." in result


def test_extracts_div_text_inside_container():
    html = _wrap("<div>A div paragraph.</div>")
    assert "A div paragraph." in clean_chapter_text(html)


# ---------------------------------------------------------------------------
# Whitespace normalisation
# ---------------------------------------------------------------------------

def test_collapses_internal_whitespace():
    html = _wrap("<p>  Too   much   space  </p>")
    assert "Too much space" in clean_chapter_text(html)


def test_strips_leading_trailing_whitespace_from_paragraphs():
    html = _wrap("<p>   clean   </p>")
    result = clean_chapter_text(html)
    assert result == "clean"


def test_no_triple_blank_lines_in_output():
    paragraphs = "".join(f"<p>Para {i}</p>" for i in range(5))
    result = clean_chapter_text(_wrap(paragraphs))
    assert "\n\n\n" not in result


# ---------------------------------------------------------------------------
# Empty / missing content
# ---------------------------------------------------------------------------

def test_missing_container_returns_empty_string():
    html = "<html><body><p>No container here</p></body></html>"
    assert clean_chapter_text(html) == ""


def test_empty_html_returns_empty_string():
    assert clean_chapter_text("") == ""


def test_empty_container_returns_empty_string():
    assert clean_chapter_text(_wrap("")) == ""


def test_container_with_only_whitespace_tags_returns_empty_string():
    html = _wrap("<p>   </p><p></p>")
    assert clean_chapter_text(html) == ""
