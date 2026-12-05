"""System diagnostics, live backend status, pipeline map, and design tokens view."""

import streamlit as st

from components.common import badge_html, esc, render_callout, render_section_header, render_stat_grid
from client.api_client import BackendHealth, check_backend_health


def render_system_view(health: BackendHealth) -> None:
    """Render live backend health diagnostics and pipeline architecture overview."""
    render_section_header(
        kicker="SYSTEM & DIAGNOSTICS",
        title="Backend Connectivity & Architecture",
        right_badge="LIVE PROBE" if health.online else "OFFLINE",
        tone="mint" if health.online else "coral",
    )

    col_refresh, _ = st.columns([1.2, 2.8])
    with col_refresh:
        if st.button("Refresh Health Check", key="refresh_health_btn", type="primary", use_container_width=True):
            st.session_state["backend_health"] = check_backend_health()
            st.toast("Backend health status refreshed.")
            st.rerun()

    render_stat_grid(
        [
            {"label": "API Status", "value": "ONLINE" if health.online else "OFFLINE", "highlight": health.online},
            {"label": "Active Model", "value": health.model if health.online else "—", "highlight": False},
            {"label": "Search Engine", "value": health.search_provider if health.online else "—", "highlight": False},
            {
                "label": "Gemini Key",
                "value": "CONFIGURED" if health.gemini_configured else "MISSING",
                "highlight": False,
            },
        ]
    )

    if health.online:
        render_callout(
            f"Connected to {health.backend_url}",
            f"FastAPI service v{health.version or '2.0'} is responding normally on /health and /research.",
            tone="success",
        )
    else:
        render_callout(
            f"Backend Unreachable at {health.backend_url}",
            f"Start the backend server with `uvicorn main:app --reload --port 8000` inside backend/. Error: {health.error}",
            tone="error",
        )

    render_section_header(
        kicker="EXECUTION FLOW",
        title="4-Stage Research Pipeline",
        right_badge="POST /research",
        tone="yellow",
    )
    st.markdown(
        """
        <div class="nb-stage-strip">
          <div class="nb-stage-pill">
            <strong>01 // Search</strong>
            <span>SerpAPI Google search or googlesearch-python fallback</span>
          </div>
          <div class="nb-stage-pill">
            <strong>02 // Extract</strong>
            <span>HTML retrieval + readable article &amp; BeautifulSoup parsing</span>
          </div>
          <div class="nb-stage-pill">
            <strong>03 // Synthesize</strong>
            <span>Gemini structured JSON consolidated + per-source insights</span>
          </div>
          <div class="nb-stage-pill">
            <strong>04 // Export</strong>
            <span>ReportLab A4 PDF compilation encoded for instant download</span>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_section_header(
        kicker="DESIGN SYSTEM",
        title="Neo-Brutalist Palette Tokens",
        right_badge="LIGHT + DARK",
        tone="cobalt",
    )
    st.markdown(
        f"""
        <div class="nb-card">
          <p style="margin-top:0;">Centralized CSS variables in <code>frontend/styles/tokens.css</code> drive all surfaces, borders, hard shadows, and accessible contrast ratios across Light and Dark modes.</p>
          <div style="display:flex;gap:0.6rem;flex-wrap:wrap;">
            {badge_html("Canvas --nb-bg", tone="neutral")}
            {badge_html("Primary --nb-accent-yellow", tone="yellow")}
            {badge_html("Secondary --nb-accent-coral", tone="coral")}
            {badge_html("Status --nb-accent-mint", tone="mint")}
            {badge_html("Focus --nb-accent-cobalt", tone="cobalt")}
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
