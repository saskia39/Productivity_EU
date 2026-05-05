"""Plot functions for EU part-time vs usual weekly hours (2024)."""

import pandas as pd
import plotly.express as px
from plotly.graph_objs import Figure

PCT_TOTAL = 100


def plot_eu_pt_vs_usual_hours_2024(df: pd.DataFrame) -> Figure:
    """Scatter: part-time share vs usual weekly hours (EU, 2024).

    Args:
        df (pandas.DataFrame): Df of eu part-time and usual hours.
            Must contain: geo, pt_share, usual_hours, highlight.

    Returns:
        plotly.graph_objs.Figure: Scatter plot.
    """
    _require_columns(df, ["geo", "pt_share", "usual_hours", "highlight"], name="df")

    fig = px.scatter(
        df,
        x="pt_share",
        y="usual_hours",
        color="highlight",
        hover_name="geo",
        hover_data={
            "pt_share": ":.1f",
            "usual_hours": ":.1f",
            "highlight": False,
        },
        labels={
            "pt_share": "Part-time share (%)",
            "usual_hours": "Average usual weekly hours",
            "highlight": "",
        },
        title="Part-time work is associated with lower work hours",
        subtitle="(EU countries, 2024, age 20-64)",
    )
    fig.update_xaxes(range=[0, PCT_TOTAL])
    fig.update_traces(textposition="top center")
    fig.update_layout(legend_title_text="")
    return fig


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)
