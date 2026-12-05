"""Shared Neo-Brutalist UI primitives (cards, badges, callouts, skeletons, empty states)."""

import html
from typing import Dict, List, Optional
import streamlit as st


def esc(value: object) -> str:
    """Safely HTML-escape arbitrary text."""
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def badge_html(label: str, tone: str = "neutral") -> str:
    """Build HTML for a Neo-Brutalist pill/tag badge."""
    tone_class = {
        "yellow": "nb-badge--yellow",
        "coral": "nb-badge--coral",
        "mint": "nb-badge--mint",
        "cobalt": "nb-badge--cobalt",
        "neutral": "",
    }.get(tone, "")
    return f'<span class="nb-badge {tone_class}">{esc(label)}</span>'


def render_section_header(kicker: str, title: str, right_badge: Optional[str] = None, tone: str = "yellow") -> None:
    """Render an editorial Neo-Brutalist section header with optional badge."""
    badge_markup = badge_html(right_badge, tone=tone) if right_badge else ""
    st.markdown(
        f"""
        <div class="nb-section-header">
          <div>
            <span class="nb-section-kicker">{esc(kicker)}</span>
            <h2 class="nb-section-title">{esc(title)}</h2>
          </div>
          {badge_markup}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_callout(title: str, body: str, tone: str = "info") -> None:
    """Render a Neo-Brutalist status callout box."""
    tone_class = f"nb-callout--{tone}" if tone in ("info", "success", "warning", "error") else "nb-callout--info"
    st.markdown(
        f"""
        <div class="nb-callout {tone_class}" role="status">
          <strong style="display:block;font-family:var(--nb-font-display);margin-bottom:0.2rem;">{esc(title)}</strong>
          <span>{esc(body)}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(title: str, body: str, tag: str = "READY") -> None:
    """Render an outlined dashed empty state panel."""
    st.markdown(
        f"""
        <div class="nb-empty-state">
          {badge_html(tag, tone="yellow")}
          <h3 class="nb-empty-title">{esc(title)}</h3>
          <p class="nb-empty-body">{esc(body)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_grid(stats: List[Dict[str, object]]) -> None:
    """Render a responsive 4-column metric grid."""
    tiles = []
    for item in stats:
        cls = "nb-stat-tile nb-stat-tile--highlight" if item.get("highlight") else "nb-stat-tile"
        tiles.append(
            f'<div class="{cls}">'
            f'<span class="nb-stat-label">{esc(item.get("label", ""))}</span>'
            f'<span class="nb-stat-value">{esc(item.get("value", ""))}</span>'
            f"</div>"
        )
    st.markdown(f'<div class="nb-stat-grid">{"".join(tiles)}</div>', unsafe_allow_html=True)


def render_loading_skeleton() -> None:
    """Render Neo-Brutalist loading skeleton placeholders during pipeline execution."""
    st.markdown(
        """
        <div class="nb-card" aria-busy="true" aria-label="Loading research results">
          <div class="nb-skeleton nb-skeleton-line" style="width:32%;height:20px;margin-bottom:1rem;"></div>
          <div class="nb-skeleton nb-skeleton-line" style="width:96%;"></div>
          <div class="nb-skeleton nb-skeleton-line" style="width:88%;"></div>
          <div class="nb-skeleton nb-skeleton-line" style="width:74%;margin-bottom:0;"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
