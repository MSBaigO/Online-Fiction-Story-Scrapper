"""Convert scraped chapter .txt files to .mp3 audio files using Kokoro-FastAPI."""

from __future__ import annotations

import asyncio
import os
from pathlib import Path

from config import OUTPUT_ROOT, TEXT_SUBFOLDER, AUDIO_SUBFOLDER, TTS_BASE_URL, TTS_VOICE, TTS_FORMAT
from utils.formatting import format_title_from_url
from tts.engine import synthesize


def _chapter_txt_files(story_folder: str) -> list[Path]:
    """Return sorted chapter .txt files from *story_folder*."""
    folder = Path(story_folder)
    return sorted(folder.glob("chapter_*.txt"), key=lambda p: _chapter_number(p.stem))


def _chapter_number(stem: str) -> int:
    try:
        return int(stem.split("_", 1)[1])
    except (IndexError, ValueError):
        return 0


async def convert_chapters_to_audio(
    url: str,
    chapters: int | None = None,
) -> list[str]:
    """Convert chapter text files for *url* to .mp3 audio files via Kokoro-FastAPI.

    Args:
        url: Fiction URL — used to resolve the Output sub-folder.
        chapters: Number of chapters to process from the start. ``None`` processes all.

    Returns:
        List of paths to the produced audio files.
    """
    story_name = format_title_from_url(url)
    text_folder = os.path.join(OUTPUT_ROOT, story_name, TEXT_SUBFOLDER)
    audio_folder = os.path.join(OUTPUT_ROOT, story_name, AUDIO_SUBFOLDER)

    if not os.path.isdir(text_folder):
        raise FileNotFoundError(
            f"Text folder not found: '{text_folder}'. "
            "Run the scraper first to download chapters."
        )

    txt_files = _chapter_txt_files(text_folder)
    if not txt_files:
        raise FileNotFoundError(f"No chapter_*.txt files found in '{text_folder}'.")

    if chapters is not None:
        txt_files = txt_files[:chapters]

    os.makedirs(audio_folder, exist_ok=True)

    produced: list[str] = []
    for txt_path in txt_files:
        audio_path = Path(audio_folder) / txt_path.with_suffix(".mp3").name

        text = txt_path.read_text(encoding="utf-8").strip()
        if not text:
            print(f"[TTS] Skipping {txt_path.name} — file is empty")
            continue

        print(f"[TTS] Synthesising {txt_path.name} → {audio_path.name}")
        await synthesize(
            text=text,
            output_path=str(audio_path),
            voice=TTS_VOICE,
            base_url=TTS_BASE_URL,
            response_format=TTS_FORMAT,
        )
        produced.append(str(audio_path))
        print(f"[TTS] Saved {audio_path}")

    return produced
