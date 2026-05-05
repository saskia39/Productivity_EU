"""Build central analysis datasets directly from data-management outputs."""

import pandas as pd

from saskia_epp_project.config import (
    BASELINE_AGE,
    BASELINE_SEX,
    END_YEAR,
    EU27_GEOS,
    START_YEAR,
)

DE_GEO = "DE"
TOTAL_SEX = "T"


def build_de_master_ts(
    panel: pd.DataFrame,
    prod_de: pd.DataFrame,
) -> pd.DataFrame:
    """Build the Germany time-series dataset.

    Args:
        panel (pandas.DataFrame): Baseline panel from data management
            (panel_y20_64.pickle).
        prod_de (pandas.DataFrame): Germany productivity time series from data
            management (tipsna70_rlpr_hw_i15_de_2009_2024.pickle).

    Returns:
        pandas.DataFrame: Germany master dataset with one row per (time, sex).
    """
    _require_columns(panel, ["geo", "time", "sex", "age"], name="panel")
    _require_columns(prod_de, ["geo", "time", "value"], name="prod_de")

    base = panel.copy()
    base = base[base["geo"] == DE_GEO].copy()
    base = base[base["time"].between(START_YEAR, END_YEAR)].copy()
    base = base[base["age"] == BASELINE_AGE].copy()
    base = base[base["sex"].isin(BASELINE_SEX)].copy()

    if base.empty:
        msg = "Germany base panel is empty after filtering."
        raise ValueError(msg)

    base = _collapse_duplicates_mean(base, key_cols=["time", "sex"])
    base["geo"] = DE_GEO
    base["age"] = BASELINE_AGE

    prod = _prepare_long_series(
        prod_de,
        value_name="prod_hw_i15",
        key_cols=["time"],
        geos=[DE_GEO],
        start_year=START_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "na_item": ["RLPR_HW"],
            "unit": ["I15"],
        },
    )

    _validate_unique_keys(base, ["time", "sex"], name="Germany panel base")
    _validate_unique_keys(prod, ["time"], name="Germany productivity")

    out = base.merge(prod, on="time", how="left", validate="many_to_one")
    out = _add_country_flags(out)

    out["is_total"] = out["sex"] == TOTAL_SEX

    preferred_cols = [
        "geo",
        "time",
        "sex",
        "age",
        "is_total",
        "is_germany",
        "highlight",
        "pt_share",
        "inv_within_pt",
        "ft_share_of_emp",
        "vol_pt_share_of_emp",
        "inv_pt_share_of_emp",
        "emp_rate_pop",
        "unemp_pop",
        "unemp_rate_lf",
        "inactive_pop",
        "prod_hw_i15",
    ]
    out = _select_existing_columns(out, preferred_cols)
    out = out.sort_values(["time", "sex"]).reset_index(drop=True)

    return out


