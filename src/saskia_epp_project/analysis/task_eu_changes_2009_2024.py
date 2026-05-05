"""Tasks computing EU27 changes between 2009 and 2024."""

from pathlib import Path

import pandas as pd

from saskia_epp_project.analysis.eu_changes_2009_2024 import build_eu_changes
from saskia_epp_project.config import BLD, SRC


def task_create_eu_changes_2009_2024(
    script: Path = SRC / "analysis" / "eu_changes_2009_2024.py",
    panel_path: Path = BLD / "data" / "panel_y20_64.pickle",
    prod_path: Path = BLD / "data" / "tipsna70_rlpr_hw_i15_eu_2009_2024.pickle",
    gdppc_path: Path = BLD / "data" / "nama_10_pc_gdppc_pps_eu_2009_2024.pickle",
    hours_path: Path = BLD / "data" / "lfsa_ewhun2_usual_hours_eu_2009_2024.pickle",
    produces: Path = BLD / "analysis" / "eu_changes_2009_2024.pickle",
) -> None:
    """Create EU change dataset (2009 -> 2024)."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    panel = pd.read_pickle(panel_path)
    prod = pd.read_pickle(prod_path)
    gdppc = pd.read_pickle(gdppc_path)
    hours = pd.read_pickle(hours_path)

    out = build_eu_changes(panel, prod, gdppc, hours)
    out.to_pickle(produces)
