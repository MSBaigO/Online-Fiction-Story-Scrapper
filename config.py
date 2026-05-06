"""Central configuration — all tuneable values read from environment variables.

Copy .env.example to .env and adjust values before running.
"""

import os
from dotenv import load_dotenv

load_dotenv()


def _require(key: str) -> str:
    value = os.getenv(key)
    if value is None:
        raise RuntimeError(f"Missing required environment variable: {key}")
    return value


# ---------------------------------------------------------------------------
# Scraper
# ---------------------------------------------------------------------------
OUTPUT_ROOT: str = _require("OUTPUT_ROOT")
TEXT_SUBFOLDER: str = _require("TEXT_SUBFOLDER")
MAX_CONCURRENT_DOWNLOADS: int = int(_require("MAX_CONCURRENT_DOWNLOADS"))
MIN_CHAPTER_DELAY: float = float(_require("MIN_CHAPTER_DELAY"))
MAX_CHAPTER_DELAY: float = float(_require("MAX_CHAPTER_DELAY"))
HTTP_RETRY_DELAY: float = float(_require("HTTP_RETRY_DELAY"))

# ---------------------------------------------------------------------------
# TTS (Kokoro-FastAPI)
# ---------------------------------------------------------------------------
AUDIO_SUBFOLDER: str = _require("AUDIO_SUBFOLDER")
TTS_BASE_URL: str = _require("TTS_BASE_URL")
TTS_VOICE: str = _require("TTS_VOICE")
TTS_FORMAT: str = _require("TTS_FORMAT")
TTS_CHUNK_CHAR_LIMIT: int = int(_require("TTS_CHUNK_CHAR_LIMIT"))
