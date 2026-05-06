import pytest
from bs4 import BeautifulSoup
from parsers.fiction_page import parse_chapter_list, _extract_chapters_from_links, BASE_URL


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _links_from_html(html: str):
    return BeautifulSoup(html, "html.parser").find_all("a")


# ---------------------------------------------------------------------------
# _extract_chapters_from_links
# ---------------------------------------------------------------------------

def test_extract_returns_number_and_absolute_url():
    html = '<a href="/fiction/1/chapter/100/chapter-1-start">Chapter 1 - Start</a>'
    result = _extract_chapters_from_links(_links_from_html(html))
    assert result == [("1", BASE_URL + "/fiction/1/chapter/100/chapter-1-start")]


def test_extract_skips_link_with_no_href():
    html = "<a>Chapter 1 — no link</a>"
    assert _extract_chapters_from_links(_links_from_html(html)) == []


def test_extract_skips_link_with_no_chapter_number():
    html = '<a href="/fiction/1/chapter/100/prologue">Prologue</a>'
    assert _extract_chapters_from_links(_links_from_html(html)) == []


def test_extract_returns_all_matching_links():
    html = (
        '<a href="/fiction/1/chapter/100/chapter-1">Chapter 1</a>'
        '<a href="/fiction/1/chapter/101/chapter-2">Chapter 2</a>'
    )
    result = _extract_chapters_from_links(_links_from_html(html))
    assert len(result) == 2
    assert result[0][0] == "1"
    assert result[1][0] == "2"


def test_extract_is_case_insensitive_for_chapter_keyword():
    html = '<a href="/fiction/1/chapter/100/ch-1">chapter 1 title</a>'
    result = _extract_chapters_from_links(_links_from_html(html))
    assert result[0][0] == "1"


def test_extract_empty_link_list_returns_empty():
    assert _extract_chapters_from_links([]) == []


# ---------------------------------------------------------------------------
# parse_chapter_list — strategy selection
# ---------------------------------------------------------------------------

def test_strategy1_div_fiction_chapters():
    html = """
    <div class="fiction-chapters">
      <a href="/fiction/1/chapter/100/chapter-1">Chapter 1</a>
      <a href="/fiction/1/chapter/101/chapter-2">Chapter 2</a>
    </div>
    """
    result = parse_chapter_list(html)
    assert len(result) == 2
    assert result[0] == ("1", BASE_URL + "/fiction/1/chapter/100/chapter-1")


def test_strategy2_anchor_class_chapter_fallback():
    html = '<a class="chapter" href="/fiction/1/chapter/100/chapter-1">Chapter 1</a>'
    result = parse_chapter_list(html)
    assert result[0][0] == "1"


def test_strategy3_div_fiction_chapter_fallback():
    html = """
    <div class="fiction-chapter">
      <a href="/fiction/1/chapter/100/chapter-1">Chapter 1</a>
    </div>
    """
    result = parse_chapter_list(html)
    assert result[0][0] == "1"


def test_strategy4_table_row_fallback():
    html = """
    <table>
      <tr class="chapter-row">
        <td><a href="/fiction/1/chapter/100/chapter-1">Chapter 1</a></td>
      </tr>
    </table>
    """
    result = parse_chapter_list(html)
    assert result[0][0] == "1"


def test_returns_empty_list_when_no_chapters_found():
    assert parse_chapter_list("<html><body><p>Nothing here</p></body></html>") == []


def test_strategy1_takes_priority_over_strategy2():
    # Both selectors match, but strategy 1 should win and return its links.
    html = """
    <div class="fiction-chapters">
      <a href="/fiction/1/chapter/100/chapter-1">Chapter 1</a>
    </div>
    <a class="chapter" href="/fiction/1/chapter/200/chapter-99">Chapter 99</a>
    """
    result = parse_chapter_list(html)
    assert len(result) == 1
    assert result[0][0] == "1"
