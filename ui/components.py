from __future__ import annotations

import json
from html import escape
from typing import Any

import streamlit as st

from i18n.catalog import t
from i18n.helpers import get_lang
from models.schemas import Finding
from ui.icons import icon

CATEGORY_ICONS = {
    "schema": "schema",
    "volume": "database",
    "nulls": "quality",
    "distribution": "distribution",
    "outliers": "anomaly",
    "duplicates": "warning",
    "quality": "check",
    "business_rule": "warning",
}

SEVERITY_LABELS = {
    "fr": {
        "critical": "Critique",
        "high": "Élevé",
        "medium": "Moyen",
        "low": "Faible",
        "info": "Info",
    },
    "en": {
        "critical": "Critical",
        "high": "High",
        "medium": "Medium",
        "low": "Low",
        "info": "Info",
    },
}


def _html(html: str) -> None:
    if hasattr(st, "html"):
        st.html(html)
    else:
        st.markdown(html, unsafe_allow_html=True)


def html_block(html: str) -> None:
    _html(html)


def minify_svg(svg: str) -> str:
    return " ".join(svg.split())


def _severity_label(severity: str, lang: str) -> str:
    return SEVERITY_LABELS.get(lang, SEVERITY_LABELS["fr"]).get(severity, severity)


def _format_metric_value(value: Any) -> str:
    if hasattr(value, "item"):
        try:
            value = value.item()
        except Exception:
            pass

    if value is None:
        return "n/a"

    if isinstance(value, bool):
        return "true" if value else "false"

    if isinstance(value, int):
        return f"{value:,}"

    if isinstance(value, float):
        if value != value:
            return "n/a"
        if float(value).is_integer():
            return f"{int(value):,}"
        return f"{value:,.4f}".rstrip("0").rstrip(".")

    if isinstance(value, (list, tuple, set)):
        return ", ".join(_format_metric_value(item) for item in value)

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, default=str)

    return str(value)


def _metrics_details(metrics: dict, lang: str) -> str:
    if not metrics:
        return ""

    rows = []
    for key, value in metrics.items():
        rows.append(
            "".join([
                "<tr>",
                f"<th>{escape(str(key))}</th>",
                f"<td>{escape(_format_metric_value(value))}</td>",
                "</tr>",
            ])
        )

    return "".join([
        '<details class="dds-details">',
        f'<summary>{escape(t("doc_metrics", lang=lang))}</summary>',
        '<table class="dds-mini-table"><tbody>',
        "".join(rows),
        "</tbody></table>",
        "</details>",
    ])


def _evidence_details(evidence: dict, lang: str) -> str:
    if not evidence:
        return ""

    try:
        payload = json.dumps(evidence, ensure_ascii=False, indent=2, default=str)
    except Exception:
        payload = str(evidence)

    if len(payload) > 4000:
        payload = payload[:4000] + "..."

    return "".join([
        '<details class="dds-details">',
        f'<summary>{escape(t("doc_evidence", lang=lang))}</summary>',
        f'<pre class="dds-pre">{escape(payload)}</pre>',
        "</details>",
    ])


def page_header(title: str, subtitle: str) -> None:
    _html(
        "".join([
            '<div class="pg-h">',
            f"<h1>{escape(title)}</h1>",
            f"<p>{escape(subtitle)}</p>",
            "</div>",
        ])
    )


def section(title: str, icon_name: str | None = None) -> None:
    icon_html = icon(icon_name, size=18) if icon_name else ""
    _html(
        "".join([
            '<div class="sec-h">',
            icon_html,
            f"<span>{escape(title)}</span>",
            "</div>",
        ])
    )


def kpi_card(label: str, value: str, helper: str = "", tone: str = "neutral") -> str:
    return "".join([
        f'<div class="kvcell tone-{escape(tone)}">',
        f'<div class="k">{escape(label)}</div>',
        f'<div class="v">{escape(value)}</div>',
        f'<div class="note">{escape(helper)}</div>',
        "</div>",
    ])


def kpi_grid(items: list[dict]) -> None:
    cards = "".join(
        kpi_card(
            label=str(item.get("label", "")),
            value=str(item.get("value", "")),
            helper=str(item.get("helper", "")),
            tone=str(item.get("tone", "neutral")),
        )
        for item in items
    )

    _html(f'<div class="kvgrid">{cards}</div>')


def finding_card(finding: Finding) -> None:
    lang = get_lang()
    icon_name = CATEGORY_ICONS.get(finding.category, "info")
    severity_label = _severity_label(finding.severity, lang)
    category_label = t(f"cat_{finding.category}", lang=lang)

    chips = []

    if finding.columns:
        for column in finding.columns:
            chips.append(f'<span class="dds-chip">{escape(str(column))}</span>')

    chips.append(f'<span class="dds-chip dds-chip-category">{escape(category_label)}</span>')

    parts = [
        f'<div class="dds-finding severity-{escape(finding.severity)}">',
        '<header class="dds-finding-header">',
        '<div class="dds-finding-title">',
        icon(icon_name, size=18),
        f'<h3 class="dds-finding-heading">{escape(finding.title)}</h3>',
        "</div>",
        f'<span class="dds-badge badge-{escape(finding.severity)}">{escape(severity_label)}</span>',
        "</header>",
        f'<p class="dds-finding-narrative">{escape(finding.narrative)}</p>',
        '<div class="dds-finding-meta">',
        "".join(chips),
        "</div>",
    ]

    if finding.recommendation:
        parts.append(
            "".join([
                '<div class="dds-recommendation">',
                f'<span class="dds-recommendation-label">{escape(t("card_recommendation", lang=lang))}</span>',
                f"<span>{escape(finding.recommendation)}</span>",
                "</div>",
            ])
        )

    parts.append(_metrics_details(finding.metrics or {}, lang))
    parts.append(_evidence_details(finding.evidence or {}, lang))
    parts.append("</div>")

    _html("".join(parts))


_WARN_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
    'stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M12 3l9 16H3z"/><path d="M12 10v4"/><path d="M12 17l.01 0"/></svg>'
)

_OK_SVG = (
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
    'stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M5 12l4 4 10-10"/></svg>'
)


def card(inner_html: str) -> None:
    _html(f'<div class="card">{inner_html}</div>')


def warn_box(text: str) -> None:
    _html(f'<div class="warnbox">{_WARN_SVG}<span>{escape(str(text))}</span></div>')


def ok_box(text: str) -> None:
    _html(f'<div class="okbox">{_OK_SVG}<span>{escape(str(text))}</span></div>')


def info_box(text: str) -> None:
    _html(f'<div class="infobox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/></svg><span>{escape(str(text))}</span></div>')


def err_box(text: str) -> None:
    _html(f'<div class="errbox"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m15 9-6 6"/><path d="m9 9 6 6"/></svg><span>{escape(str(text))}</span></div>')


def empty_state(title: str, message: str, icon_name: str = "upload") -> None:
    _html(
        "".join([
            '<div class="dds-empty">',
            '<div class="dds-empty-art">',
            icon(icon_name, 42),
            "</div>",
            f"<h3>{escape(title)}</h3>",
            f"<p>{escape(message)}</p>",
            "</div>",
        ])
    )


def require_analysis() -> dict:
    if "analysis" not in st.session_state:
        lang = get_lang()
        warn_box(t("home_no_analysis_msg", lang=lang))
        st.stop()

    return st.session_state["analysis"]
