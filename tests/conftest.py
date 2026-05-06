"""
Set required environment variables before any application module is imported.
config.py calls _require() at module level, so these must be in place before
test collection triggers those imports.
"""

import os

os.environ.setdefault("OUTPUT_ROOT", "/tmp/fiction_test")
os.environ.setdefault("TEXT_SUBFOLDER", "text")
os.environ.setdefault("AUDIO_SUBFOLDER", "audio")
os.environ.setdefault("MAX_CONCURRENT_DOWNLOADS", "3")
os.environ.setdefault("MIN_CHAPTER_DELAY", "0.0")
os.environ.setdefault("MAX_CHAPTER_DELAY", "0.0")
os.environ.setdefault("HTTP_RETRY_DELAY", "0.0")
os.environ.setdefault("TTS_BASE_URL", "http://localhost:8880")
os.environ.setdefault("TTS_VOICE", "af_sky")
os.environ.setdefault("TTS_FORMAT", "mp3")
os.environ.setdefault("TTS_CHUNK_CHAR_LIMIT", "3000")
