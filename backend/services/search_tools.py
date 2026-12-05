"""Web search integration using SerpAPI with googlesearch fallback."""

from typing import Dict, List
import requests
from core.config import get_settings


def serpapi_search(query: str, num_results: int = 5) -> List[Dict]:
    """Fetch top search results via SerpAPI Google Search."""
    settings = get_settings()
    if not settings.serpapi_key:
        raise RuntimeError("SERPAPI_KEY not set. Set env variable or use fallback_search.")

    params = {
        "engine": "google",
        "q": query,
        "api_key": settings.serpapi_key,
        "num": num_results,
    }
    resp = requests.get("https://serpapi.com/search", params=params, timeout=settings.request_timeout)
    resp.raise_for_status()
    data = resp.json()

    results = []
    for item in data.get("organic_results", [])[:num_results]:
        results.append(
            {
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet"),
            }
        )
    return results


def fallback_search(query: str, num_results: int = 5) -> List[Dict]:
    """Fallback Google search using googlesearch-python."""
    try:
        from googlesearch import search as google_search
    except Exception as exc:
        raise RuntimeError(
            "googlesearch is not available. Install 'googlesearch-python' or configure SERPAPI_KEY."
        ) from exc

    results = []
    for url in google_search(query, num_results=num_results):
        results.append({"title": None, "link": url, "snippet": None})
    return results


def search(query: str, num_results: int = 5) -> List[Dict]:
    """Execute web search via SerpAPI if configured, otherwise fallback search."""
    settings = get_settings()
    if settings.serpapi_key:
        return serpapi_search(query, num_results=num_results)
    return fallback_search(query, num_results=num_results)
