"""Research query builder form with quick-fill examples and depth control."""

from typing import Optional, Tuple
import streamlit as st

from components.common import render_section_header

EXAMPLE_QUERIES = [
    "Machine Learning Transformers",
    "Climate Change Solutions 2025",
    "Artificial Intelligence in Healthcare",
    "Quantum Computing Breakthroughs",
]


def _set_example_query(example: str) -> None:
    """Populate the query input before widget instantiation."""
    st.session_state["query_input"] = example


def render_research_form() -> Tuple[bool, str, int]:
    """Render the Neo-Brutalist query workbench and return (submitted, query, num_results)."""
    render_section_header(
        kicker="01 // QUERY BUILDER",
        title="Launch a Web Research Pipeline",
        right_badge="1–10 SOURCES",
        tone="yellow",
    )

    if "query_input" not in st.session_state:
        st.session_state["query_input"] = ""

    with st.container(border=True):
        query = st.text_input(
            "Research Topic or Question",
            key="query_input",
            placeholder="e.g., Quantum Computing Breakthroughs or Agentic AI Architectures",
            help="Enter a focused topic, question, or comparison to research across live web sources.",
        )

        st.markdown(
            '<span class="nb-section-kicker" style="margin-top:0.25rem;">QUICK-FILL TOPICS</span>',
            unsafe_allow_html=True,
        )
        chip_cols = st.columns(len(EXAMPLE_QUERIES))
        for idx, example in enumerate(EXAMPLE_QUERIES):
            with chip_cols[idx]:
                st.button(
                    example,
                    key=f"example_chip_{idx}",
                    type="secondary",
                    on_click=_set_example_query,
                    args=(example,),
                    use_container_width=True,
                )

        col_slider, col_submit = st.columns([2.2, 1.0], vertical_alignment="bottom")
        with col_slider:
            num_results = st.slider(
                "Number of search results to fetch",
                min_value=1,
                max_value=10,
                value=int(st.session_state.get("num_results_slider", 5)),
                key="num_results_slider",
                help="5–7 sources offer a balanced tradeoff between depth and speed.",
            )
        with col_submit:
            submitted = st.button(
                "Run Research →",
                key="run_research_btn",
                type="primary",
                use_container_width=True,
            )

    return submitted, query, int(num_results)
