import os
import requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY", "")

def serpapi_search(query: str, num_results: int = 5) -> List[Dict]:
    #Uses SerpAPI to fetch top results. Returns list of dicts: {title, link, snippet}; Requires SERPAPI_KEY in env.

    if not SERPAPI_KEY:
        raise RuntimeError("SERPAPI_KEY not set. Set env variable or use fallback_search.")
    params = {
        "engine": "google",
        "q": query,
        "api_key": SERPAPI_KEY,
        "num": num_results
    }
    resp = requests.get("https://serpapi.com/search", params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    results = []
    for r in data.get("organic_results", [])[:num_results]:
        results.append({
            "title": r.get("title"),
            "link": r.get("link"),
            "snippet": r.get("snippet")
        })
    return results

def fallback_search(query: str, num_results: int=5) ->List[Dict]:
    try:
        from googlesearch import search
    except Exception:
        raise RuntimeError("googlesearch is not available. Install 'googlesearch-python' or use SERPAPI_KEY")
    out = []
    for url in search(query, num_results=num_results):
        out.append({"title": None, "link": url, "snippet": None})
    return out

def search(query: str, num_results: int=5):
    if SERPAPI_KEY:
        return serpapi_search(query, num_results=num_results)
    return fallback_search(query, num_results=num_results)