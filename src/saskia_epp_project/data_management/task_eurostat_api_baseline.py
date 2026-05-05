"""Tasks for downloading and cleaning Eurostat baseline data."""

from pathlib import Path

import pandas as pd

from saskia_epp_project.config import (
    BASELINE_AGE,
    BASELINE_SEX,
    BLD,
    END_YEAR,
    EU27_GEOS,
    SRC,
    START_YEAR,
)
from saskia_epp_project.data_management.clean_eurostat import (
    clean_eurostat_wide_to_long,
)
from saskia_epp_project.data_management.eurostat_api import download_eurostat
from saskia_epp_project.data_management.eurostat_panel import build_baseline_panel


def task_clean_lfsa_eppga(
    script: Path = SRC / "data_management" / "task_eurostat_api_baseline.py",
    produces: Path = BLD / "data" / "lfsa_eppga_y20_64.pickle",
) -> None:
    """Part-time share (% of total employment)."""
    raw_cache = BLD / "data" / "raw" / f"lfsa_eppga_wide_{START_YEAR}_{END_YEAR}.pickle"
    wide = download_eurostat(
        "lfsa_eppga",
        filter_pars=_baseline_filter_pars(),
        cache_path=raw_cache,
    )

    long = clean_eurostat_wide_to_long(wide)
    long["dataset"] = "lfsa_eppga"
    long.to_pickle(produces)


def task_clean_lfsa_eppgai(
    script: Path = SRC / "data_management" / "task_eurostat_api_baseline.py",
    produces: Path = BLD / "data" / "lfsa_eppgai_y20_64.pickle",
) -> None:
    """Download and clean involuntary part-time (% of total part-time employment)."""
    raw_cache = (
        BLD / "data" / "raw" / f"lfsa_eppgai_wide_{START_YEAR}_{END_YEAR}.pickle"
    )
    wide = download_eurostat(
        "lfsa_eppgai",
        filter_pars=_baseline_filter_pars(),
        cache_path=raw_cache,
    )

    long = clean_eurostat_wide_to_long(wide)
    long["dataset"] = "lfsa_eppgai"
    long.to_pickle(produces)


def task_clean_lfsi_emp_a(
    script: Path = SRC / "data_management" / "task_eurostat_api_baseline.py",
    produces: Path = BLD / "data" / "lfsi_emp_a_y20_64.pickle",
) -> None:
    """Download and cleanemployment rate (keep only % of total population)."""
    raw_cache = BLD / "data" / "raw" / f"lfsi_emp_a_wide_{START_YEAR}_{END_YEAR}.pickle"

    wide = download_eurostat(
        "lfsi_emp_a",
        filter_pars=_baseline_filter_pars(
            {
                "unit": ["PC_POP"],
                "indic_em": ["EMP_LFS"],
            }
        ),
        cache_path=raw_cache,
    )

    long = clean_eurostat_wide_to_long(wide).drop_duplicates().copy()

    key_cols = ["geo", "time", "sex", "age"]
    dupes = long.duplicated(subset=key_cols, keep=False)

    if dupes.any():
        debug = long.loc[dupes].sort_values(key_cols)

        focus = debug[
            (debug["geo"] == "FR")
            & (debug["time"].isin([2009, 2004]))
            & (debug["age"] == BASELINE_AGE)
        ].copy()

        varying_cols = [c for c in focus.columns if len(focus[c].drop_duplicates()) > 1]

        msg = (
            "lfsi_emp_a still has duplicate keys.\n"
            f"Varying columns in FR sample: {varying_cols}\n\n"
            f"{focus.to_string(index=False)}"
        )
        raise ValueError(msg)

    long["dataset"] = "lfsi_emp_a"
    long.to_pickle(produces)


def task_clean_une_rt_a(
    script: Path = SRC / "data_management" / "task_eurostat_api_baseline.py",
    produces: Path = BLD / "data" / "une_rt_a_y20_64.pickle",
) -> None:
    """Download and clean unemployment (keep % of population and % of labour force)."""
    raw_cache = BLD / "data" / "raw" / f"une_rt_a_wide_{START_YEAR}_{END_YEAR}.pickle"

    wide = download_eurostat(
        "une_rt_a",
        filter_pars=_baseline_filter_pars({"unit": ["PC_POP", "PC_ACT"]}),
        cache_path=raw_cache,
    )

    long = clean_eurostat_wide_to_long(wide)

    dupes = long.duplicated(subset=["geo", "time", "sex", "age", "unit"], keep=False)
    if dupes.any():
        sample = (
            long.loc[dupes, ["geo", "time", "sex", "age", "unit"]]
            .drop_duplicates()
            .head()
        )
        msg = f"une_rt_a has duplicate keys. Sample:\n{sample}"
        raise ValueError(msg)

    years = set(long["time"].unique())
    required_years = {START_YEAR, END_YEAR}
    missing_years = required_years - years
    if missing_years:
        msg = f"une_rt_a is missing years: {sorted(missing_years)}"
        raise ValueError(msg)

    long["dataset"] = "une_rt_a"
    long.to_pickle(produces)


def task_build_baseline_panel(
    script: Path = SRC / "data_management" / "eurostat_panel.py",
    lfsi_emp: Path = BLD / "data" / "lfsi_emp_a_y20_64.pickle",
    une: Path = BLD / "data" / "une_rt_a_y20_64.pickle",
    pt: Path = BLD / "data" / "lfsa_eppga_y20_64.pickle",
    inv: Path = BLD / "data" / "lfsa_eppgai_y20_64.pickle",
    produces: Path = BLD / "data" / "panel_y20_64.pickle",
) -> None:
    """Build baseline panel from cleaned Eurostat datasets."""
    df_emp = pd.read_pickle(lfsi_emp)
    df_une = pd.read_pickle(une)
    df_pt = pd.read_pickle(pt)
    df_inv = pd.read_pickle(inv)

    panel = build_baseline_panel(
        lfsi_emp=df_emp,
        une_rt=df_une,
        lfsa_eppga=df_pt,
        lfsa_eppgai=df_inv,
    )
    panel.to_pickle(produces)


def _baseline_filter_pars(extra: dict | None = None) -> dict:
    filter_pars = {
        "age": [BASELINE_AGE],
        "sex": BASELINE_SEX,
        "geo": EU27_GEOS,
        "freq": ["A"],
        "startPeriod": START_YEAR,
        "endPeriod": END_YEAR,
    }
    if extra:
        filter_pars.update(extra)
    return filter_pars
