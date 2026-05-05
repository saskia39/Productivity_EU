"""Tasks producing EU 2024 figures for the paper."""

from pathlib import Path

import pandas as pd
import plotly.io as pio
from plotly.graph_objs import Figure

from saskia_epp_project.config import BLD, DOCUMENTS, SRC
from saskia_epp_project.final.plot_eu_2024_panel import plot_eu_2024_panel
from saskia_epp_project.final.plot_eu_usual_hours_2024 import (
    plot_eu_pt_vs_usual_hours_2024,
)

EU_MASTER_2024 = BLD / "analysis" / "eu_master_2024.pickle"


def task_plot_eu_2024_panel(
    script: Path = SRC / "final" / "plot_eu_2024_panel.py",
    data_path: Path = EU_MASTER_2024,
    produces: Path = DOCUMENTS / "public" / "eu_2024_panel.png",
) -> None:
    """Plot 2x2 EU 2024 appendix panel."""
    fig = _make_figure(data_path, plot_eu_2024_panel)
    _save_figure(fig, produces)


def task_plot_eu_pt_vs_usual_hours_2024(
    script: Path = SRC / "final" / "plot_eu_usual_hours_2024.py",
    data_path: Path = EU_MASTER_2024,
    produces: Path = DOCUMENTS / "public" / "eu_pt_vs_usual_hours_2024.png",
) -> None:
    """Plot EU part-time share vs usual weekly hours (2024)."""
    fig = _make_figure(data_path, plot_eu_pt_vs_usual_hours_2024)
    _save_figure(fig, produces)


def _make_figure(data_path: Path, plot_func: callable) -> Figure:
    """Read data and create a figure with the provided plotting function."""
    df = pd.read_pickle(data_path)
    return plot_func(df)


def _save_figure(fig: Figure, path: Path) -> None:
    """Save a Plotly figure to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    pio.get_chrome()
    fig.write_image(path)
