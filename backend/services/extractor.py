"""Web page fetching and readable text extraction."""

from typing import Dict, Optional
import requests
from bs4 import BeautifulSoup

try:
    from newspaper import Article
except Exception:
    Article = None

HEADERS = {"User-Agent": "ai-research-assistant/2.0 (+https://localhost)"}


def fetch_page(url: str, timeout: int = 10) -> Dict:
    """Fetch raw HTML from a URL and return metadata."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        return {"url": url, "html": resp.text, "status": resp.status_code}
    except Exception as exc:
        return {"url": url, "html": "", "error": str(exc)}


def extract_text(url: str, html: Optional[str] = None) -> Dict:
    """
    Extract readable text and metadata using newspaper3k when available,
    falling back cleanly to BeautifulSoup HTML parsing.
    """
    if not html:
        fetched = fetch_page(url)
        html = fetched.get("html", "")
        if not html:
            return {
                "title": None,
                "authors": [],
                "publish_date": None,
                "text": "",
                "url": url,
                "error": fetched.get("error"),
            }

    if Article is not None:
        try:
            art = Article(url)
            art.download(input_html=html)
            art.parse()
            if art.text and art.text.strip():
                return {
                    "title": art.title,
                    "authors": art.authors,
                    "publish_date": str(art.publish_date) if art.publish_date else None,
                    "text": art.text,
                    "url": url,
                }
        except Exception:
            pass

    try:
        soup = BeautifulSoup(html or "", "html.parser")
        for tag in soup(["script", "style", "noscript", "svg"]):
            tag.decompose()
        raw_text = soup.get_text(separator="\n")
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        joined = "\n".join(lines[:5000])
        title = soup.title.string.strip() if soup.title and soup.title.string else None
        return {
            "title": title,
            "authors": [],
            "publish_date": None,
            "text": joined,
            "url": url,
        }
    except Exception as exc:
        return {
            "title": None,
            "authors": [],
            "publish_date": None,
            "text": "",
            "url": url,
            "error": str(exc),
        }
