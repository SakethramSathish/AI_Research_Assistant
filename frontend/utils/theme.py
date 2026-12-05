"""Theme management, CSS injection, and browser localStorage/OS sync."""

from pathlib import Path
from typing import Literal
import streamlit as st
import streamlit.components.v1 as components

ThemeMode = Literal["light", "dark"]
_STYLES_DIR = Path(__file__).resolve().parent.parent / "styles"


def load_css_text() -> str:
    """Read and combine centralized design tokens and component styles."""
    tokens = (_STYLES_DIR / "tokens.css").read_text(encoding="utf-8")
    styles = (_STYLES_DIR / "neo_brutalism.css").read_text(encoding="utf-8")
    return f"{tokens}\n\n{styles}"


def init_theme_state() -> ThemeMode:
    """Initialize theme state from URL query parameter or safe default."""
    query_theme = st.query_params.get("theme")
    if "nb_theme" not in st.session_state:
        st.session_state["nb_theme"] = query_theme if query_theme in ("light", "dark") else "light"
    elif query_theme in ("light", "dark") and query_theme != st.session_state["nb_theme"]:
        st.session_state["nb_theme"] = query_theme
    return st.session_state["nb_theme"]


def toggle_theme() -> ThemeMode:
    """Toggle between light and dark theme and update query param."""
    current = init_theme_state()
    next_theme: ThemeMode = "dark" if current == "light" else "light"
    st.session_state["nb_theme"] = next_theme
    st.session_state["nb_theme_user_set"] = True
    st.query_params["theme"] = next_theme
    return next_theme


def apply_theme_and_styles(theme: ThemeMode) -> None:
    """Inject centralized Neo-Brutalist CSS and sync browser storage/OS preference."""
    css = load_css_text()
    # Explicitly mirror active theme tokens onto :root so SSR/initial paint matches immediately
    active_override = (
        """
        :root {
          --nb-bg: #141416;
          --nb-surface: #1E1E22;
          --nb-surface-alt: #28282E;
          --nb-surface-elevated: #232329;
          --nb-grid-dot: rgba(245, 240, 230, 0.08);
          --nb-ink: #F5F0E6;
          --nb-ink-muted: #B8B2A6;
          --nb-ink-inverse: #111111;
          --nb-border-color: #F5F0E6;
          --nb-shadow-color: #000000;
          --nb-accent-coral: #FF6B4A;
          --nb-accent-cobalt: #60A5FA;
          --nb-success-bg: #143622;
          --nb-success-ink: #86EFAC;
          --nb-warning-bg: #3D2B0B;
          --nb-warning-ink: #FDE68A;
          --nb-error-bg: #451414;
          --nb-error-ink: #FCA5A5;
          --nb-info-bg: #162B4D;
          --nb-info-ink: #93C5FD;
          --nb-shadow-sm: 3px 3px 0px #000000;
          --nb-shadow-md: 5px 5px 0px #000000;
          --nb-shadow-lg: 8px 8px 0px #000000;
          --nb-shadow-accent: 5px 5px 0px var(--nb-accent-yellow);
        }
        """
        if theme == "dark"
        else ""
    )

    st.markdown(f"<style>{css}\n{active_override}</style>", unsafe_allow_html=True)

    user_set = "true" if st.session_state.get("nb_theme_user_set") else "false"
    bridge_script = f"""
    <script>
    (function() {{
      try {{
        const parentWin = window.parent;
        const root = parentWin.document.documentElement;
        const params = new URLSearchParams(parentWin.location.search);
        const urlTheme = params.get("theme");
        const storedTheme = parentWin.localStorage.getItem("nb_theme");
        const osDark = parentWin.matchMedia && parentWin.matchMedia("(prefers-color-scheme: dark)").matches;
        const userSet = {user_set};

        let targetTheme = "{theme}";
        if (userSet) {{
          parentWin.localStorage.setItem("nb_theme", targetTheme);
        }} else if (!urlTheme) {{
          const preferred = storedTheme || (osDark ? "dark" : "light");
          root.setAttribute("data-nb-theme", preferred);
          if (preferred !== targetTheme && !parentWin.sessionStorage.getItem("nb_bootstrapped")) {{
            parentWin.sessionStorage.setItem("nb_bootstrapped", "1");
            params.set("theme", preferred);
            parentWin.location.search = params.toString();
            return;
          }}
          targetTheme = preferred;
        }} else {{
          parentWin.localStorage.setItem("nb_theme", urlTheme);
          targetTheme = urlTheme;
        }}

        root.setAttribute("data-nb-theme", targetTheme);
      }} catch (e) {{
        // Ignore cross-origin restrictions if embedded externally
      }}
    }})();
    </script>
    """
    components.html(bridge_script, height=0, width=0)
