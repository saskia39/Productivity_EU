import pandas as pd
import pytest
from pandas.testing import assert_frame_equal
from statsmodels.regression.linear_model import RegressionResultsWrapper

from saskia_epp_project.analysis.panel_regressions import (
    _fit_ols_model,
    _make_regression_result_row,
    fit_two_way_fe_model,
    make_regression_results_table,
    prepare_panel_regression_data,
)


@pytest.fixture
def panel_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "geo": ["DE", "DE", "DE", "FR", "FR", "FR", "IT", "IT", "IT"],
            "time": [2009, 2016, 2024, 2009, 2016, 2024, 2009, 2016, 2024],
            "pt_share": [22.0, 21.0, 20.0, 12.0, 11.0, 10.0, 16.0, 15.0, 14.0],
            "inactive_pop": [25.0, 24.0, 23.0, 18.0, 17.0, 16.0, 21.0, 20.0, 19.0],
            "usual_hours": [39.0, 38.8, 38.5, 38.0, 37.8, 37.5, 38.5, 38.2, 38.0],
            "prod_hw_i15": [95.0, 98.0, 102.0, 100.0, 105.0, 110.0, 97.0, 101.0, 106.0],
            "gdppc_pps": [
                100.0,
                102.0,
                105.0,
                108.0,
                111.0,
                115.0,
                103.0,
                106.0,
                109.0,
            ],
        }
    )


def test_prepare_panel_regression_data(panel_data: pd.DataFrame) -> None:
    data = panel_data.copy()
    data.loc[0, "inactive_pop"] = pd.NA

    got = prepare_panel_regression_data(data=data, outcome="inactive_pop").reset_index(
        drop=True
    )

    exp = pd.DataFrame(
        {
            "geo": pd.Series(
                ["DE", "DE", "FR", "FR", "FR", "IT", "IT", "IT"], dtype="string"
            ),
            "time": [2016, 2024, 2009, 2016, 2024, 2009, 2016, 2024],
            "pt_share": [21.0, 20.0, 12.0, 11.0, 10.0, 16.0, 15.0, 14.0],
            "inactive_pop": [24.0, 23.0, 18.0, 17.0, 16.0, 21.0, 20.0, 19.0],
        }
    )

    assert_frame_equal(got, exp)


def test_prepare_panel_regression_data_raises_for_missing_outcome(
    panel_data: pd.DataFrame,
) -> None:
    with pytest.raises(KeyError, match="not_a_column"):
        prepare_panel_regression_data(data=panel_data, outcome="not_a_column")


def test_fit_ols_model(panel_data: pd.DataFrame) -> None:
    regression_data = panel_data[["geo", "time", "pt_share", "inactive_pop"]].copy()
    formula = "inactive_pop ~ pt_share + C(geo) + C(time)"

    got = _fit_ols_model(data=regression_data, formula=formula)

    assert isinstance(got, RegressionResultsWrapper)
    assert "pt_share" in got.params.index
    assert got.model.formula == formula
    assert int(got.nobs) == len(regression_data)


def test_fit_two_way_fe_model(panel_data: pd.DataFrame) -> None:
    got = fit_two_way_fe_model(data=panel_data, outcome="inactive_pop")

    assert isinstance(got, RegressionResultsWrapper)
    assert "pt_share" in got.params.index
    assert "C(geo)" in got.model.formula
    assert "C(time)" in got.model.formula
    assert int(got.nobs) == len(panel_data)


def test_make_regression_result_row(panel_data: pd.DataFrame) -> None:
    model = fit_two_way_fe_model(data=panel_data, outcome="inactive_pop")

    got = _make_regression_result_row(model=model, outcome="inactive_pop")

    exp = pd.DataFrame(
        {
            "outcome": ["inactive_pop"],
            "estimate": [model.params["pt_share"]],
            "std_error": [model.bse["pt_share"]],
            "p_value": [model.pvalues["pt_share"]],
            "conf_low": [model.conf_int().loc["pt_share", 0]],
            "conf_high": [model.conf_int().loc["pt_share", 1]],
            "n_obs": [int(model.nobs)],
            "r_squared": [model.rsquared],
        }
    )

    assert_frame_equal(got, exp)


def test_make_regression_results_table(panel_data: pd.DataFrame) -> None:
    results = {
        "inactive_pop": fit_two_way_fe_model(data=panel_data, outcome="inactive_pop"),
        "usual_hours": fit_two_way_fe_model(data=panel_data, outcome="usual_hours"),
    }

    got = make_regression_results_table(results=results).reset_index(drop=True)

    assert list(got["outcome"]) == ["inactive_pop", "usual_hours"]
    assert set(got.columns) == {
        "outcome",
        "estimate",
        "std_error",
        "p_value",
        "conf_low",
        "conf_high",
        "n_obs",
        "r_squared",
    }
    assert got["n_obs"].tolist() == [len(panel_data), len(panel_data)]
