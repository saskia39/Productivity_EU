"""Functions for fitting panel regression models."""

import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.regression.linear_model import RegressionResultsWrapper

OUTCOMES = [
    "inactive_pop",
    "usual_hours",
    "prod_hw_i15",
    "gdppc_pps",
]


def prepare_panel_regression_data(data: pd.DataFrame, outcome: str) -> pd.DataFrame:
    """Prepare data for a panel regression.

    Args:
        data (pandas.DataFrame): The EU panel master data set.
        outcome (str): The outcome variable.

    Returns:
        pandas.DataFrame: The cleaned regression data set.

    """
    keep_cols = ["geo", "time", "pt_share", outcome]
    regression_data = data[keep_cols].dropna().copy()
    regression_data["geo"] = regression_data["geo"].astype("string")
    regression_data["time"] = regression_data["time"].astype(int)
    return regression_data


def fit_two_way_fe_model(
    data: pd.DataFrame,
    outcome: str,
) -> RegressionResultsWrapper:
    """Fit a two-way fixed-effects model.

    Args:
        data (pandas.DataFrame): The EU panel master data set.
        outcome (str): The outcome variable.

    Returns:
        statsmodels.regression.linear_model.RegressionResultsWrapper:
            The fitted model.

    """
    regression_data = prepare_panel_regression_data(data=data, outcome=outcome)
    formula = f"{outcome} ~ pt_share + C(geo) + C(time)"
    return _fit_ols_model(data=regression_data, formula=formula)


def make_regression_results_table(
    results: dict[str, RegressionResultsWrapper],
) -> pd.DataFrame:
    """Create a summary table for several fitted models.

    Args:
        results (dict[str, RegressionResultsWrapper]): The fitted models.

    Returns:
        pandas.DataFrame: A regression summary table.

    """
    tables = [
        _make_regression_result_row(model=model, outcome=outcome)
        for outcome, model in results.items()
    ]
    return pd.concat(tables, ignore_index=True)


def _fit_ols_model(data: pd.DataFrame, formula: str) -> RegressionResultsWrapper:
    """Fit an OLS model to data."""
    return smf.ols(formula, data=data).fit(
        cov_type="cluster",
        cov_kwds={"groups": data["geo"]},
    )


def _make_regression_result_row(
    model: RegressionResultsWrapper,
    outcome: str,
) -> pd.DataFrame:
    """Create a one-row summary table for a fitted model."""
    conf_int = model.conf_int().loc["pt_share"]

    return pd.DataFrame(
        {
            "outcome": [outcome],
            "estimate": [model.params["pt_share"]],
            "std_error": [model.bse["pt_share"]],
            "p_value": [model.pvalues["pt_share"]],
            "conf_low": [conf_int[0]],
            "conf_high": [conf_int[1]],
            "n_obs": [int(model.nobs)],
            "r_squared": [model.rsquared],
        }
    )
