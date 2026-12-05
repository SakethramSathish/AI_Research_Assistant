"""Typed HTTP client for communicating with the FastAPI research backend."""

from dataclasses import dataclass
import os
from typing import Any, Dict, Optional
import requests

DEFAULT_BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/")


class ResearchAPIError(RuntimeError):
    """Normalized error raised when the backend returns an error or is unreachable."""

    def __init__(self, message: str, status_code: Optional[int] = None, detail: Optional[str] = None):
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail


@dataclass(frozen=True)
class BackendHealth:
    """Backend health check status."""

    online: bool
    backend_url: str
    status: str
    version: str = ""
    gemini_configured: bool = False
    search_provider: str = "unknown"
    model: str = "unknown"
    error: Optional[str] = None


def get_backend_url() -> str:
    """Resolve the active backend base URL."""
    return os.getenv("BACKEND_URL", DEFAULT_BACKEND_URL).rstrip("/")


def check_backend_health(backend_url: Optional[str] = None, timeout: int = 4) -> BackendHealth:
    """Query GET /health and return structured diagnostics without raising."""
    url = (backend_url or get_backend_url()).rstrip("/")
    try:
        resp = requests.get(f"{url}/health", timeout=timeout)
        resp.raise_for_status()
        payload = resp.json()
        return BackendHealth(
            online=True,
            backend_url=url,
            status=str(payload.get("status", "ok")),
            version=str(payload.get("version", "")),
            gemini_configured=bool(payload.get("gemini_configured", False)),
            search_provider=str(payload.get("search_provider", "unknown")),
            model=str(payload.get("model", "unknown")),
        )
    except Exception as exc:
        return BackendHealth(
            online=False,
            backend_url=url,
            status="offline",
            error=str(exc),
        )


def run_research(
    query: str,
    num_results: int = 5,
    backend_url: Optional[str] = None,
    timeout: int = 120,
) -> Dict[str, Any]:
    """Call POST /research and return parsed JSON response."""
    cleaned = query.strip()
    if not cleaned:
        raise ResearchAPIError("Please enter a research query before running the pipeline.")

    url = (backend_url or get_backend_url()).rstrip("/")
    try:
        resp = requests.post(
            f"{url}/research",
            json={"query": cleaned, "num_results": int(num_results)},
            timeout=timeout,
        )
    except requests.exceptions.ConnectionError as exc:
        raise ResearchAPIError(
            f"Cannot connect to backend at {url}. Ensure FastAPI is running.",
            detail=str(exc),
        ) from exc
    except requests.exceptions.Timeout as exc:
        raise ResearchAPIError(
            "Research request timed out. Try lowering the number of sources or retrying.",
            detail=str(exc),
        ) from exc
    except requests.exceptions.RequestException as exc:
        raise ResearchAPIError(f"Network error: {exc}", detail=str(exc)) from exc

    if not resp.ok:
        detail = resp.text
        try:
            err_json = resp.json()
            detail = err_json.get("detail", resp.text)
        except Exception:
            pass
        raise ResearchAPIError(
            f"Backend returned HTTP {resp.status_code}",
            status_code=resp.status_code,
            detail=str(detail),
        )

    return resp.json()
