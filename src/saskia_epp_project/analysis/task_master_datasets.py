"""Tasks creating central analysis master datasets."""

from pathlib import Path

import pandas as pd

from saskia_epp_project.analysis.master_datasets import (
    build_eu_master_2024,
    build_eu_panel_master,
)
from saskia_epp_project.config import BLD, SRC


def task_create_eu_master_2024(
    script: Path = SRC / "analysis" / "master_datasets.py",
    panel_path: Path = BLD / "data" / "panel_y20_64.pickle",
    prod_2024_path: Path = BLD / "data" / "tipsna70_rlpr_hw_i15_2024.pickle",
    gdppc_2024_path: Path = BLD / "data" / "nama_10_pc_gdppc_pps_2024.pickle",
    hours_2024_path: Path = BLD / "data" / "lfsa_ewhun2_usual_hours_2024.pickle",
    produces: Path = BLD / "analysis" / "eu_master_2024.pickle",
) -> None:
    """Create the central EU27 cross-section master dataset for 2024."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    panel = pd.read_pickle(panel_path)
    prod_2024 = pd.read_pickle(prod_2024_path)
    gdppc_2024 = pd.read_pickle(gdppc_2024_path)
    hours_2024 = pd.read_pickle(hours_2024_path)

    out = build_eu_master_2024(
        panel=panel,
        prod_2024=prod_2024,
        gdppc_2024=gdppc_2024,
        hours_2024=hours_2024,
    )
    out.to_pickle(produces)


def task_create_eu_panel_master(
    script: Path = SRC / "analysis" / "master_datasets.py",
    panel_path: Path = BLD / "data" / "panel_y20_64.pickle",
    prod_eu_path: Path = BLD / "data" / "tipsna70_rlpr_hw_i15_eu_2009_2024.pickle",
    gdppc_eu_path: Path = BLD / "data" / "nama_10_pc_gdppc_pps_eu_2009_2024.pickle",
    hours_eu_path: Path = BLD / "data" / "lfsa_ewhun2_usual_hours_eu_2009_2024.pickle",
    produces: Path = BLD / "analysis" / "eu_panel_master_2009_2024.pickle",
) -> None:
    """Create the central EU27 country-year panel master dataset."""
    produces.parent.mkdir(parents=True, exist_ok=True)

    panel = pd.read_pickle(panel_path)
    prod_eu = pd.read_pickle(prod_eu_path)
    gdppc_eu = pd.read_pickle(gdppc_eu_path)
    hours_eu = pd.read_pickle(hours_eu_path)

    out = build_eu_panel_master(
        panel=panel,
        prod_eu=prod_eu,
        gdppc_eu=gdppc_eu,
        hours_eu=hours_eu,
    )
    out.to_pickle(produces)
