"""Unit and Streamlit AppTest integration tests for the Neo-Brutalist frontend."""

import base64
from pathlib import Path
import sys
import pytest
import requests
from streamlit.testing.v1 import AppTest

FRONTEND_DIR = str(Path(__file__).resolve().parent.parent)
if FRONTEND_DIR not in sys.path:
    sys.path.insert(0, FRONTEND_DIR)

from client.api_client import BackendHealth, ResearchAPIError, check_backend_health, run_research  # noqa: E402
from components.common import badge_html, esc  # noqa: E402
from components.report_view import _safe_filename, _safe_url  # noqa: E402
from utils.theme import load_css_text  # noqa: E402

APP_PATH = str(Path(FRONTEND_DIR) / "app.py")


def test_design_tokens_and_styles_include_light_and_dark_themes():
    css = load_css_text()
    assert ":root {" in css
    assert ':root[data-nb-theme="dark"]' in css
    assert "--nb-bg:" in css
    assert "--nb-shadow-md:" in css
    assert "@media (prefers-reduced-motion: reduce)" in css


def test_html_escaping_and_url_sanitization():
    assert esc('<script>alert("x")</script>') == "&lt;script&gt;alert(&quot;x&quot;)&lt;/script&gt;"
    assert "nb-badge--yellow" in badge_html("LIVE", tone="yellow")
    assert _safe_url("https://example.com/a") == "https://example.com/a"
    assert _safe_url("javascript:alert(1)") == ""
    assert _safe_filename("AI & ML / 2026!", "pdf") == "research_AI_ML_2026.pdf"


def test_run_research_rejects_empty_query():
    with pytest.raises(ResearchAPIError):
        run_research("   ", num_results=5)


def test_check_backend_health_handles_offline(monkeypatch):
    def fake_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError("refused")

    monkeypatch.setattr("client.api_client.requests.get", fake_get)
    health = check_backend_health("http://127.0.0.1:9999")
    assert health.online is False
    assert health.status == "offline"


def test_streamlit_app_theme_toggle_navigation_and_research_flow(monkeypatch):
    monkeypatch.setattr(
        "client.api_client.check_backend_health",
        lambda *args, **kwargs: BackendHealth(
            online=True,
            backend_url="http://127.0.0.1:8000",
            status="ok",
            version="2.0.0",
            gemini_configured=True,
            search_provider="serpapi",
            model="gemini-2.5-flash",
        ),
    )

    sample_pdf_b64 = base64.b64encode(b"%PDF-1.4\n%test\n").decode("utf-8")
    monkeypatch.setattr(
        "client.api_client.run_research",
        lambda query, num_results=5, **kwargs: {
            "results": [{"title": "Doc 1", "link": "https://example.com/1", "snippet": "Snippet"}],
            "consolidated": f"Consolidated report for {query}.",
            "bullets": ["Key point A", "Key point B"],
            "per_source": [{"url": "https://example.com/1", "title": "Doc 1", "summary": "Source summary"}],
            "references": [{"url": "https://example.com/1", "title": "Doc 1"}],
            "llm_raw": '{"ok": true}',
            "pdf_b64": sample_pdf_b64,
        },
    )

    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception
    assert at.session_state["nb_theme"] == "light"

    # Toggle to Dark Mode
    at.button(key="theme_toggle_btn").click().run()
    assert not at.exception
    assert at.session_state["nb_theme"] == "dark"
    assert at.button(key="theme_toggle_btn").label == "☀ Light Mode"

    # Toggle back to Light Mode
    at.button(key="theme_toggle_btn").click().run()
    assert not at.exception
    assert at.session_state["nb_theme"] == "light"
    assert at.button(key="theme_toggle_btn").label == "☾ Dark Mode"

    # Navigate to System & API and Session History
    at.button(key="nav_system").click().run()
    assert not at.exception
    assert at.session_state["active_view"] == "system"

    at.button(key="nav_history").click().run()
    assert not at.exception
    assert at.session_state["active_view"] == "history"

    # Return to Research Studio, click quick-fill chip, and execute research
    at.button(key="nav_studio").click().run()
    at.button(key="example_chip_0").click().run()
    assert at.session_state["query_input"] == "Machine Learning Transformers"

    at.button(key="run_research_btn").click().run()
    assert not at.exception
    assert at.session_state["current_result"] is not None
    assert len(at.session_state["research_history"]) == 1
    assert "Consolidated report for Machine Learning Transformers." in at.session_state["current_result"]["data"]["consolidated"]
