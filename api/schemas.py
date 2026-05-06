from pydantic import BaseModel


class ScrapeRequest(BaseModel):
    url: str
    chapters: int | None = None


class TtsRequest(BaseModel):
    url: str
    chapters: int | None = None  # number of chapters from the start; None = all on disk
