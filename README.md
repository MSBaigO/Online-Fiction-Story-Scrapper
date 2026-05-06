# Fiction Scraper

A lightweight async Python service that scrapes fiction chapters from a supported web serial site and optionally converts them to audio via a locally-hosted Kokoro-FastAPI TTS engine.

---

## Why

Reading long web serials is easier with offline text files or audio. This project automates both: point it at a fiction URL, get clean `.txt` files in seconds and `.mp3` files in minutes.

---

## Architecture

```
royalroad_scraper/
│
├── api/                    # HTTP layer (FastAPI)
│   ├── app.py              # FastAPI instance
│   ├── schemas.py          # Pydantic request models
│   └── routes.py           # POST /process  POST /tts
│
├── scraper/                # Chapter download pipeline
│   ├── orchestrator.py     # Concurrency control, folder setup
│   └── chapter.py          # ChapterJob dataclass + download logic
│
├── parsers/                # HTML extraction (one concern per file)
│   ├── fiction_page.py     # parse_chapter_list() — fiction index page
│   └── chapter_page.py     # clean_chapter_text() — chapter body
│
├── tts/                    # Text-to-speech pipeline
│   ├── engine.py           # Kokoro-FastAPI async HTTP client
│   └── orchestrator.py     # Walks .txt files, calls engine, saves .mp3
│
├── utils/
│   ├── http.py             # fetch() with retry
│   ├── io.py               # ensure_folder(), save_chapter()
│   └── formatting.py       # URL → human-readable title
│
├── config.py               # All tuneable values, read from env
└── .env                    # Required — copy from .env.example and fill in all values
```

### Request flow

```
POST /process
  └── routes.py
        └── scraper/orchestrator.py   (concurrency, folder setup)
              └── scraper/chapter.py  (fetch → parse → save .txt)
                    ├── utils/http.py
                    └── parsers/chapter_page.py

POST /tts
  └── routes.py
        └── tts/orchestrator.py       (walk .txt files)
              └── tts/engine.py       (chunk → POST Kokoro-FastAPI → save .mp3)
```

Both endpoints return immediately with `"status": "started"` and run the job as a background task.

---

## How to Run

### 1. Install dependencies

```bash
pip install -e ".[dev]"
```

### 2. Configure (required)

```bash
cp .env.example .env
# edit .env — all variables must be set, there are no defaults
```

### 3. Start the API

```bash
uvicorn api.routes:app --reload
```

### 4. Scrape a fiction

```bash
curl -X POST http://localhost:8000/process \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/fiction/some-fiction-title", "chapters": 10}'
```

### 5. Convert to audio (optional)

Requires [Kokoro-FastAPI](https://github.com/remsky/Kokoro-FastAPI) running locally:

```bash
# CPU
docker run -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-cpu:latest
# GPU
docker run --gpus all -p 8880:8880 ghcr.io/remsky/kokoro-fastapi-gpu:latest
```

Then:

```bash
curl -X POST http://localhost:8000/tts \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/fiction/some-fiction-title", "chapters": 10}'
```

### Output structure

```
Output/
└── Mother Of Learning/
    ├── Chapter Text/
    │   ├── chapter_1.txt
    │   └── chapter_2.txt
    └── Chapter Audio/
        ├── chapter_1.mp3
        └── chapter_2.mp3
```

---

## Configuration reference

All values must be set in a `.env` file (or as shell environment variables). The app will raise an error at startup if any variable is missing.

| Variable | Example | Description |
|---|---|---|
| `OUTPUT_ROOT` | `Output` | Root folder for all downloads |
| `TEXT_SUBFOLDER` | `Chapter Text` | Sub-folder name for `.txt` files |
| `AUDIO_SUBFOLDER` | `Chapter Audio` | Sub-folder name for `.mp3` files |
| `MAX_CONCURRENT_DOWNLOADS` | `10` | Parallel chapter download limit |
| `MIN_CHAPTER_DELAY` | `0.8` | Min polite delay between downloads (s) |
| `MAX_CHAPTER_DELAY` | `1.6` | Max polite delay between downloads (s) |
| `HTTP_RETRY_DELAY` | `0.5` | Delay before retrying a failed HTTP request (s) |
| `TTS_BASE_URL` | `http://localhost:8880` | Kokoro-FastAPI base URL |
| `TTS_VOICE` | `am_adam` | Kokoro voice ID |
| `TTS_FORMAT` | `mp3` | Audio output format |
| `TTS_CHUNK_CHAR_LIMIT` | `8000` | Max chars per TTS request chunk |

---

## Tests

Tests live in the `tests/` folder and cover every module in the project. They run fully in-process — no network calls, no real filesystem writes outside `tmp_path`, no external services required.

### Test suite layout

| File | Module under test | What is covered |
|---|---|---|
| `tests/test_formatting.py` | `utils/formatting.py` | Title slug extraction, capitalisation, trailing slashes |
| `tests/test_io.py` | `utils/io.py` | Folder creation (nested, idempotent), chapter file writes and overwrites |
| `tests/test_chapter_page_parser.py` | `parsers/chapter_page.py` | Paragraph extraction, whitespace collapse, missing/empty container |
| `tests/test_fiction_page_parser.py` | `parsers/fiction_page.py` | All 4 CSS selector strategies, link filtering, strategy priority |
| `tests/test_tts_engine.py` | `tts/engine.py` | Chunk splitting — single, empty, oversized, boundary splits, content preservation |
| `tests/test_tts_orchestrator.py` | `tts/orchestrator.py` | Chapter file discovery, numeric sort, empty-file skip, chapter limit, `FileNotFoundError` paths |
| `tests/test_schemas.py` | `api/schemas.py` | Required fields, optional defaults, valid inputs for both request models |
| `tests/test_http.py` | `utils/http.py` | Response text, session lifecycle (create/close), retry on exception, sleep before retry |

### Running

```bash
# All tests
pytest

# With coverage report
pytest --cov=. --cov-report=term-missing

# Single module
pytest tests/test_tts_engine.py -v
```

### Dependencies

```bash
pip install pytest pytest-asyncio
```

`pytest-asyncio` is required for the async tests (`utils/http.py`, `tts/orchestrator.py`). The `pytest.ini` in the project root sets `asyncio_mode = auto` so no per-test decorators are needed beyond `@pytest.mark.asyncio` on files that need it.
