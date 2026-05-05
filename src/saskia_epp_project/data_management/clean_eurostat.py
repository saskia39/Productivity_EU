"""Functions for cleaning Eurostat datasets."""

import numpy as np
import pandas as pd

YEAR_LENGTH = 4


def clean_eurostat_wide_to_long(df: pd.DataFrame) -> pd.DataFrame:
    """Clean a Eurostat dataset downloaded in wide format.

    Args:
        df (pandas.DataFrame): Eurostat data in wide format.
            The input is expected to have years as columns.

    Returns:
        pandas.DataFrame: Cleaned data in long format with columns:
            geo, time, value, plus any remaining id columns.
    """
    df = _rename_geo_column(df)
    out = _wide_to_long(df)
    return out


def _rename_geo_column(df: pd.DataFrame) -> pd.DataFrame:
    """Rename geo column to 'geo' if Eurostat uses a different name."""
    if "geo" in df.columns:
        return df

    candidates = [i for i in df.columns if "geo" in str(i).lower()]
    if candidates:
        return df.rename(columns={candidates[0]: "geo"})

    return df


def _wide_to_long(df: pd.DataFrame) -> pd.DataFrame:
    """Convert Eurostat wide format to tidy long format."""
    year_cols = _get_year_columns(df)
    id_cols = [i for i in df.columns if i not in year_cols]

    out = df.melt(
        id_vars=id_cols,
        value_vars=year_cols,
        var_name="time",
        value_name="value",
    )
    out["time"] = out["time"].astype(int)
    out["value"] = out["value"].replace({":": np.nan, "": np.nan})
    out["value"] = pd.to_numeric(out["value"], errors="coerce")
    out = out.dropna(subset=["value"])

    return out


def _get_year_columns(df: pd.DataFrame) -> list:
    """Return columns that look like years ('YYYY')."""
    year_cols = []
    for i in df.columns:
        s = str(i).strip()
        if s.isdigit() and len(s) == YEAR_LENGTH:
            year_cols.append(i)
    return year_cols
