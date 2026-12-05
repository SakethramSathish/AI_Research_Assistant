"""Research report display with summary, insights, source cards, references, and PDF export."""

import base64
import json
import re
from typing import Any, Dict, List
import streamlit as st

from components.common import (
    badge_html,
    esc,
    render_callout,
    render_empty_state,
    render_section_header,
    render_stat_grid,
)


def _safe_url(url: object) -> str:
    """Allow only http/https links to prevent unsafe href schemes."""
    raw = str(url or "").strip()
    if raw.startswith("http://") or raw.startswith("https://"):
        return raw
    return ""


def _safe_filename(query: str, ext: str) -> str:
    """Create a filesystem-safe download filename."""
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", query.strip())[:36].strip("_") or "report"
    return f"research_{slug}.{ext}"


def render_report(report: Dict[str, Any]) -> None:
    """Render the complete research dossier stored in session state."""
    query = str(report.get("query", "Research Report"))
    data = report.get("data", {})
    timestamp = str(report.get("timestamp", ""))
    num_requested = int(report.get("num_results", 5))

    consolidated = data.get("consolidated") or "No consolidated summary available."
    bullets: List[str] = data.get("bullets") or []
    per_source: List[Dict[str, Any]] = data.get("per_source") or []
    references: List[Dict[str, Any]] = data.get("references") or []
    pdf_b64 = data.get("pdf_b64") or ""

    render_section_header(
        kicker=f"02 // RESEARCH DOSSIER • {timestamp}" if timestamp else "02 // RESEARCH DOSSIER",
        title=query,
        right_badge="COMPLETE",
        tone="mint",
    )

    render_stat_grid(
        [
            {"label": "Sources Analyzed", "value": len(per_source), "highlight": True},
            {"label": "Key Insights", "value": len(bullets), "highlight": False},
            {"label": "References", "value": len(references), "highlight": False},
            {"label": "Target Depth", "value": f"{num_requested} URLs", "highlight": False},
        ]
    )

    # Primary Export Bar
    exp_col1, exp_col2 = st.columns([1.2, 1.0])
    with exp_col1:
        if pdf_b64:
            try:
                pdf_bytes = base64.b64decode(pdf_b64)
                st.download_button(
                    "Download Research PDF Report",
                    data=pdf_bytes,
                    file_name=_safe_filename(query, "pdf"),
                    mime="application/pdf",
                    type="primary",
                    key=f"download_pdf_{report.get('id', 'active')}",
                    use_container_width=True,
                )
            except Exception as exc:
                render_callout("PDF Decode Error", f"Could not decode PDF bytes: {exc}", tone="error")
        else:
            render_callout("PDF Unavailable", "The backend response did not include a PDF payload.", tone="warning")

    with exp_col2:
        export_json = json.dumps(
            {
                "query": query,
                "consolidated": consolidated,
                "bullets": bullets,
                "per_source": per_source,
                "references": references,
            },
            indent=2,
        )
        st.download_button(
            "Export Structured JSON",
            data=export_json,
            file_name=_safe_filename(query, "json"),
            mime="application/json",
            type="secondary",
            key=f"download_json_{report.get('id', 'active')}",
            use_container_width=True,
        )

    tab_overview, tab_sources, tab_refs, tab_raw = st.tabs(
        [
            "Summary & Key Points",
            f"Per-Source Analysis ({len(per_source)})",
            f"References ({len(references)})",
            "Raw LLM Output",
        ]
    )

    with tab_overview:
        st.markdown(
            f"""
            <article class="nb-card nb-card--coral-shadow" aria-label="Consolidated Research Summary">
              <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;flex-wrap:wrap;margin-bottom:0.65rem;">
                {badge_html("CONSOLIDATED SYNTHESIS", tone="yellow")}
                <span class="nb-mono" style="font-size:0.78rem;opacity:0.75;">{len(consolidated.split())} WORDS</span>
              </div>
              <p style="font-size:1.05rem;line-height:1.65;margin:0;">{esc(consolidated)}</p>
            </article>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<span class="nb-section-kicker" style="margin-top:0.75rem;">EXTRACTED KEY INSIGHTS</span>', unsafe_allow_html=True)
        if bullets:
            items_html = []
            for idx, bullet in enumerate(bullets, 1):
                items_html.append(
                    f'<div class="nb-insight-item">'
                    f'<span class="nb-insight-index">{idx:02d}</span>'
                    f'<p class="nb-insight-text">{esc(bullet)}</p>'
                    f"</div>"
                )
            st.markdown(f'<div class="nb-insight-list">{"".join(items_html)}</div>', unsafe_allow_html=True)
        else:
            render_empty_state("No Key Points Extracted", "The LLM returned no bullet points for this query.", tag="EMPTY")

    with tab_sources:
        filter_text = st.text_input(
            "Filter Sources by Keyword",
            key=f"source_filter_{report.get('id', 'active')}",
            placeholder="Filter by title, summary, or domain...",
        ).strip().lower()

        filtered_sources = [
            s
            for s in per_source
            if not filter_text
            or filter_text in str(s.get("title") or "").lower()
            or filter_text in str(s.get("summary") or "").lower()
            or filter_text in str(s.get("url") or "").lower()
        ]

        if filtered_sources:
            for idx, source in enumerate(filtered_sources, 1):
                title = source.get("title") or source.get("url") or f"Source {idx}"
                summary = source.get("summary") or "No summary provided."
                url = _safe_url(source.get("url"))
                link_markup = (
                    f'<a class="nb-source-url" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(url)} ↗</a>'
                    if url
                    else '<span class="nb-mono" style="font-size:0.8rem;opacity:0.75;">No direct URL provided</span>'
                )
                st.markdown(
                    f"""
                    <article class="nb-source-card">
                      <div class="nb-source-header">
                        <h3 class="nb-source-title">{esc(title)}</h3>
                        {badge_html(f"SRC {idx:02d}", tone="cobalt")}
                      </div>
                      <p class="nb-source-summary">{esc(summary)}</p>
                      {link_markup}
                    </article>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            render_empty_state(
                "No Matching Sources",
                "No source summaries matched your filter criteria." if filter_text else "No per-source summaries were returned.",
                tag="SOURCES",
            )

    with tab_refs:
        if references:
            for idx, ref in enumerate(references, 1):
                url = _safe_url(ref.get("url"))
                label = ref.get("title") or url or f"Reference {idx}"
                link_html = (
                    f'<a class="nb-source-url" href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(url)} ↗</a>'
                    if url
                    else '<span class="nb-mono" style="font-size:0.8rem;">URL unavailable</span>'
                )
                st.markdown(
                    f"""
                    <div class="nb-card" style="padding:0.95rem 1.1rem;margin-bottom:0.7rem;">
                      <div style="display:flex;align-items:center;gap:0.6rem;flex-wrap:wrap;margin-bottom:0.3rem;">
                        {badge_html(f"REF {idx:02d}", tone="yellow")}
                        <strong style="font-family:var(--nb-font-display);font-size:1rem;">{esc(label)}</strong>
                      </div>
                      {link_html}
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            render_empty_state("No References", "No external references were included in this report.", tag="REFERENCES")

    with tab_raw:
        raw_text = data.get("llm_raw") or ""
        if raw_text:
            st.code(raw_text, language="json")
        else:
            render_empty_state("No Raw Payload", "The backend did not return raw LLM text for this run.", tag="RAW")
