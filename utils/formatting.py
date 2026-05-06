def format_title_from_url(url: str) -> str:
    slug = url.rstrip("/").split("/")[-1]
    words = slug.replace("-", " ").split()
    return " ".join(w.capitalize() for w in words)


def title_from_chapter_url(url: str) -> str:
    """Extract a human-readable chapter title from a chapter URL.

    e.g. '.../chapter/1505366/chapter-1-it-begins' -> 'Chapter 1 It Begins'
    """
    slug = url.rstrip("/").split("/")[-1]
    words = slug.replace("-", " ").split()
    return " ".join(w.capitalize() for w in words)


def strip_html_tags(text: str) -> str:
    """Remove all HTML tags from *text*, returning plain text."""
    import re
    return re.sub(r"<[^>]+>", "", text)
