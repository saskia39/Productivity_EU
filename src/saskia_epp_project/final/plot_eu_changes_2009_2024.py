"""Plot functions for EU changes (2009-2024)."""

import pandas as pd
import plotly.express as px
from plotly.graph_objs import Figure


def plot_dpt_vs_dprod(df: pd.DataFrame) -> Figure:
    """Scatter: Change in part-time share vs change in productivity (2009-2024)."""
    _require_columns(df, ["geo", "d_pt_share", "d_prod_hw_i15", "highlight"], name="df")

    fig = px.scatter(
        df,
        x="d_pt_share",
        y="d_prod_hw_i15",
        color="highlight",
        labels={
            "d_pt_share": "Change in part-time share (%)",
            "d_prod_hw_i15": "Change in labor productivity<br>per hour (2015=100)",
            "highlight": "",
        },
        title="EU countries with rising part-time share do not<br>systematically"
        "show lower productivity growth",
    )
    fig.update_layout(legend_title_text="")
    return fig


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)
