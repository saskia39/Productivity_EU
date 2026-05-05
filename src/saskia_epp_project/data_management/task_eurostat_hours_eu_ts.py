"""Tasks downloading and cleaning EU usual-hours time series."""

from pathlib import Path

from saskia_epp_project.config import BLD, END_YEAR, EU27_GEOS, SRC, START_YEAR
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat


def task_clean_lfsa_ewhun2_usual_hours_eu_timeseries(
    script: Path = SRC / "data_management" / "task_eurostat_hours_eu_ts.py",
    produces: Path = BLD / "data" / "lfsa_ewhun2_usual_hours_eu_2009_2024.pickle",
) -> None:
    """Download and clean usual weekly hours for EU27, 2009-2024."""
    filter_pars = {
        "freq": ["A"],
        "sex": ["T"],
        "age": ["Y20-64"],
        "worktime": ["TOTAL"],
        "wstatus": ["EMP"],
        "nace_r2": ["TOTAL"],
        "geo": EU27_GEOS,
        "startPeriod": START_YEAR,
        "endPeriod": END_YEAR,
    }

    raw_cache = (
        BLD
        / "data"
        / "raw"
        / f"lfsa_ewhun2_usual_hours_eu_wide_{START_YEAR}_{END_YEAR}.pickle"
    )

    wide = download_eurostat(
        "lfsa_ewhun2", filter_pars=filter_pars, cache_path=raw_cache
    )

    long = clean_eurostat_wide_to_long(wide)
    long.to_pickle(produces)
