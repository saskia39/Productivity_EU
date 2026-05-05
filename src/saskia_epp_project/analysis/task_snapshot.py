"""Tasks creating the Germany snapshot for the paper."""

from pathlib import Path

import pandas as pd

from saskia_epp_project.analysis.snapshot import (
    create_country_year_snapshot,
    snapshot_labor_status_long,
    snapshot_work_time_long,
)
from saskia_epp_project.config import BLD, SRC


def task_create_snapshot_de_2024(
    script: Path = SRC / "analysis" / "snapshot.py",
    panel_path: Path = BLD / "data" / "panel_y20_64.pickle",
    produces: Path = BLD / "analysis" / "snapshot_de_2024.pickle",
) -> None:
    """Create the Germany snapshot (DE, 2024, Y20-64)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    panel = pd.read_pickle(panel_path)
    snapshot = create_country_year_snapshot(panel)
    snapshot.to_pickle(produces)


def task_create_snapshot_de_2024_labor_status_long(
    script: Path = SRC / "analysis" / "snapshot.py",
    snapshot_path: Path = BLD / "analysis" / "snapshot_de_2024.pickle",
    produces: Path = BLD / "analysis" / "snapshot_de_2024_labor_status_long.pickle",
) -> None:
    """Create long-format labor status table (employed/unemployed/inactive)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    snapshot = pd.read_pickle(snapshot_path)
    long = snapshot_labor_status_long(snapshot)
    long.to_pickle(produces)


def task_create_snapshot_de_2024_work_time_long(
    script: Path = SRC / "analysis" / "snapshot.py",
    snapshot_path: Path = BLD / "analysis" / "snapshot_de_2024.pickle",
    produces: Path = BLD / "analysis" / "snapshot_de_2024_work_time_long.pickle",
) -> None:
    """Create long-format work-time table (FT/PTvoluntary/PTinvoluntary)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    snapshot = pd.read_pickle(snapshot_path)
    long = snapshot_work_time_long(snapshot)
    long.to_pickle(produces)
