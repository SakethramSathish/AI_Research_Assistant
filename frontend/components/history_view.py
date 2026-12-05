"""Session research history view with load, PDF download, and confirmation dialog."""

import base64
import streamlit as st

from components.common import badge_html, esc, render_empty_state, render_section_header
from components.report_view import _safe_filename


@st.dialog("Clear Session History?")
def _confirm_clear_history_dialog() -> None:
    """Modal confirmation dialog before discarding session research runs."""
    st.markdown(
        """
        <div class="nb-callout nb-callout--warning">
          <strong>This action cannot be undone.</strong>
          <span>All saved reports and generated PDF payloads in this browser session will be cleared.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_cancel, col_confirm = st.columns(2)
    with col_cancel:
        if st.button("Cancel", key="cancel_clear_history", type="secondary", use_container_width=True):
            st.rerun()
    with col_confirm:
        if st.button("Confirm Clear", key="confirm_clear_history", type="primary", use_container_width=True):
            st.session_state["research_history"] = []
            st.session_state["current_result"] = None
            st.toast("Session history cleared.")
            st.rerun()


def render_history_view() -> None:
    """Render saved research runs from the active user session."""
    history = st.session_state.get("research_history", [])
    render_section_header(
        kicker="SESSION ARCHIVE",
        title="Completed Research Runs",
        right_badge=f"{len(history)} SAVED",
        tone="coral" if history else "neutral",
    )

    if not history:
        render_empty_state(
            "No Research Runs Yet",
            "Run your first query in the Research Studio. Completed reports stay accessible here for quick review and PDF re-download.",
            tag="EMPTY ARCHIVE",
        )
        if st.button("Go to Research Studio →", key="empty_history_cta", type="primary"):
            st.session_state["active_view"] = "studio"
            st.rerun()
        return

    _, clear_col = st.columns([3, 1])
    with clear_col:
        if st.button("Clear All History", key="open_clear_dialog", type="secondary", use_container_width=True):
            _confirm_clear_history_dialog()

    for idx, entry in enumerate(reversed(history)):
        data = entry.get("data", {})
        sources_count = len(data.get("per_source") or [])
        bullets_count = len(data.get("bullets") or [])
        summary_preview = str(data.get("consolidated") or "")[:200]
        if len(str(data.get("consolidated") or "")) > 200:
            summary_preview += "..."

        with st.container(border=True):
            st.markdown(
                f"""
                <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:0.75rem;flex-wrap:wrap;margin-bottom:0.5rem;">
                  <div>
                    <span class="nb-mono" style="font-size:0.76rem;color:var(--nb-ink-muted);">{esc(entry.get("timestamp", ""))}</span>
                    <h3 style="margin:0.15rem 0 0;font-size:1.2rem;">{esc(entry.get("query", ""))}</h3>
                  </div>
                  <div style="display:flex;gap:0.4rem;flex-wrap:wrap;">
                    {badge_html(f"{sources_count} SOURCES", tone="mint")}
                    {badge_html(f"{bullets_count} INSIGHTS", tone="yellow")}
                  </div>
                </div>
                <p style="margin:0 0 0.75rem;color:var(--nb-ink-muted);line-height:1.5;">{esc(summary_preview)}</p>
                """,
                unsafe_allow_html=True,
            )
            btn_open, btn_pdf = st.columns([1, 1])
            with btn_open:
                if st.button(
                    "Open Full Report",
                    key=f"open_history_{entry.get('id', idx)}",
                    type="primary",
                    use_container_width=True,
                ):
                    st.session_state["current_result"] = entry
                    st.session_state["active_view"] = "studio"
                    st.rerun()
            with btn_pdf:
                pdf_b64 = data.get("pdf_b64")
                if pdf_b64:
                    st.download_button(
                        "Download PDF",
                        data=base64.b64decode(pdf_b64),
                        file_name=_safe_filename(entry.get("query", "report"), "pdf"),
                        mime="application/pdf",
                        key=f"history_pdf_{entry.get('id', idx)}",
                        type="secondary",
                        use_container_width=True,
                    )
