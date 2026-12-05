"""Top masthead, navigation controls, theme toggle, and footer components."""

from typing import Callable
import streamlit as st

from components.common import esc
from client.api_client import BackendHealth
from utils.theme import ThemeMode


def render_masthead(health: BackendHealth) -> None:
    """Render the Neo-Brutalist editorial masthead with live backend status."""
    status_dot = "nb-dot--live" if health.online else "nb-dot--offline"
    status_label = "API ONLINE" if health.online else "API OFFLINE"
    status_tone = "nb-badge--mint" if health.online else "nb-badge--coral"
    model_badge = (
        f'<span class="nb-badge nb-badge--yellow">{esc(health.model)}</span>'
        if health.online
        else '<span class="nb-badge">CHECK BACKEND :8000</span>'
    )

    st.markdown(
        f"""
        <header class="nb-masthead" role="banner">
          <div class="nb-brand-group">
            <div class="nb-logo-mark" aria-hidden="true">
              <svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#111111" stroke-width="2.5" stroke-linecap="square" stroke-linejoin="miter">
                <circle cx="10.5" cy="10.5" r="6.5"></circle>
                <line x1="15.5" y1="15.5" x2="21" y2="21"></line>
                <line x1="8" y1="10.5" x2="13" y2="10.5"></line>
                <line x1="10.5" y1="8" x2="10.5" y2="13"></line>
              </svg>
            </div>
            <div>
              <div class="nb-brand-eyebrow">
                <span>RESEARCH AUTOMATION WORKBENCH</span>
                <span>•</span>
                <span>FASTAPI + GEMINI</span>
              </div>
              <h1 class="nb-brand-title">AI RESEARCH STUDIO</h1>
              <p class="nb-brand-subtitle">
                Multi-source web discovery, structured LLM synthesis, and instant PDF dossiers.
              </p>
            </div>
          </div>
          <div class="nb-status-cluster" aria-label="System Status">
            <span class="nb-badge {status_tone}">
              <span class="nb-dot {status_dot}"></span>
              {status_label}
            </span>
            {model_badge}
          </div>
        </header>
        """,
        unsafe_allow_html=True,
    )


def render_navigation_and_theme_bar(
    active_view: str,
    current_theme: ThemeMode,
    history_count: int,
    on_toggle_theme: Callable[[], ThemeMode],
) -> str:
    """Render top navigation tabs and accessible Light/Dark theme toggle."""
    col_studio, col_history, col_system, col_spacer, col_theme = st.columns([1.4, 1.5, 1.3, 1.4, 1.3])

    with col_studio:
        if st.button(
            "Research Studio",
            key="nav_studio",
            type="primary" if active_view == "studio" else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_view"] = "studio"
            st.rerun()

    with col_history:
        history_label = f"Session History ({history_count})" if history_count else "Session History"
        if st.button(
            history_label,
            key="nav_history",
            type="primary" if active_view == "history" else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_view"] = "history"
            st.rerun()

    with col_system:
        if st.button(
            "System & API",
            key="nav_system",
            type="primary" if active_view == "system" else "secondary",
            use_container_width=True,
        ):
            st.session_state["active_view"] = "system"
            st.rerun()

    with col_theme:
        theme_label = "☀ Light Mode" if current_theme == "dark" else "☾ Dark Mode"
        theme_help = "Switch to Light theme" if current_theme == "dark" else "Switch to Dark theme"
        if st.button(
            theme_label,
            key="theme_toggle_btn",
            type="secondary",
            help=theme_help,
            use_container_width=True,
        ):
            on_toggle_theme()
            st.rerun()

    return st.session_state.get("active_view", "studio")


def render_footer() -> None:
    """Render editorial Neo-Brutalist footer."""
    st.markdown(
        """
        <footer class="nb-footer">
          <span>AI RESEARCH STUDIO // NEO-BRUTALIST EDITION</span>
          <span>BACKEND CONTRACT: POST /research • GET /health</span>
        </footer>
        """,
        unsafe_allow_html=True,
    )
