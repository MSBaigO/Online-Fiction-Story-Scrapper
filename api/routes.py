import asyncio

from fastapi.responses import JSONResponse

from api.app import app
from api.schemas import ScrapeRequest, TtsRequest
from utils.http import fetch
from parsers.fiction_page import parse_chapter_list
from scraper.orchestrator import scrape_fiction
from tts.orchestrator import convert_chapters_to_audio

scrape_lock = asyncio.Lock()


@app.post("/process")
async def process_chapters(payload: ScrapeRequest) -> JSONResponse:
    """Start a background scrape job and immediately return the chapter count."""
    html = await fetch(None, payload.url)
    all_chapters = parse_chapter_list(html)

    chapters_to_download = all_chapters[:payload.chapters] if payload.chapters is not None else all_chapters
    chapter_count = len(chapters_to_download)

    async def background_job() -> None:
        async with scrape_lock:
            await scrape_fiction(payload.url, chapters_to_download)

    asyncio.create_task(background_job())

    return JSONResponse({
        "status": "started",
        "chapters": chapter_count,
        "message": f"Downloading {chapter_count} chapters",
        "url": payload.url
    })


tts_lock = asyncio.Lock()


@app.post("/tts")
async def text_to_speech(payload: TtsRequest) -> JSONResponse:
    """Convert downloaded chapter .txt files to audio using Kokoro-FastAPI.

    Chapters are processed sequentially and saved alongside the .txt files.
    Requires Kokoro-FastAPI running at the configured base_url.
    """
    async def background_tts() -> None:
        async with tts_lock:
            try:
                await convert_chapters_to_audio(
                    url=payload.url,
                    chapters=payload.chapters,
                )
            except FileNotFoundError:
                print("[TTS] Text files not found — running scraper first")
                html = await fetch(None, payload.url)
                all_chapters = parse_chapter_list(html)
                chapters_to_scrape = all_chapters[:payload.chapters] if payload.chapters is not None else all_chapters
                async with scrape_lock:
                    await scrape_fiction(payload.url, chapters_to_scrape)
                await convert_chapters_to_audio(
                    url=payload.url,
                    chapters=payload.chapters,
                )

    asyncio.create_task(background_tts())

    chapter_desc = f"{payload.chapters} chapters" if payload.chapters else "all chapters"
    return JSONResponse({
        "status": "started",
        "message": f"TTS conversion started for {chapter_desc}",
        "url": payload.url,
    })
