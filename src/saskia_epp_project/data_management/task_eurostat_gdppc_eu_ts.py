"""Tasks downloading and cleaning EU GDP per capita time series (nama_10_pc)."""

from pathlib import Path

from saskia_epp_project.config import BLD, END_YEAR, EU27_GEOS, SRC, START_YEAR
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat


def task_clean_nama_10_pc_gdppc_pps_eu_timeseries(
    script: Path = SRC / "data_management" / "task_eurostat_gdppc_eu_ts.py",
    produces: Path = BLD / "data" / "nama_10_pc_gdppc_pps_eu_2009_2024.pickle",
) -> None:
    """Download and clean GDP per capita (PPS) for EU27, 2009-2024."""
    filter_pars = {
        "freq": ["A"],
        "na_item": ["B1GQ"],
        "unit": ["CP_PPS_EU27_2020_HAB"],
        "geo": EU27_GEOS,
        "startPeriod": START_YEAR,
        "endPeriod": END_YEAR,
    }

    raw_cache = BLD / "data" / "raw" / "nama_10_pc_gdppc_pps_eu_wide.pickle"
    wide = download_eurostat(
        "nama_10_pc", filter_pars=filter_pars, cache_path=raw_cache
    )

    long = clean_eurostat_wide_to_long(wide)
    long.to_pickle(produces)
