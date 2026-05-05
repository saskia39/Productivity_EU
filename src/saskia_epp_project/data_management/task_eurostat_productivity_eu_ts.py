"""Tasks downloading and cleaning EU productivity time series (tipsna70)."""

from pathlib import Path

from saskia_epp_project.config import BLD, END_YEAR, EU27_GEOS, SRC, START_YEAR
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat


def task_clean_tipsna70_rlpr_hw_i15_eu_timeseries(
    script: Path = SRC / "data_management" / "task_eurostat_productivity_eu_ts.py",
    produces: Path = BLD / "data" / "tipsna70_rlpr_hw_i15_eu_2009_2024.pickle",
) -> None:
    """Download and clean tipsna70 (RLPR_HW, I15) for EU27 (2009-2024)."""
    filter_pars = {
        "freq": ["A"],
        "na_item": ["RLPR_HW"],
        "unit": ["I15"],
        "geo": EU27_GEOS,
        "startPeriod": START_YEAR,
        "endPeriod": END_YEAR,
    }

    raw_cache = BLD / "data" / "raw" / "tipsna70_rlpr_hw_i15_eu_wide.pickle"
    wide = download_eurostat("tipsna70", filter_pars=filter_pars, cache_path=raw_cache)

    long = clean_eurostat_wide_to_long(wide)
    long.to_pickle(produces)
