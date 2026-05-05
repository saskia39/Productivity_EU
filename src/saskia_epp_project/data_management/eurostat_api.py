"""Download Eurostat datasets via the eurostat Python package."""

from pathlib import Path

import eurostat
import pandas as pd


def download_eurostat(code: str, filter_pars: dict, cache_path: Path) -> pd.DataFrame:
    """Download a Eurostat dataset and cache it as a pickle in bld/.

    Args:
        code: Eurostat dataset code (e.g., 'lfsa_eppga').
        filter_pars: Dictionary of filters (keys are Eurostat dimension names,
            plus startPeriod or endPeriod).
        cache_path: Where to store the cached pickle.

    Returns:
        DataFrame in wide format (years as columns).
    """
    if not isinstance(code, str) or code.strip() == "":
        msg = "code must be a non-empty string."
        raise TypeError(msg)

    if not isinstance(filter_pars, dict):
        msg = "filter_pars must be a dictionary."
        raise TypeError(msg)

    cache_path.parent.mkdir(parents=True, exist_ok=True)

    if cache_path.exists():
        return pd.read_pickle(cache_path)

    df = eurostat.get_data_df(code, flags=False, filter_pars=filter_pars, verbose=True)

    if df is None:
        msg = f"Eurostat returned None (code={code})."
        raise ValueError(msg)

    if df.empty:
        msg = f"Eurostat returned empty data (code={code})."
        raise ValueError(msg)

    df.to_pickle(cache_path)
    return df
