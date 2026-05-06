import os
import asyncio
import aiohttp

from config import OUTPUT_ROOT, TEXT_SUBFOLDER, MAX_CONCURRENT_DOWNLOADS
from utils.formatting import format_title_from_url
from utils.io import ensure_folder
from scraper.chapter import download_chapter, ChapterJob


async def _bounded_download(
    semaphore: asyncio.Semaphore,
    session: aiohttp.ClientSession,
    job: ChapterJob,
) -> None:
    """Acquire the semaphore slot before downloading a single chapter."""
    async with semaphore:
        await download_chapter(session, job)


async def scrape_fiction(url: str, chapters: list[tuple]) -> None:
    """Download all given chapters for a fiction and save them to disk.

    Chapters are downloaded concurrently up to MAX_CONCURRENT_DOWNLOADS.
    """
    ensure_folder(OUTPUT_ROOT)

    story_name = format_title_from_url(url)
    text_folder = os.path.join(OUTPUT_ROOT, story_name, TEXT_SUBFOLDER)
    ensure_folder(text_folder)

    async with aiohttp.ClientSession() as session:
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)
        jobs = [ChapterJob(folder=text_folder, number=num, url=link) for num, link in chapters]
        tasks = [_bounded_download(semaphore, session, job) for job in jobs]
        await asyncio.gather(*tasks)
