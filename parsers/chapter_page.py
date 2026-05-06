import re
from bs4 import BeautifulSoup


def clean_chapter_text(html: str) -> str:
    """Extract and normalise the readable text from a fiction chapter page."""
    soup = BeautifulSoup(html, "html.parser")
    container = soup.select_one("div.chapter-inner.chapter-content")
    if not container:
        return ""

    paragraphs = []
    for tag in container.find_all(["p", "div"], recursive=True):
        text = re.sub(r"\s+", " ", tag.get_text(" ", strip=True)).strip()
        if text:
            paragraphs.append(text)

    return re.sub(r"\n{3,}", "\n\n", "\n\n".join(paragraphs))
