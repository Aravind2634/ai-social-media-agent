import os
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

BACKEND_ROOT = Path(__file__).resolve().parents[2]


def _allowed_origins() -> list[str]:
    origins = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ]
    configured = os.getenv("ALLOWED_ORIGINS", os.getenv("FRONTEND_ORIGIN", ""))
    for value in configured.split(","):
        origin = value.strip().rstrip("/")
        if not origin:
            continue
        url = urlsplit(origin)
        if (
            url.scheme not in {"http", "https"}
            or not url.hostname
            or url.username is not None
            or url.path
            or any(char in origin for char in "*?#")
            or any(char.isspace() for char in origin)
        ):
            raise ValueError("ALLOWED_ORIGINS must contain exact HTTP(S) origins separated by commas.")
        origins.append(origin)
    return list(dict.fromkeys(origins))


class Settings:
    def __init__(self) -> None:
        load_dotenv(BACKEND_ROOT / ".env", override=False)
        self.allowed_origins = _allowed_origins()
        self.groq_api_key = os.getenv("GROQ_API_KEY") or None
        self.groq_model = os.getenv("GROQ_MODEL") or None
        self.tavily_api_key = os.getenv("TAVILY_API_KEY") or None
        self.gemini_api_key = os.getenv("GEMINI_API_KEY") or None
        self.gemini_model = os.getenv("GEMINI_MODEL") or None
        self.gemini_image_model = os.getenv("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
        self.crawl_timeout_seconds = int(os.getenv("CRAWL_TIMEOUT_SECONDS", "25"))
        self.max_crawl_pages = int(os.getenv("MAX_CRAWL_PAGES", "8"))
        self.crawl_max_business_pages = int(os.getenv("CRAWL_MAX_BUSINESS_PAGES", "5"))
        self.max_content_chars = int(os.getenv("MAX_CONTENT_CHARS", "60000"))
        self.crawl_page_max_chars = int(os.getenv("CRAWL_PAGE_MAX_CHARS", "3500"))
        self.analyzer_max_input_chars = int(os.getenv("ANALYZER_MAX_INPUT_CHARS", "12000"))
        self.analyzer_max_input_tokens = int(os.getenv("ANALYZER_MAX_INPUT_TOKENS", "3500"))
        self.analyzer_page_max_chars = int(os.getenv("ANALYZER_PAGE_MAX_CHARS", "8000"))
        self.analyzer_chunk_chars = int(os.getenv("ANALYZER_CHUNK_CHARS", "4500"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
