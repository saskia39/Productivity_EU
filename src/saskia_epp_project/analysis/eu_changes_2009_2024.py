"""Functions to compute EU changes from START_YEAR to END_YEAR."""

import pandas as pd

from saskia_epp_project.config import BASELINE_AGE, END_YEAR, EU27_GEOS, START_YEAR

SEX_TOTAL = "T"
DEFAULT_OUTLIERS = ["LU", "NL"]


def build_eu_changes(
    panel: pd.DataFrame,
    prod_long: pd.DataFrame,
    gdppc_long: pd.DataFrame,
    hours_long: pd.DataFrame,
) -> pd.DataFrame:
    """Build EU changes between 2009 and 2024.

    Args:
        panel (pandas.DataFrame): Baseline panel with pt_share and inactive_pop.
        prod_long (pandas.DataFrame): tipsna70 long data with geo, time, value.
        gdppc_long (pandas.DataFrame): nama_10_pc long data with geo, time, value.
        hours_long (pandas.DataFrame): lfsa_ewhun2 long data with geo, time, value.

    Returns:
        pandas.DataFrame: One row per country with levels and changes:
            d_pt_share, d_inactive_pop, d_prod_hw_i15, d_gdppc_pps, d_usual_hours.
    """
    base = _extract_panel_vars(panel)

    pt_start = _take_year(
        base,
        START_YEAR,
        rename={"pt_share": "pt_start", "inactive_pop": "inactive_start"},
    )
    pt_end = _take_year(
        base,
        END_YEAR,
        rename={"pt_share": "pt_end", "inactive_pop": "inactive_end"},
    )

    prod = _extract_series(prod_long, value_name="prod_hw_i15")
    prod_start = _take_year(prod, START_YEAR, rename={"prod_hw_i15": "prod_start"})
    prod_end = _take_year(prod, END_YEAR, rename={"prod_hw_i15": "prod_end"})

    gdppc = _extract_series(gdppc_long, value_name="gdppc_pps")
    gdppc_start = _take_year(gdppc, START_YEAR, rename={"gdppc_pps": "gdppc_start"})
    gdppc_end = _take_year(gdppc, END_YEAR, rename={"gdppc_pps": "gdppc_end"})

    hrs = _extract_series(hours_long, value_name="usual_hours")
    hrs_start = _take_year(hrs, START_YEAR, rename={"usual_hours": "hours_start"})
    hrs_end = _take_year(hrs, END_YEAR, rename={"usual_hours": "hours_end"})

    out = (
        pt_start.merge(pt_end, on="geo", how="inner")
        .merge(prod_start, on="geo", how="left")
        .merge(prod_end, on="geo", how="left")
        .merge(gdppc_start, on="geo", how="left")
        .merge(gdppc_end, on="geo", how="left")
        .merge(hrs_start, on="geo", how="left")
        .merge(hrs_end, on="geo", how="left")
    )

    out["d_pt_share"] = out["pt_end"] - out["pt_start"]
    out["d_inactive_pop"] = out["inactive_end"] - out["inactive_start"]
    out["d_prod_hw_i15"] = out["prod_end"] - out["prod_start"]
    out["d_gdppc_pps"] = out["gdppc_end"] - out["gdppc_start"]
    out["d_usual_hours"] = out["hours_end"] - out["hours_start"]

    out["is_germany"] = out["geo"] == "DE"
    out["highlight"] = out["is_germany"].map({True: "Germany", False: "Other EU27"})
    return out


def _extract_panel_vars(panel: pd.DataFrame) -> pd.DataFrame:
    """Extract pt_share and inactive_pop for EU27, total sex, BASELINE_AGE."""
    _require_columns(panel, ["geo", "time", "sex", "age"], name="panel")

    df = panel[
        (panel["geo"].isin(EU27_GEOS))
        & (panel["sex"] == SEX_TOTAL)
        & (panel["age"] == BASELINE_AGE)
        & (panel["time"].isin([START_YEAR, END_YEAR]))
    ].copy()

    if df.empty:
        msg = "Panel extract is empty. Check availability for START_YEAR/END_YEAR."
        raise ValueError(msg)

    df = _collapse_duplicates_mean(df, key_cols=["geo", "time"])
    _require_columns(df, ["pt_share", "inactive_pop"], name="panel extract")
    return df[["geo", "time", "pt_share", "inactive_pop"]]


def _extract_series(long_df: pd.DataFrame, value_name: str) -> pd.DataFrame:
    """Standardize long series to columns geo, time, <value_name>."""
    _require_columns(long_df, ["geo", "time", "value"], name="long_df")

    df = long_df[long_df["geo"].isin(EU27_GEOS)].copy()
    df = df[df["time"].isin([START_YEAR, END_YEAR])].copy()

    df = _collapse_duplicates_mean(df, key_cols=["geo", "time"])
    df = df.rename(columns={"value": value_name})
    return df[["geo", "time", value_name]]


def _take_year(df: pd.DataFrame, year: int, rename: dict) -> pd.DataFrame:
    """Take one year from a (geo,time,...) dataset and rename columns."""
    out = df[df["time"] == year].copy()
    out = out.drop(columns=["time"])
    return out.rename(columns=rename)


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)


def _collapse_duplicates_mean(df: pd.DataFrame, key_cols: list[str]) -> pd.DataFrame:
    """Collapse duplicates by mean across numeric columns."""
    num_cols = [
        c
        for c in df.columns
        if c not in key_cols and pd.api.types.is_numeric_dtype(df[c])
    ]
    return df.groupby(key_cols, as_index=False)[num_cols].mean()
