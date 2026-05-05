"""Tasks producing EU27 change figures (2009-2024)."""

from pathlib import Path

import pandas as pd
import plotly.io as pio

from saskia_epp_project.config import BLD, DOCUMENTS, SRC
from saskia_epp_project.final.plot_eu_changes_2009_2024 import plot_dpt_vs_dprod


def task_plot_eu_dpt_vs_dprod_2009_2024(
    script: Path = SRC / "final" / "plot_eu_changes_2009_2024.py",
    data_path: Path = BLD / "analysis" / "eu_changes_2009_2024.pickle",
    produces: Path = DOCUMENTS / "public" / "eu_dpt_vs_dprod_2009_2024.png",
) -> None:
    """Plot EU27 changes: part-time vs productivity (2009-2024)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_pickle(data_path)
    fig = plot_dpt_vs_dprod(df)
    pio.get_chrome()
    fig.write_image(produces)
