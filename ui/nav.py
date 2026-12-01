from __future__ import annotations

from html import escape
from pathlib import Path

import streamlit as st

from i18n.catalog import t
from i18n.helpers import get_lang
from ui.components import minify_svg

ROOT = Path(__file__).resolve().parents[1]
VERSION_PATH = ROOT / "VERSION"

NAV_VIEWS = [
    "page_home",
    "page_upload",
    "page_overview",
    "page_schema",
    "page_quality",
    "page_distributions",
    "page_anomalies",
    "page_report",
]

_LOGO_SVG = (
    '<svg class="logo-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    '<ellipse cx="9" cy="6" rx="5" ry="2"/>'
    '<path d="M4 6v12c0 1.1 2.24 2 5 2s5-.9 5-2V6"/>'
    '<path d="M4 12c0 1.1 2.24 2 5 2s5-.9 5-2"/>'
    '<path d="M16 9l4 3-4 3"/>'
    '<path d="M20 12h-6"/>'
    '</svg>'
)


def _read_version() -> str:
    try:
        value = VERSION_PATH.read_text(encoding="utf-8").strip()
        return value or "0.0.0"
    except Exception:
        return "0.0.0"


def on_language_change() -> None:
    from core.analysis import has_inputs, run_analysis

    if has_inputs():
        try:
            run_analysis(get_lang())
        except Exception:
            pass


def render_topbar(version: str) -> str:
    lang = get_lang()
    keys = list(NAV_VIEWS)
    current = st.session_state.get("active_view", keys[0])
    if current not in keys:
        current = keys[0]
    with st.container(key="suite-topbar"):
        nav_col, language_col, brand_col = st.columns([6.7, 1.1, 2.2])
        with nav_col:
            view = st.segmented_control(
                t("nav_views", lang=lang),
                options=keys,
                format_func=lambda key: t(key, lang=lang),
                default=current,
                key="suite-nav",
                required=True,
                label_visibility="collapsed",
                width="stretch",
            )
        with language_col:
            st.segmented_control(
                t("lang_label", lang=lang),
                options=["fr", "en"],
                format_func=lambda value: value.upper(),
                key="lang",
                required=True,
                label_visibility="collapsed",
                on_change=on_language_change,
            )
        with brand_col:
            version_text = version if version.startswith("v") else f"v{version}"
            st.markdown(
                f'<div class="suite-product"><span class="suite-product-logo">{minify_svg(_LOGO_SVG)}</span>'
                f'<span class="suite-product-copy"><strong>{escape(t("brand_name", lang=lang))}</strong>'
                f'<small>{escape(version_text)}</small></span></div>',
                unsafe_allow_html=True,
            )
    st.session_state.active_view = view
    return view
