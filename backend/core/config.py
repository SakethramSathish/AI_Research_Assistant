"""Centralized backend configuration loaded from environment variables."""

from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv

# Resolve .env in backend/ first, then project root
_BACKEND_DIR = Path(__file__).resolve().parent.parent
_ROOT_DIR = _BACKEND_DIR.parent

for _env_candidate in (_BACKEND_DIR / ".env", _ROOT_DIR / ".env"):
    if _env_candidate.exists():
        load_dotenv(dotenv_path=_env_candidate, override=False)
        break
else:
    load_dotenv()


@dataclass(frozen=True)
class Settings:
    """Application settings sourced from environment variables."""

    app_title: str = "AI Research Assistant API"
    app_version: str = "2.0.0"
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    serpapi_key: str = os.getenv("SERPAPI_KEY", "")
    genie_model: str = os.getenv("GENIE_MODEL", "gemini-2.5-flash")
    request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "15"))

    @property
    def search_provider(self) -> str:
        return "serpapi" if bool(self.serpapi_key) else "googlesearch-fallback"

    @property
    def gemini_configured(self) -> bool:
        return bool(self.gemini_api_key)


def get_settings() -> Settings:
    """Return fresh settings reflecting current environment variables."""
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY", ""),
        serpapi_key=os.getenv("SERPAPI_KEY", ""),
        genie_model=os.getenv("GENIE_MODEL", "gemini-2.5-flash"),
        request_timeout=int(os.getenv("REQUEST_TIMEOUT", "15")),
    )
