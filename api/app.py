from fastapi import FastAPI

app = FastAPI(
    title="Fiction Scraper API",
    description="Triggers the chapter downloader",
    version="1.0.0"
)
