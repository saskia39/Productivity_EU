"""Tasks downloading and cleaning usual weekly hours for EU (2024)."""

from pathlib import Path

from saskia_epp_project.config import BLD, SRC
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat

YEAR = 2024


def task_clean_lfsa_ewhun2_usual_hours_2024(
    script: Path = SRC / "data_management" / "task_eurostat_usual_hours_2024.py",
    produces: Path = BLD / "data" / "lfsa_ewhun2_usual_hours_2024.pickle",
) -> None:
    """Download and clean usual weekly hours for year 2024."""
    filter_pars = {
        "freq": ["A"],
        "sex": ["T"],
        "age": ["Y20-64"],
        "worktime": ["TOTAL"],
        "startPeriod": YEAR,
        "endPeriod": YEAR,
    }

    raw_cache = BLD / "data" / "raw" / "lfsa_ewhun2_wide_2024.pickle"
    wide = download_eurostat(
        "lfsa_ewhun2", filter_pars=filter_pars, cache_path=raw_cache
    )

    long = clean_eurostat_wide_to_long(wide)
    long = long[long["time"] == YEAR].copy()

    long.to_pickle(produces)
