"""Plot functions for EU 2024 panel figure."""

import pandas as pd
import plotly.graph_objects as go
from plotly.graph_objs import Figure
from plotly.subplots import make_subplots

PCT_TOTAL = 100
GERMANY_CODE = "DE"

OTHER_COLOR = "#636efa"
GERMANY_COLOR = "#ef553b"


def plot_eu_2024_panel(df: pd.DataFrame) -> Figure:
    """Create a 2x2 panel of EU27 2024 part-time correlations.

    Panels:
        1. Part-time share vs usual weekly hours
        2. Part-time share vs labor productivity per hour
        3. Part-time share vs GDP per capita
        4. Part-time share vs inactivity

    Args:
        df (pandas.DataFrame): EU 2024 master dataset.
            Must contain:
            geo, pt_share, usual_hours, prod_hw_i15, gdppc_pps, inactive_pop

    Returns:
        plotly.graph_objs.Figure: A 2x2 subplot figure.
    """
    _require_columns(
        df,
        [
            "geo",
            "pt_share",
            "usual_hours",
            "prod_hw_i15",
            "gdppc_pps",
            "inactive_pop",
        ],
        name="df",
    )

    fig = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=(
            "Usual weekly hours",
            "Labor productivity per hour (2015=100)",
            "GDP per capita (PPS)",
            "Inactivity (% of population)",
        ),
        horizontal_spacing=0.10,
        vertical_spacing=0.14,
    )

    _add_scatter_panel(
        fig=fig,
        df=df,
        y_col="usual_hours",
        row=1,
        col=1,
    )
    _add_scatter_panel(
        fig=fig,
        df=df,
        y_col="prod_hw_i15",
        row=1,
        col=2,
    )
    _add_scatter_panel(
        fig=fig,
        df=df,
        y_col="gdppc_pps",
        row=2,
        col=1,
    )
    _add_scatter_panel(
        fig=fig,
        df=df,
        y_col="inactive_pop",
        row=2,
        col=2,
    )

    for r in [1, 2]:
        for c in [1, 2]:
            fig.update_xaxes(range=[0, PCT_TOTAL], row=r, col=c)

    fig.update_xaxes(title_text="Part-time share (%)", row=2, col=1)
    fig.update_xaxes(title_text="Part-time share (%)", row=2, col=2)

    for r in [1, 2]:
        for c in [1, 2]:
            fig.update_yaxes(title_text="", row=r, col=c)

    fig.update_layout(
        title="Part-time share and economic outcomes",
        showlegend=False,
        margin={"t": 90, "l": 60, "r": 30, "b": 60},
    )

    return fig


def _add_scatter_panel(
    fig: Figure,
    df: pd.DataFrame,
    y_col: str,
    row: int,
    col: int,
) -> None:
    """Add one scatter panel with Germany highlighted."""
    germany = df.loc[df["geo"] == GERMANY_CODE].copy()
    others = df.loc[df["geo"] != GERMANY_CODE].copy()

    fig.add_trace(
        go.Scatter(
            x=others["pt_share"],
            y=others[y_col],
            mode="markers",
            showlegend=False,
            marker={
                "size": 8,
                "color": OTHER_COLOR,
                "opacity": 1,
            },
            customdata=others[["geo"]],
            hoverinfo="skip",
        ),
        row=row,
        col=col,
    )

    fig.add_trace(
        go.Scatter(
            x=germany["pt_share"],
            y=germany[y_col],
            mode="markers+text",
            text=["DE"] * len(germany),
            textposition="bottom center",
            textfont={"size": 11},
            showlegend=False,
            marker={
                "size": 10,
                "color": GERMANY_COLOR,
                "opacity": 1,
            },
            customdata=germany[["geo"]],
            hoverinfo="skip",
        ),
        row=row,
        col=col,
    )


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)
