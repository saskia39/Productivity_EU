"""Functions plotting results for German snapshot."""

import pandas as pd
import plotly.express as px
from plotly.graph_objs import Figure

PCT_TOTAL = 100

SEX_LABELS = {
    "T": "Total",
    "M": "Men",
    "F": "Women",
}
SEX_ORDER = ["Total", "Men", "Women"]

LABOR_STATUS_LABELS = {
    "employed": "Employed",
    "unemployed": "Unemployed",
    "inactive": "Inactive",
}
LABOR_STATUS_ORDER = ["Employed", "Unemployed", "Inactive"]

WORK_TIME_LABELS = {
    "full_time": "Full-time",
    "part_time_voluntary": "Voluntary<br>part-time",
    "part_time_involuntary": "Involuntary<br>part-time",
}
WORK_TIME_ORDER = ["Full-time", "Voluntary<br>part-time", "Involuntary<br>part-time"]


def plot_labor_status(snapshot_long: pd.DataFrame) -> Figure:
    """Plot the labor market composition (E/U/I) for the snapshot.

    Args:
        snapshot_long (pandas.DataFrame): Long-format table with columns
            'sex', 'status', 'share'. Shares are in percentage points.

    Returns:
        plotly.graph_objs.Figure: A stacked bar chart by sex.
    """
    _require_columns(
        snapshot_long,
        cols=["sex", "status", "share"],
        name="snapshot_long",
    )

    df = snapshot_long.copy()
    df["sex"] = df["sex"].map(SEX_LABELS).fillna(df["sex"])
    df["status"] = df["status"].map(LABOR_STATUS_LABELS).fillna(df["status"])

    fig = px.bar(
        df,
        x="sex",
        y="share",
        color="status",
        barmode="stack",
        category_orders={"sex": SEX_ORDER, "status": LABOR_STATUS_ORDER},
        labels={"sex": "Sex", "share": "Share (%)", "status": ""},
        title="Germany's labor market status is less<br>gendered (2024, age 20-64)",
    )
    fig.update_yaxes(range=[0, PCT_TOTAL])
    fig.update_xaxes(title_text="")
    fig.update_layout(legend_title_text="")
    return fig


def plot_work_time_composition(snapshot_long: pd.DataFrame) -> Figure:
    """Plot the work-time composition (FT / PT voluntary / PT involuntary).

    Args:
        snapshot_long (pandas.DataFrame): Long-format table with columns
            'sex', 'category', 'share'. Shares are in percentage points.

    Returns:
        plotly.graph_objs.Figure: A stacked bar chart by sex.
    """
    _require_columns(
        snapshot_long, cols=["sex", "category", "share"], name="snapshot_long"
    )

    df = snapshot_long.copy()
    df["sex"] = df["sex"].map(SEX_LABELS).fillna(df["sex"])
    df["category"] = df["category"].map(WORK_TIME_LABELS).fillna(df["category"])

    fig = px.bar(
        df,
        x="sex",
        y="share",
        color="category",
        barmode="stack",
        category_orders={"sex": SEX_ORDER, "category": WORK_TIME_ORDER},
        labels={"sex": "Sex", "share": "Share (%)", "category": ""},
        title="Germany's part-time employment is gendered<br>and "
        "mostly voluntary (2024, age 20-64)",
    )
    fig.update_yaxes(range=[0, PCT_TOTAL])
    fig.update_xaxes(title_text="")
    fig.update_layout(legend_title_text="")
    return fig


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)