def build_eu_master_2024(
    panel: pd.DataFrame,
    prod_2024: pd.DataFrame,
    gdppc_2024: pd.DataFrame,
    hours_2024: pd.DataFrame,
) -> pd.DataFrame:
    """Build the EU27 cross-section dataset for 2024.

    Args:
        panel (pandas.DataFrame): Baseline panel from data management
            (panel_y20_64.pickle).
        prod_2024 (pandas.DataFrame): EU productivity data for 2024 from data
            management (tipsna70_rlpr_hw_i15_2024.pickle).
        gdppc_2024 (pandas.DataFrame): EU GDP per capita data for 2024 from data
            management (nama_10_pc_gdppc_pps_2024.pickle).
        hours_2024 (pandas.DataFrame): EU usual-hours data for 2024 from data
            management (lfsa_ewhun2_usual_hours_2024.pickle).

    Returns:
        pandas.DataFrame: EU27 2024 master dataset with one row per country.
    """
    _require_columns(panel, ["geo", "time", "sex", "age"], name="panel")

    base = panel.copy()
    base = base[base["geo"].isin(EU27_GEOS)].copy()
    base = base[base["time"] == END_YEAR].copy()
    base = base[base["sex"] == TOTAL_SEX].copy()
    base = base[base["age"] == BASELINE_AGE].copy()

    if base.empty:
        msg = "EU 2024 base panel is empty after filtering."
        raise ValueError(msg)

    base = _collapse_duplicates_mean(base, key_cols=["geo"])
    base["time"] = END_YEAR
    base["sex"] = TOTAL_SEX
    base["age"] = BASELINE_AGE

    prod = _prepare_long_series(
        prod_2024,
        value_name="prod_hw_i15",
        key_cols=["geo"],
        geos=EU27_GEOS,
        start_year=END_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "na_item": ["RLPR_HW"],
            "unit": ["I15"],
        },
    )

    gdppc = _prepare_long_series(
        gdppc_2024,
        value_name="gdppc_pps",
        key_cols=["geo"],
        geos=EU27_GEOS,
        start_year=END_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "na_item": ["B1GQ"],
            "unit": ["CP_PPS_EU27_2020_HAB"],
        },
    )

    hours = _prepare_long_series(
        hours_2024,
        value_name="usual_hours",
        key_cols=["geo"],
        geos=EU27_GEOS,
        start_year=END_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "sex": [TOTAL_SEX],
            "age": [BASELINE_AGE],
            "worktime": ["TOTAL"],
            "wstatus": ["EMP"],
            "nace_r2": ["TOTAL"],
        },
    )

    _validate_unique_keys(base, ["geo"], name="EU 2024 panel base")
    _validate_unique_keys(prod, ["geo"], name="EU 2024 productivity")
    _validate_unique_keys(gdppc, ["geo"], name="EU 2024 GDP per capita")
    _validate_unique_keys(hours, ["geo"], name="EU 2024 usual hours")

    out = base.merge(prod, on="geo", how="left", validate="one_to_one")
    out = out.merge(gdppc, on="geo", how="left", validate="one_to_one")
    out = out.merge(hours, on="geo", how="left", validate="one_to_one")
    out = _add_country_flags(out)

    preferred_cols = [
        "geo",
        "time",
        "sex",
        "age",
        "is_germany",
        "highlight",
        "pt_share",
        "inv_within_pt",
        "emp_rate_pop",
        "unemp_pop",
        "unemp_rate_lf",
        "inactive_pop",
        "prod_hw_i15",
        "gdppc_pps",
        "usual_hours",
    ]
    out = _select_existing_columns(out, preferred_cols)
    out = out.sort_values("pt_share", ascending=False).reset_index(drop=True)

    return out


def build_eu_panel_master(
    panel: pd.DataFrame,
    prod_eu: pd.DataFrame,
    gdppc_eu: pd.DataFrame,
    hours_eu: pd.DataFrame,
) -> pd.DataFrame:
    """Build the main EU27 country-year panel dataset.

    Args:
        panel (pandas.DataFrame): Baseline panel from data management
            (panel_y20_64.pickle).
        prod_eu (pandas.DataFrame): EU productivity time series from data
            management (tipsna70_rlpr_hw_i15_eu_2009_2024.pickle).
        gdppc_eu (pandas.DataFrame): EU GDP per capita time series from data
            management (nama_10_pc_gdppc_pps_eu_2009_2024.pickle).
        hours_eu (pandas.DataFrame): EU usual-hours time series from data
            management (lfsa_ewhun2_usual_hours_eu_2009_2024.pickle).

    Returns:
        pandas.DataFrame: EU27 panel with one row per (geo, time).
    """
    _require_columns(panel, ["geo", "time", "sex", "age"], name="panel")

    base = panel.copy()
    base = base[base["geo"].isin(EU27_GEOS)].copy()
    base = base[base["time"].between(START_YEAR, END_YEAR)].copy()
    base = base[base["sex"] == TOTAL_SEX].copy()
    base = base[base["age"] == BASELINE_AGE].copy()

    if base.empty:
        msg = "EU panel base is empty after filtering."
        raise ValueError(msg)

    base = _collapse_duplicates_mean(base, key_cols=["geo", "time"])
    base["sex"] = TOTAL_SEX
    base["age"] = BASELINE_AGE

    prod = _prepare_long_series(
        prod_eu,
        value_name="prod_hw_i15",
        key_cols=["geo", "time"],
        geos=EU27_GEOS,
        start_year=START_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "na_item": ["RLPR_HW"],
            "unit": ["I15"],
        },
    )

    gdppc = _prepare_long_series(
        gdppc_eu,
        value_name="gdppc_pps",
        key_cols=["geo", "time"],
        geos=EU27_GEOS,
        start_year=START_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "na_item": ["B1GQ"],
            "unit": ["CP_PPS_EU27_2020_HAB"],
        },
    )

    hours = _prepare_long_series(
        hours_eu,
        value_name="usual_hours",
        key_cols=["geo", "time"],
        geos=EU27_GEOS,
        start_year=START_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "sex": [TOTAL_SEX],
            "age": [BASELINE_AGE],
            "worktime": ["TOTAL"],
            "wstatus": ["EMP"],
            "nace_r2": ["TOTAL"],
        },
    )

    _validate_unique_keys(base, ["geo", "time"], name="EU panel base")
    _validate_unique_keys(prod, ["geo", "time"], name="EU productivity")
    _validate_unique_keys(gdppc, ["geo", "time"], name="EU GDP per capita")
    _validate_unique_keys(hours, ["geo", "time"], name="EU usual hours")

    out = base.merge(prod, on=["geo", "time"], how="left", validate="one_to_one")
    out = out.merge(gdppc, on=["geo", "time"], how="left", validate="one_to_one")
    out = out.merge(hours, on=["geo", "time"], how="left", validate="one_to_one")
    out = _add_country_flags(out)

    preferred_cols = [
        "geo",
        "time",
        "sex",
        "age",
        "is_germany",
        "highlight",
        "pt_share",
        "inv_within_pt",
        "ft_share_of_emp",
        "vol_pt_share_of_emp",
        "inv_pt_share_of_emp",
        "emp_rate_pop",
        "unemp_pop",
        "unemp_rate_lf",
        "inactive_pop",
        "prod_hw_i15",
        "gdppc_pps",
        "usual_hours",
    ]
    out = _select_existing_columns(out, preferred_cols)
    out = out.sort_values(["geo", "time"]).reset_index(drop=True)

    return out


