from __future__ import annotations

import re
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def read_css() -> str:
    css_path = ASSETS / "styles.css"
    if not css_path.exists():
        return ""

    css = css_path.read_text(encoding="utf-8")
    suite_css_path = ASSETS / "suite.css"
    if suite_css_path.exists():
        css += "\n" + suite_css_path.read_text(encoding="utf-8")
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return " ".join(css.split())


def load_css() -> None:
    css = read_css()
    if css:
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
