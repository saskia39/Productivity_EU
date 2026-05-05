"""Tasks for fitting panel regression models."""

from pathlib import Path

import pandas as pd

from saskia_epp_project.analysis.panel_regressions import (
    OUTCOMES,
    fit_two_way_fe_model,
    make_regression_results_table,
)
from saskia_epp_project.config import BLD, DOCUMENTS, SRC


def task_create_panel_regression_results(
    script: Path = SRC / "analysis" / "panel_regressions.py",
    data_path: Path = BLD / "analysis" / "eu_panel_master_2009_2024.pickle",
    produces: Path = BLD / "analysis" / "panel_regression_results.pickle",
) -> None:
    """Fit panel regressions and store a summary table."""
    data = pd.read_pickle(data_path)

    results = {
        outcome: fit_two_way_fe_model(data=data, outcome=outcome)
        for outcome in OUTCOMES
    }
    summary = make_regression_results_table(results=results)

    produces.parent.mkdir(parents=True, exist_ok=True)
    summary.to_pickle(produces)


def task_create_estimation_results_table(
    script: Path = SRC / "analysis" / "task_panel_regressions.py",
    model_code: Path = SRC / "analysis" / "panel_regressions.py",
    data_path: Path = BLD / "analysis" / "panel_regression_results.pickle",
    produces: Path = DOCUMENTS / "tables" / "pt_estimation_results.md",
) -> None:
    """Create a markdown table with panel regression results."""
    results = pd.read_pickle(data_path).copy()

    results = results.rename(
        columns={
            "outcome": "Outcome",
            "estimate": "Coefficient",
            "std_error": "Std. Error",
            "p_value": "P-value",
            "n_obs": "N",
            "r_squared": "R-squared",
        }
    )

    outcome_labels = {
        "inactive_pop": "Inactive (% of population)",
        "usual_hours": "Usual weekly hours",
        "prod_hw_i15": "Labour productivity per hour (2015=100)",
        "gdppc_pps": "GDP per capita (PPS)",
    }
    results["Outcome"] = (
        results["Outcome"].map(outcome_labels).fillna(results["Outcome"])
    )

    results["Coefficient"] = results["Coefficient"].round(3)
    results["Std. Error"] = results["Std. Error"].round(3)
    results["P-value"] = results["P-value"].round(3)
    results["R-squared"] = results["R-squared"].round(3)

    table = results[
        ["Outcome", "Coefficient", "Std. Error", "P-value", "N", "R-squared"]
    ]

    produces.parent.mkdir(parents=True, exist_ok=True)
    produces.write_text(table.to_markdown(index=False), encoding="utf-8")
