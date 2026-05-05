"""Tasks downloading and cleaning GDP per capita data for EU cross-section (2024)."""

from pathlib import Path

from saskia_epp_project.config import BLD, SRC
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat

YEAR = 2024


def task_clean_nama_10_pc_gdppc_pps_2024(
    script: Path = SRC / "data_management" / "task_eurostat_gdppc_2024.py",
    produces: Path = BLD / "data" / "nama_10_pc_gdppc_pps_2024.pickle",
) -> None:
    """Download and clean GDP per capita (PPS) for 2024."""
    filter_pars = {
        "freq": ["A"],
        "na_item": ["B1GQ"],
        "unit": ["CP_PPS_EU27_2020_HAB"],
        "startPeriod": YEAR,
        "endPeriod": YEAR,
    }

    raw_cache = BLD / "data" / "raw" / "nama_10_pc_gdppc_pps_wide_2024.pickle"
    wide = download_eurostat(
        "nama_10_pc", filter_pars=filter_pars, cache_path=raw_cache
    )

    long = clean_eurostat_wide_to_long(wide)
    long = long[long["time"] == YEAR].copy()

    long.to_pickle(produces)
