"""Functions for creating a Germany snapshot from the Eurostat baseline panel."""

import pandas as pd

PCT_TOTAL = 100
DEFAULT_SNAPSHOT_GEO = "DE"
DEFAULT_SNAPSHOT_YEAR = 2024


def create_country_year_snapshot(
    panel: pd.DataFrame,
    geo: str = DEFAULT_SNAPSHOT_GEO,
    year: int = DEFAULT_SNAPSHOT_YEAR,
    age: str = "Y20-64",
    sexes: list[str] | None = None,
) -> pd.DataFrame:
    """Create a wide snapshot for one country-year.

    Args:
        panel (pandas.DataFrame): Baseline panel created from Eurostat datasets.
        geo (str): Geo code for the country (e.g. "DE").
        year (int): Snapshot year (e.g. 2024).
        age (str): Age group code (e.g. "Y20-64").
        sexes (list[str] | None): Sex codes to include, e.g. ["T", "M", "F"].
            If None, defaults to ["T", "M", "F"].

    Returns:
        pandas.DataFrame: Snapshot (wide) with one row per sex and columns such as
            emp_rate_pop, unemp_pop, inactive_pop,
            pt_share, ft_share_of_emp, vol_pt_share_of_emp, inv_pt_share_of_emp.
    """
    if sexes is None:
        sexes = ["T", "M", "F"]

    _require_columns(
        panel,
        cols=["geo", "time", "sex", "age"],
        name="panel",
    )

    snap = panel[
        (panel["geo"] == geo)
        & (panel["time"] == year)
        & (panel["age"] == age)
        & (panel["sex"].isin(sexes))
    ].copy()

    key_cols = ["geo", "time", "age", "sex"]
    num_cols = [
        c
        for c in snap.columns
        if c not in key_cols and pd.api.types.is_numeric_dtype(snap[c])
    ]
    snap = snap.groupby(key_cols, as_index=False)[num_cols].mean()

    if snap.empty:
        msg = f"No snapshot data found for geo={geo}, year={year}, age={age}."
        raise ValueError(msg)

    snap = _ensure_labor_status_columns(snap)
    snap = _ensure_work_time_columns(snap)

    cols = [
        "geo",
        "time",
        "age",
        "sex",
        "emp_rate_pop",
        "unemp_pop",
        "inactive_pop",
        "pt_share",
        "ft_share_of_emp",
        "vol_pt_share_of_emp",
        "inv_pt_share_of_emp",
    ]
    cols = [c for c in cols if c in snap.columns]

    snap = snap[cols].sort_values("sex")
    return snap


def snapshot_labor_status_long(snapshot: pd.DataFrame) -> pd.DataFrame:
    """Convert a wide snapshot into long format for labor status plotting.

    Args:
        snapshot (pandas.DataFrame): Output of create_country_year_snapshot.

    Returns:
        pandas.DataFrame: Long table with columns: sex, status, share.
        status in {"employed", "unemployed", "inactive"} and share in percentage points.
    """
    _require_columns(
        snapshot,
        cols=["sex", "emp_rate_pop", "unemp_pop", "inactive_pop"],
        name="snapshot",
    )

    out = pd.DataFrame(
        {
            "sex": snapshot["sex"],
            "employed": snapshot["emp_rate_pop"],
            "unemployed": snapshot["unemp_pop"],
            "inactive": snapshot["inactive_pop"],
        },
    )
    out = out.melt(id_vars=["sex"], var_name="status", value_name="share")
    out = out.sort_values(["sex", "status"])
    return out


def snapshot_work_time_long(snapshot: pd.DataFrame) -> pd.DataFrame:
    """Convert a wide snapshot into long format for work-time composition plotting.

    Args:
        snapshot (pandas.DataFrame): Output of create_country_year_snapshot.

    Returns:
        pandas.DataFrame: Long table with columns: sex, category, share.
        category in {"full_time", "part_time_voluntary", "part_time_involuntary"}.
    """
    _require_columns(
        snapshot,
        cols=[
            "sex",
            "ft_share_of_emp",
            "vol_pt_share_of_emp",
            "inv_pt_share_of_emp",
        ],
        name="snapshot",
    )

    out = pd.DataFrame(
        {
            "sex": snapshot["sex"],
            "full_time": snapshot["ft_share_of_emp"],
            "part_time_voluntary": snapshot["vol_pt_share_of_emp"],
            "part_time_involuntary": snapshot["inv_pt_share_of_emp"],
        },
    )
    out = out.melt(id_vars=["sex"], var_name="category", value_name="share")
    out = out.sort_values(["sex", "category"])
    return out


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)


def _ensure_labor_status_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure emp/unemp/inactive shares exist (in % of population)."""
    df = df.copy()

    _require_columns(df, cols=["emp_rate_pop", "unemp_pop"], name="snapshot input")

    if "inactive_pop" not in df.columns:
        df["inactive_pop"] = PCT_TOTAL - df["emp_rate_pop"] - df["unemp_pop"]

    return df


def _ensure_work_time_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure full-time/voluntary PT/involuntary PT shares exist (in % of employed)."""
    df = df.copy()

    _require_columns(df, cols=["pt_share", "inv_within_pt"], name="snapshot input")

    if "inv_pt_share_of_emp" not in df.columns:
        df["inv_pt_share_of_emp"] = df["pt_share"] * df["inv_within_pt"] / PCT_TOTAL

    if "vol_pt_share_of_emp" not in df.columns:
        df["vol_pt_share_of_emp"] = df["pt_share"] - df["inv_pt_share_of_emp"]

    if "ft_share_of_emp" not in df.columns:
        df["ft_share_of_emp"] = PCT_TOTAL - df["pt_share"]

    return df
