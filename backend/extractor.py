import requests
from newspaper import Article
from bs4 import BeautifulSoup
from typing import Dict

HEADERS = {"User-Agent": "ai-research-assistant/1.0 (+https://example.com)"}

def fetch_page(url: str, timeout: int = 10) -> Dict:
    #Fetch raw HTML and return important metadata
    try:
        resp = requests.get(url, headers=HEADERS, timeout=timeout)
        resp.raise_for_status()
        html = resp.text
        return{"url": url, "html": html, "status": resp.status_code}
    except Exception as e:
        return {"url": url, "html": "", "error": str(e)}
    
def extract_text(url: str, html: str=None) -> Dict:
    """
    Extract readable text and metadata using newspaper3k (best) or BeautifulSoup fallback.
    Returns dict {title, authors, publish_date, text}
    """
    try:
        if not html:
            fetched = fetch_page(url)
            html = fetched.get("html", "")
            if not html:
                return {"title": None, "authors": [], "publish_date": None, "text": text, "url": url}
        art = Article(url)
        art.download(input_html = html)
        art.parse()
        text = art.text
        meta = {
            "title": art.title,
            "authors": art.authors,
            "publish_date": str(art.publish_date) if art.publish_date else None,
            "text": text,
            "url": url
        }
        return meta
    except Exception:
        #fallback: basic text extraction
        try:
            soup = BeautifulSoup(html or "", "html.parser")
            #remove scripts/styles
            for s in soup (["script", "style", "noscript"]):
                s.decompose()
            texts = soup.get_text(separator="\n")
            lines = [l.strip() for l in texts.splitlines() if l.strip()]
            joined = "\n".join(lines[:5000]) #Cap
            return{"title": soup.title.string if soup.title else None, "author": [], "publish_date": None, "text": joined, "url": url}
        except Exception as e:
            return {"title": None, "authors": [], "publish_date": None, "text": "", "url": url, "error": str(e)}