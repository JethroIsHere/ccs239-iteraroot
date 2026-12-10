"""Shared Editorial Telemetry design tokens, Plotly theme, and CSS injector."""

from __future__ import annotations

from pathlib import Path
import plotly.graph_objects as go
import streamlit as st

# Archival Paper & Ink Palette
PAPER_BG = "#F8F4EC"
PANEL_BG = "rgba(248, 244, 236, 0.84)"
INK = "#141A1E"
INK_MUTED = "rgba(20, 26, 30, 0.68)"
HAIRLINE = "rgba(20, 26, 30, 0.22)"

# Mathematical Curve & Method Tokens
CURVE_COLOR = "#087E8B"
AXIS_GUIDE = "#5C6770"

FIXED_POINT_LABEL = "03 // FIXED POINT"
FIXED_POINT_COLOR = "#C2590A"
FIXED_POINT_PREV = "rgba(194, 89, 10, 0.34)"
FIXED_POINT_SYMBOL = "circle"

NEWTON_LABEL = "04 // NEWTON–RAPHSON"
NEWTON_COLOR = "#4E3299"
NEWTON_NEXT_COLOR = "#D94E1F"
NEWTON_GUIDE = "rgba(78, 50, 153, 0.32)"
NEWTON_SYMBOL = "diamond"

_CSS_PATH = Path(__file__).resolve().parents[1] / "assets" / "styles.css"


def inject_styles() -> None:
    """Inject Editorial Telemetry CSS and layered aura/paper DOM overlays."""
    css_text = _CSS_PATH.read_text(encoding="utf-8") if _CSS_PATH.exists() else ""
    html = (
        f"<style>{css_text}</style>\n"
        '<div class="ir-aura-layer" aria-hidden="true">'
        '<div class="ir-aura-glow"></div>'
        '<div class="ir-aura-glass"></div>'
        "</div>\n"
        '<div class="ir-paper-layer" aria-hidden="true"></div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def apply_telemetry_layout(
    fig: go.Figure,
    *,
    title: str | None = None,
    xaxis_title: str | None = None,
    yaxis_title: str | None = None,
    height: int = 440,
) -> go.Figure:
    """Apply transparent paper styling and DM Mono / Epilogue typography to a Plotly figure."""
    layout_kwargs: dict = {
        "template": "plotly_white",
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": "rgba(0,0,0,0)",
        "font": {"family": "DM Mono, monospace", "color": INK, "size": 12},
        "hovermode": "closest",
        "height": height,
        "margin": {"l": 36, "r": 20, "t": 92, "b": 38},
        "legend": {
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0,
            "bgcolor": "rgba(248, 244, 236, 0.85)",
            "bordercolor": HAIRLINE,
            "borderwidth": 1,
            "font": {"family": "DM Mono, monospace", "size": 11, "color": INK},
        },
        "hoverlabel": {
            "bgcolor": PAPER_BG,
            "bordercolor": INK,
            "font": {"family": "DM Mono, monospace", "size": 11, "color": INK},
        },
    }
    if title is not None:
        layout_kwargs["title"] = {
            "text": title,
            "font": {"family": "Epilogue, sans-serif", "size": 15, "color": INK},
            "x": 0.0,
            "xanchor": "left",
            "y": 0.96,
            "yanchor": "top",
            "xref": "container",
            "yref": "container",
        }
    fig.update_layout(**layout_kwargs)

    axis_updates = {
        "gridcolor": "rgba(20, 26, 30, 0.12)",
        "linecolor": "rgba(20, 26, 30, 0.35)",
        "tickfont": {"family": "DM Mono, monospace", "size": 11, "color": INK},
        "title_font": {"family": "DM Mono, monospace", "size": 12, "color": INK},
        "zeroline": False,
    }
    fig.update_xaxes(**axis_updates, **({"title_text": xaxis_title} if xaxis_title else {}))
    fig.update_yaxes(**axis_updates, **({"title_text": yaxis_title} if yaxis_title else {}))
    return fig