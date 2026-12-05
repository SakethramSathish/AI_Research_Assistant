"""Streamlit entrypoint for the Neo-Brutalist AI Research Studio."""

from datetime import datetime
from pathlib import Path
import sys
import uuid

# Ensure frontend/ is importable regardless of launch working directory
_FRONTEND_DIR = str(Path(__file__).resolve().parent)
if _FRONTEND_DIR not in sys.path:
    sys.path.insert(0, _FRONTEND_DIR)

import streamlit as st

from components.common import render_callout, render_empty_state, render_loading_skeleton
from components.history_view import render_history_view
from components.layout import render_footer, render_masthead, render_navigation_and_theme_bar
from components.report_view import render_report
from components.research_form import render_research_form
from components.system_view import render_system_view
from client.api_client import ResearchAPIError, check_backend_health, run_research
from utils.theme import apply_theme_and_styles, init_theme_state, toggle_theme

st.set_page_config(
    page_title="AI Research Studio",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _init_session_state() -> None:
    if "active_view" not in st.session_state:
        st.session_state["active_view"] = "studio"
    if "current_result" not in st.session_state:
        st.session_state["current_result"] = None
    if "research_history" not in st.session_state:
        st.session_state["research_history"] = []
    if "backend_health" not in st.session_state:
        st.session_state["backend_health"] = check_backend_health()


def main() -> None:
    _init_session_state()
    current_theme = init_theme_state()
    apply_theme_and_styles(current_theme)

    health = st.session_state["backend_health"]
    history = st.session_state["research_history"]

    render_masthead(health)
    active_view = render_navigation_and_theme_bar(
        active_view=st.session_state["active_view"],
        current_theme=current_theme,
        history_count=len(history),
        on_toggle_theme=toggle_theme,
    )

    if active_view == "history":
        render_history_view()
    elif active_view == "system":
        render_system_view(health)
    else:
        submitted, query, num_results = render_research_form()

        if submitted:
            if not query.strip():
                render_callout(
                    "Query Required",
                    "Please enter a research topic or question before launching the pipeline.",
                    tone="warning",
                )
            else:
                skeleton_slot = st.empty()
                with skeleton_slot.container():
                    render_loading_skeleton()

                with st.status("Executing research pipeline...", expanded=True) as status_box:
                    st.write("Searching live web sources and extracting readable text...")
                    try:
                        data = run_research(query=query, num_results=num_results)
                        st.write("Synthesizing findings and compiling PDF report...")
                        entry = {
                            "id": uuid.uuid4().hex[:8],
                            "query": query.strip(),
                            "num_results": num_results,
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "data": data,
                        }
                        st.session_state["current_result"] = entry
                        st.session_state["research_history"].append(entry)
                        st.session_state["backend_health"] = check_backend_health()
                        status_box.update(label="Research dossier ready!", state="complete", expanded=False)
                        st.toast("Research pipeline completed.")
                    except ResearchAPIError as exc:
                        status_box.update(label="Research pipeline failed", state="error", expanded=True)
                        skeleton_slot.empty()
                        render_callout(
                            str(exc),
                            exc.detail or "Verify the backend server and API keys in System & API.",
                            tone="error",
                        )
                skeleton_slot.empty()

        active_result = st.session_state.get("current_result")
        if active_result:
            render_report(active_result)
        elif not submitted:
            render_empty_state(
                "Ready to Investigate",
                "Enter any topic above or click a quick-fill chip, select your source depth (1–10), and press Run Research to generate a structured summary and downloadable PDF.",
                tag="AWAITING QUERY",
            )

    render_footer()


if __name__ == "__main__":
    main()
