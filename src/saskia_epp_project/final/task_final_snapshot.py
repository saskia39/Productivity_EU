"""Tasks running the results formatting for german snapshot."""

from pathlib import Path

import pandas as pd
import plotly.io as pio

from saskia_epp_project.config import BLD, DOCUMENTS, SRC
from saskia_epp_project.final.plot_snapshot import (
    plot_labor_status,
    plot_work_time_composition,
)


def task_plot_snapshot_labor_status(
    script: Path = SRC / "final" / "plot_snapshot.py",
    data_path: Path = BLD / "analysis" / "snapshot_de_2024_labor_status_long.pickle",
    produces: Path = DOCUMENTS / "public" / "snapshot_de_2024_labor_status.png",
) -> None:
    """Plot Germany snapshot: labor market status (E/U/I)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_pickle(data_path)
    fig = plot_labor_status(df)

    pio.get_chrome()
    fig.write_image(produces)


def task_plot_snapshot_work_time(
    script: Path = SRC / "final" / "plot_snapshot.py",
    data_path: Path = BLD / "analysis" / "snapshot_de_2024_work_time_long.pickle",
    produces: Path = DOCUMENTS / "public" / "snapshot_de_2024_work_time.png",
) -> None:
    """Plot snapshot: full-time vs part-time (voluntary/involuntary)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_pickle(data_path)
    fig = plot_work_time_composition(df)

    pio.get_chrome()
    fig.write_image(produces)
