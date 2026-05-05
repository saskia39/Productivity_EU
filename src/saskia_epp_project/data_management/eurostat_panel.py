"""Build merged Eurostat panels from cleaned long-format datasets."""

import pandas as pd

PCT_TOTAL = 100


def build_baseline_panel(
    lfsi_emp: pd.DataFrame,
    une_rt: pd.DataFrame,
    lfsa_eppga: pd.DataFrame,
    lfsa_eppgai: pd.DataFrame,
) -> pd.DataFrame:
    """Merge four datasets into baseline panel and compute snapshot variables.

    Args:
        lfsi_emp (pandas.DataFrame): Cleaned employment rate
            (% of population in long format).
        une_rt (pandas.DataFrame): Cleaned unemployment (both PC_POP and PC_ACT
            in long format).
        lfsa_eppga (pandas.DataFrame): Cleaned part-time share
            (% of total employment in long format).
        lfsa_eppgai (pandas.DataFrame): Cleaned involuntary part-time
            (% of total part-time in long format).

    Returns:
        pandas.DataFrame: Wide baseline panel with derived columns:
            inactive_pop, inv_pt_share_of_emp, vol_pt_share_of_emp, ft_share_of_emp.
    """
    keys = _panel_keys()

    emp = _prepare_employment(lfsi_emp, keys)
    une_pop, une_rate = _prepare_unemployment(une_rt, keys)
    pt = _prepare_part_time_share(lfsa_eppga, keys)
    inv = _prepare_involuntary_part_time(lfsa_eppgai, keys)

    panel = (
        emp.merge(une_pop, on=keys, how="outer")
        .merge(une_rate, on=keys, how="outer")
        .merge(pt, on=keys, how="outer")
        .merge(inv, on=keys, how="outer")
    )

    panel = _add_derived_columns(panel)
    return panel


def _panel_keys() -> list[str]:
    """Return the merge keys for the baseline panel."""
    return ["geo", "time", "sex", "age"]


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an error if required columns are missing."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)


def _prepare_employment(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Prepare employment rate (emp_rate_pop)."""
    _require_columns(df, [*keys, "value"], name="lfsi_emp")
    out = df.rename(columns={"value": "emp_rate_pop"})
    return out[[*keys, "emp_rate_pop"]]


def _prepare_unemployment(
    df: pd.DataFrame,
    keys: list[str],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Prepare unemployment as % of population and unemployment rate."""
    _require_columns(df, [*keys, "value", "unit"], name="une_rt")

    pop = df[df["unit"] == "PC_POP"].rename(columns={"value": "unemp_pop"})
    rate = df[df["unit"] == "PC_ACT"].rename(columns={"value": "unemp_rate_lf"})

    pop = pop[[*keys, "unemp_pop"]]
    rate = rate[[*keys, "unemp_rate_lf"]]

    return pop, rate


def _prepare_part_time_share(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Prepare part-time share (pt_share)."""
    _require_columns(df, [*keys, "value"], name="lfsa_eppga")
    out = df.rename(columns={"value": "pt_share"})
    return out[[*keys, "pt_share"]]


def _prepare_involuntary_part_time(df: pd.DataFrame, keys: list[str]) -> pd.DataFrame:
    """Prepare involuntary part-time within part-time (inv_within_pt)."""
    _require_columns(df, [*keys, "value"], name="lfsa_eppgai")
    out = df.rename(columns={"value": "inv_within_pt"})
    return out[[*keys, "inv_within_pt"]]


def _add_derived_columns(panel: pd.DataFrame) -> pd.DataFrame:
    """Add derived snapshot variables to the merged panel."""
    panel = panel.copy()

    panel["inactive_pop"] = PCT_TOTAL - panel["emp_rate_pop"] - panel["unemp_pop"]

    panel["inv_pt_share_of_emp"] = (
        panel["pt_share"] * panel["inv_within_pt"] / PCT_TOTAL
    )
    panel["vol_pt_share_of_emp"] = panel["pt_share"] - panel["inv_pt_share_of_emp"]
    panel["ft_share_of_emp"] = PCT_TOTAL - panel["pt_share"]

    return panel
