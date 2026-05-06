import re
from bs4 import BeautifulSoup

BASE_URL = "https://www.royalroad.com"
CHAPTER_NUMBER_PATTERN = re.compile(r"Chapter\s+(\d+)", re.IGNORECASE)


def _extract_chapters_from_links(links) -> list[tuple]:
    """Return (chapter_number, absolute_url) pairs from a list of <a> tags."""
    chapters = []
    for a in links:
        text = a.get_text(strip=True)
        href = a.get("href")
        match = CHAPTER_NUMBER_PATTERN.search(text)
        if match and href:
            chapters.append((match.group(1), BASE_URL + href))
    return chapters


def parse_chapter_list(html: str) -> list[tuple]:
    """Extract chapter (number, url) pairs from a fiction page.

    Tries multiple CSS selector strategies in order to handle layout variations.
    """
    soup = BeautifulSoup(html, "html.parser")

    # Strategy 1 — div.fiction-chapters layout
    chapters = _extract_chapters_from_links(soup.select("div.fiction-chapters a[href*='/chapter/']"))
    if chapters:
        return chapters

    # Strategy 2 — <a class="chapter">
    chapters = _extract_chapters_from_links(soup.select("a.chapter"))
    if chapters:
        return chapters

    # Strategy 3 — <div class="fiction-chapter">
    chapters = _extract_chapters_from_links(soup.select("div.fiction-chapter a"))
    if chapters:
        return chapters

    # Strategy 4 — Table layout
    return _extract_chapters_from_links(soup.select("tr.chapter-row td a"))
