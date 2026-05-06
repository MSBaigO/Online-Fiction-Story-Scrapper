"""Kokoro-FastAPI async HTTP client for text-to-speech synthesis.

Requires Kokoro-FastAPI running locally (or remotely):
    # CPU (Docker):
    docker run -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-cpu:latest
    # GPU (Docker):
    docker run --gpus all -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-gpu:latest

API docs: http://localhost:8880/docs
OpenAI-compatible endpoint: POST /v1/audio/speech
"""

from __future__ import annotations

import os

import aiohttp

from config import TTS_BASE_URL, TTS_VOICE, TTS_FORMAT, TTS_CHUNK_CHAR_LIMIT


def _split_into_chunks(text: str, limit: int = TTS_CHUNK_CHAR_LIMIT) -> list[str]:
    """Split *text* into chunks of at most *limit* chars, breaking on paragraphs."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for para in paragraphs:
        if current and current_len + len(para) + 2 > limit:
            chunks.append("\n\n".join(current))
            current = []
            current_len = 0
        current.append(para)
        current_len += len(para) + 2

    if current:
        chunks.append("\n\n".join(current))

    return chunks


async def synthesize(
    text: str,
    output_path: str,
    voice: str = TTS_VOICE,
    base_url: str = TTS_BASE_URL,
    response_format: str = TTS_FORMAT,
) -> None:
    """Send *text* to Kokoro-FastAPI and save the audio to *output_path*.

    Large texts are split into chunks and the resulting audio is concatenated
    (valid for MP3; use 'wav' only for single-chunk texts).
    """
    chunks = _split_into_chunks(text)
    url = f"{base_url.rstrip('/')}/v1/audio/speech"

    audio_parts: list[bytes] = []

    async with aiohttp.ClientSession() as session:
        for chunk in chunks:
            payload = {
                "model": "kokoro",
                "voice": voice,
                "input": chunk,
                "response_format": response_format,
            }
            async with session.post(url, json=payload) as resp:
                if resp.status != 200:
                    body = await resp.text()
                    raise RuntimeError(
                        f"Kokoro-FastAPI error {resp.status} for chunk: {body[:200]}"
                    )
                audio_parts.append(await resp.read())

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "wb") as f:
        for part in audio_parts:
            f.write(part)
