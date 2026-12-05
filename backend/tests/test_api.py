"""Tests for FastAPI endpoints, extraction fallback, JSON parsing, and PDF generation."""

import base64
from pathlib import Path
import sys
from fastapi.testclient import TestClient

# Ensure backend package directory is importable
BACKEND_DIR = str(Path(__file__).resolve().parent.parent)
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from main import app  # noqa: E402
from services.extractor import extract_text  # noqa: E402
from services.llm_client import _parse_json_response  # noqa: E402
from services.pdf_report import generate_pdf_bytes  # noqa: E402

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "ai-research-assistant"
    assert "gemini_configured" in body
    assert body["search_provider"] in ("serpapi", "googlesearch-fallback")


def test_research_validation_rejects_blank_query():
    resp = client.post("/research", json={"query": "   ", "num_results": 3})
    assert resp.status_code == 422


def test_research_validation_rejects_out_of_range_num_results():
    resp = client.post("/research", json={"query": "Transformers", "num_results": 25})
    assert resp.status_code == 422


def test_research_endpoint_with_mocked_pipeline(monkeypatch):
    sample_pdf = generate_pdf_bytes(
        title="Research: Test & Verification",
        query="Test & <Verification>",
        per_source=[{"url": "https://example.com?a=1&b=2", "title": "Example & Co", "summary": "Clean summary."}],
        consolidated="Consolidated test summary.",
        bullets=["Point 1", "Point 2 <verified>"],
        references=[{"url": "https://example.com?a=1&b=2", "title": "Example & Co"}],
    )

    def fake_pipeline(query: str, num_results: int = 5):
        return {
            "results": [{"title": "Example", "link": "https://example.com", "snippet": "Snippet"}],
            "docs": [],
            "llm_raw": '{"consolidated": "ok"}',
            "consolidated": "Consolidated test summary.",
            "per_source": [{"url": "https://example.com", "title": "Example", "summary": "Clean summary."}],
            "bullets": ["Point 1", "Point 2"],
            "references": [{"url": "https://example.com", "title": "Example"}],
            "pdf_bytes": sample_pdf,
        }

    monkeypatch.setattr("api.routes.run_research_pipeline", fake_pipeline)
    resp = client.post("/research", json={"query": "Test query", "num_results": 3})
    assert resp.status_code == 200
    data = resp.json()
    assert data["consolidated"] == "Consolidated test summary."
    assert len(data["bullets"]) == 2
    decoded_pdf = base64.b64decode(data["pdf_b64"])
    assert decoded_pdf.startswith(b"%PDF")


def test_extractor_beautifulsoup_fallback_and_empty_html(monkeypatch):
    html = "<html><head><title>Test &amp; Title</title></head><body><script>bad()</script><p>Hello World</p></body></html>"
    meta = extract_text("https://example.com/article", html=html)
    assert meta["title"] == "Test & Title"
    assert "Hello World" in meta["text"]
    assert "bad()" not in meta["text"]

    monkeypatch.setattr("services.extractor.fetch_page", lambda url: {"url": url, "html": "", "error": "404"})
    empty_meta = extract_text("https://example.com/missing", html=None)
    assert empty_meta["text"] == ""
    assert empty_meta["error"] == "404"


def test_parse_json_response_strips_markdown_fences():
    fenced = '```json\n{"consolidated": "Summary", "bullets": ["A"]}\n```'
    parsed = _parse_json_response(fenced)
    assert parsed is not None
    assert parsed["consolidated"] == "Summary"
    assert parsed["bullets"] == ["A"]


def test_pdf_generator_escapes_xml_characters():
    pdf_bytes = generate_pdf_bytes(
        title="R&D <2026>",
        query="AI & ML <Benchmark>",
        per_source=[{"url": "https://example.com/?q=a&b=c", "title": "A & B <Source>", "summary": "5 < 10 & 10 > 5"}],
        consolidated="Summary with & and <tags>.",
        bullets=["Bullet <1> & <2>"],
        references=[{"url": "https://example.com/?x=1&y=2", "title": "Ref & Link"}],
    )
    assert pdf_bytes.startswith(b"%PDF")
