"""Interactive Newton–Raphson tangent visualization.

Uses the existing SolveResult.history so the graphical steps
match the numerical iteration table exactly.
"""

import math
from typing import Callable

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from iteraroot.solvers import SolveResult


# Newton style agreed with Kurt (matches the Newton color in app.py).
CURVE_COLOR = "#087e8b"
AXIS_COLOR = "#8796a5"
NEWTON_COLOR = "#6b52ae"
NEXT_COLOR = "#d67b21"
GUIDE_COLOR = "#b3c7cd"


def _safe(function: Callable[[float], float], x: float) -> float | None:
    try:
        value = float(function(float(x)))
    except (ArithmeticError, ValueError, TypeError):
        return None
    return value if math.isfinite(value) else None


def _sub(n: int) -> str:
    return str(n).translate(str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉"))


def tangent_step(
    derivative: Callable[[float], float],
    result: SolveResult,
    n: int,
) -> dict:
    """Return the data for the tangent drawn at estimate x_n.

    next_x is read from result.history so labels match the table.
    It is None when the solver produced no update from x_n.
    """
    row = result.history[n]
    slope = _safe(derivative, row.x)
    has_update = n < result.iterations
    return {
        "n": n,
        "x": row.x,
        "fx": row.fx,
        "slope": slope,
        "next_x": result.history[n + 1].x if has_update else None,
        "zero_derivative": (
            not has_update and result.status == "zero_derivative"
        ),
    }


def make_newton_figure(
    f: Callable[[float], float],
    derivative: Callable[[float], float],
    result: SolveResult,
    step: int,
    left: float,
    right: float,
) -> go.Figure:
    """Create the tangent graph for the selected estimate."""

    selected = min(max(int(step), 0), len(result.history) - 1)
    data = tangent_step(derivative, result, selected)
    x_n, fx_n, slope, next_x = data["x"], data["fx"], data["slope"], data["next_x"]

    # Keep the plot range around the interval and the visible points.
    extent = [float(left), float(right), x_n]
    if next_x is not None:
        extent.append(next_x)
    lower, upper = min(extent), max(extent)
    padding = max((upper - lower) * 0.07, 0.1)
    lower -= padding
    upper += padding

    xs = np.linspace(lower, upper, 600)
    ys = [_safe(f, x) for x in xs]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="lines", name="y = f(x)",
        line=dict(color=CURVE_COLOR, width=3), connectgaps=False,
    ))
    fig.add_hline(y=0, line_color=AXIS_COLOR, line_dash="dot")

    # Tangent line: a segment around x_n and x_{n+1}.
    if slope is not None:
        if next_x is not None:
            a, b = sorted([x_n, next_x])
        else:
            a, b = x_n, x_n
        reach = max((b - a) * 0.35, (upper - lower) * 0.15)
        tx = [max(a - reach, lower), min(b + reach, upper)]
        ty = [fx_n + slope * (t - x_n) for t in tx]
        label = "Horizontal tangent" if data["zero_derivative"] else f"Tangent at x{_sub(selected)}"
        fig.add_trace(go.Scatter(
            x=tx, y=ty, mode="lines", name=label,
            line=dict(color=NEWTON_COLOR, width=3, dash="dash"),
        ))

    # Current point on the curve.
    fig.add_trace(go.Scatter(
        x=[x_n], y=[fx_n], mode="markers+text",
        name=f"(x{_sub(selected)}, f(x{_sub(selected)}))",
        text=[f"x{_sub(selected)} = {x_n:.10g}"], textposition="top center",
        marker=dict(color=NEWTON_COLOR, size=12, symbol="circle"),
    ))

    # Next estimate only when the solver produced an update.
    if next_x is not None:
        fig.add_trace(go.Scatter(
            x=[x_n, x_n], y=[0.0, fx_n], mode="lines", showlegend=False,
            line=dict(color=GUIDE_COLOR, width=2, dash="dot"),
        ))
        fig.add_trace(go.Scatter(
            x=[next_x], y=[0.0], mode="markers+text",
            name=f"Next estimate x{_sub(selected + 1)}",
            text=[f"x{_sub(selected + 1)} = {next_x:.10g}"], textposition="bottom center",
            marker=dict(color=NEXT_COLOR, size=13, symbol="diamond"),
        ))

    visible = [y for y in ys if y is not None] + [fx_n, 0.0]
    y_low, y_high = min(visible), max(visible)
    y_pad = max((y_high - y_low) * 0.1, 0.1)

    fig.update_layout(
        title=f"Newton–Raphson Tangent — Step {selected}",
        template="plotly_white",
        height=520,
        xaxis=dict(title="x", range=[lower, upper], zeroline=False),
        yaxis=dict(title="y", range=[y_low - y_pad, y_high + y_pad]),
        legend=dict(orientation="h"),
        margin=dict(l=30, r=20, t=60, b=30),
        hovermode="closest",
    )
    return fig


def render_newton(
    f: Callable[[float], float],
    derivative: Callable[[float], float],
    result: SolveResult,
    left: float,
    right: float,
    key: str = "newton_tangent",
    *,
    reset_step: bool = False,
) -> None:
    """Display the interactive Newton tangent plot in Streamlit."""

    if not result.history:
        st.warning("No valid initial estimate is available to visualize.")
        return

    maximum = len(result.history) - 1
    state_key = f"{key}_selected_step"
    if reset_step:
        st.session_state[state_key] = 0
    selected = min(max(int(st.session_state.get(state_key, 0)), 0), maximum)

    def select_step(step: int) -> None:
        st.session_state[state_key] = step

    previous_col, next_col = st.columns(2)
    with previous_col:
        st.button(
            "← Previous step", disabled=selected == 0,
            key=f"{key}_previous", on_click=select_step, args=(selected - 1,),
        )
    with next_col:
        st.button(
            "Next step →", disabled=selected >= maximum,
            key=f"{key}_next", on_click=select_step, args=(selected + 1,),
        )

    st.markdown(f"**Estimate {selected} of {maximum} · Completed updates: {result.iterations}**")

    data = tangent_step(derivative, result, selected)
    slope_text = f"{data['slope']:.10g}" if data["slope"] is not None else "undefined"

    if data["next_x"] is not None:
        st.write(
            f"**Step {selected + 1}:** tangent at "
            f"(x{_sub(selected)}, f(x{_sub(selected)})) = ({data['x']:.10g}, {data['fx']:.10g}), "
            f"slope f'(x{_sub(selected)}) = {slope_text}, "
            f"crosses the x-axis at x{_sub(selected + 1)} = {data['next_x']:.10f}"
        )
        st.latex(
            rf"x_{{{selected + 1}}} = x_{{{selected}}} - "
            rf"\frac{{f(x_{{{selected}}})}}{{f'(x_{{{selected}}})}} = "
            rf"{data['next_x']:.10g}"
        )
        st.caption("The next estimate is where the tangent line crosses the x-axis.")
    elif data["zero_derivative"]:
        st.error(
            f"At x{_sub(selected)} = {data['x']:.10g}, f'(x) = 0, so the tangent "
            f"y = {data['fx']:.10g} is horizontal and never crosses the x-axis. "
            f"{result.message}"
        )
    else:
        st.info(
            f"Final estimate x{_sub(selected)} = {data['x']:.10f}, "
            f"f(x) = {data['fx']:.3g}. {result.message}"
        )

    figure = make_newton_figure(
        f=f, derivative=derivative, result=result,
        step=selected, left=left, right=right,
    )
    st.plotly_chart(figure, width="stretch")
