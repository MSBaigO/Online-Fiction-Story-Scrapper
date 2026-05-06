import asyncio
import random
from dataclasses import dataclass

from config import MIN_CHAPTER_DELAY, MAX_CHAPTER_DELAY
from utils.http import fetch
from parsers.chapter_page import clean_chapter_text
from utils.io import save_chapter
from utils.formatting import title_from_chapter_url


@dataclass
class ChapterJob:
    """Parameters for a single chapter download task."""

    folder: str
    number: str
    url: str


async def download_chapter(session, job: ChapterJob) -> None:
    """Fetch, parse, and save one chapter; adds a polite delay after saving."""
    try:
        html = await fetch(session, job.url)
        text = clean_chapter_text(html)

        title = title_from_chapter_url(job.url)
        text = f"{title}\n\n{text}"

        save_chapter(job.folder, job.number, text)
        print(f"Saved chapter {job.number}")

        await asyncio.sleep(random.uniform(MIN_CHAPTER_DELAY, MAX_CHAPTER_DELAY))

    except Exception as e:
        print(f"Failed chapter {job.number}: {e}")