def _prepare_long_series(
    df: pd.DataFrame,
    value_name: str,
    key_cols: list[str],
    geos: list[str],
    start_year: int,
    end_year: int,
    extra_filters: dict[str, list[str]] | None = None,
) -> pd.DataFrame:
    """Prepare a long-format macro series for merging into a master dataset."""
    _require_columns(df, ["geo", "time", "value"], name=value_name)

    out = df.copy()
    out = out[out["geo"].isin(geos)].copy()
    out = out[out["time"].between(start_year, end_year)].copy()

    if extra_filters:
        for col, allowed_values in extra_filters.items():
            if col in out.columns:
                out = out[out[col].isin(allowed_values)].copy()

    if out.empty:
        msg = f"{value_name} is empty after filtering."
        raise ValueError(msg)

    out = _collapse_duplicates_mean(out, key_cols=key_cols)
    out = out.rename(columns={"value": value_name})

    keep_cols = [*key_cols, value_name]
    out = out[keep_cols]

    return out


def _add_country_flags(df: pd.DataFrame) -> pd.DataFrame:
    """Add simple highlight variables used later in analysis and plotting."""
    out = df.copy()
    out["is_germany"] = out["geo"] == DE_GEO
    out["highlight"] = out["is_germany"].map(
        {
            True: "Germany",
            False: "Other EU27",
        }
    )
    return out


def _select_existing_columns(
    df: pd.DataFrame, preferred_cols: list[str]
) -> pd.DataFrame:
    """Keep only preferred columns that are actually present."""
    keep_cols = [col for col in preferred_cols if col in df.columns]
    return df[keep_cols].copy()


def _require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """Raise an informative error if required columns are missing."""
    missing = [col for col in cols if col not in df.columns]
    if missing:
        msg = f"{name} is missing columns: {missing}"
        raise ValueError(msg)


def _validate_unique_keys(df: pd.DataFrame, key_cols: list[str], name: str) -> None:
    """Raise an error if merge keys are not unique."""
    duplicated = df.duplicated(subset=key_cols, keep=False)
    if duplicated.any():
        examples = df.loc[duplicated, key_cols].drop_duplicates().head(10)
        msg = f"{name} has non-unique keys for {key_cols}. Examples:\n{examples}"
        raise ValueError(msg)


def _collapse_duplicates_mean(df: pd.DataFrame, key_cols: list[str]) -> pd.DataFrame:
    """Collapse duplicates by averaging numeric columns."""
    numeric_cols = [
        col
        for col in df.columns
        if col not in key_cols and pd.api.types.is_numeric_dtype(df[col])
    ]

    if not numeric_cols:
        msg = f"No numeric columns available to collapse for keys {key_cols}."
        raise ValueError(msg)

    out = df.groupby(key_cols, as_index=False)[numeric_cols].mean()
    return out
