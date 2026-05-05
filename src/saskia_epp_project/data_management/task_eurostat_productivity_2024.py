"""Tasks downloading and cleaning productivity data for the EU cross-section (2024)."""

from pathlib import Path

from saskia_epp_project.config import BLD, SRC
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat

YEAR = 2024


def task_clean_tipsna70_rlpr_hw_i15_2024(
    script: Path = SRC / "data_management" / "task_eurostat_productivity_2024.py",
    produces: Path = BLD / "data" / "tipsna70_rlpr_hw_i15_2024.pickle",
) -> None:
    """Download and clean productivity per hours for year 2024."""
    filter_pars = {
        "freq": ["A"],
        "na_item": ["RLPR_HW"],
        "unit": ["I15"],
        "startPeriod": 2024,
        "endPeriod": 2024,
    }

    raw_cache = BLD / "data" / "raw" / "tipsna70_rlpr_hw_i15_wide_2024.pickle"
    wide = download_eurostat("tipsna70", filter_pars=filter_pars, cache_path=raw_cache)

    long = clean_eurostat_wide_to_long(wide)
    long = long[long["time"] == YEAR].copy()
    long.to_pickle(produces)
