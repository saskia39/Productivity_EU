import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from saskia_epp_project.analysis.eu_changes_2009_2024 import (
    BASELINE_AGE,
    END_YEAR,
    EU27_GEOS,
    SEX_TOTAL,
    START_YEAR,
    _extract_panel_vars,
    _extract_series,
    _require_columns,
    _take_year,
    build_eu_changes,
)


def test_require_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame({"geo": ["DE"], "time": [END_YEAR]})

    with pytest.raises(ValueError, match="panel is missing columns"):
        _require_columns(data, cols=["geo", "time", "sex"], name="panel")


def test_extract_panel_vars() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != "DE")

    panel = pd.DataFrame(
        {
            "geo": ["DE", "DE", "DE", other_geo, other_geo, "US"],
            "time": [
                START_YEAR,
                END_YEAR,
                END_YEAR,
                START_YEAR,
                END_YEAR,
                END_YEAR,
            ],
            "sex": [
                SEX_TOTAL,
                SEX_TOTAL,
                SEX_TOTAL,
                SEX_TOTAL,
                SEX_TOTAL,
                SEX_TOTAL,
            ],
            "age": [
                BASELINE_AGE,
                BASELINE_AGE,
                BASELINE_AGE,
                BASELINE_AGE,
                BASELINE_AGE,
                BASELINE_AGE,
            ],
            "pt_share": [22.0, 20.0, 24.0, 12.0, 10.0, 99.0],
            "inactive_pop": [25.0, 24.0, 20.0, 18.0, 17.0, 99.0],
        }
    )

    got = _extract_panel_vars(panel)
    got = got.sort_values(["geo", "time"]).reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "geo": ["DE", "DE", other_geo, other_geo],
            "time": [
                START_YEAR,
                END_YEAR,
                START_YEAR,
                END_YEAR,
            ],
            "pt_share": [22.0, 22.0, 12.0, 10.0],
            "inactive_pop": [25.0, 22.0, 18.0, 17.0],
        }
    )
    exp = exp.sort_values(["geo", "time"]).reset_index(drop=True)

    assert_frame_equal(got, exp)


def test_extract_panel_vars_raises_for_empty_extract() -> None:
    panel = pd.DataFrame(
        {
            "geo": ["US"],
            "time": [END_YEAR],
            "sex": [SEX_TOTAL],
            "age": [BASELINE_AGE],
            "pt_share": [10.0],
            "inactive_pop": [20.0],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"Panel extract is empty. Check availability for START_YEAR/END_YEAR\.",
    ):
        _extract_panel_vars(panel)


def test_extract_series() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != "DE")

    long_df = pd.DataFrame(
        {
            "geo": ["DE", "DE", other_geo, other_geo, "US"],
            "time": [
                START_YEAR,
                START_YEAR,
                END_YEAR,
                END_YEAR,
                END_YEAR,
            ],
            "value": [95.0, 97.0, 110.0, 114.0, 999.0],
        }
    )

    got = _extract_series(long_df, value_name="prod_hw_i15")
    got = got.sort_values(["geo", "time"]).reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "geo": ["DE", other_geo],
            "time": [START_YEAR, END_YEAR],
            "prod_hw_i15": [96.0, 112.0],
        }
    )
    exp = exp.sort_values(["geo", "time"]).reset_index(drop=True)

    assert_frame_equal(got, exp)


def test_take_year() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "FR"],
            "time": [START_YEAR, START_YEAR],
            "prod_hw_i15": [95.0, 100.0],
        }
    )

    got = (
        _take_year(
            data,
            START_YEAR,
            rename={"prod_hw_i15": "prod_start"},
        )
        .sort_values("geo")
        .reset_index(drop=True)
    )

    exp = pd.DataFrame(
        {
            "geo": ["DE", "FR"],
            "prod_start": [95.0, 100.0],
        }
    )

    assert_frame_equal(got, exp)


def test_build_eu_changes() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != "DE")

    panel = pd.DataFrame(
        {
            "geo": ["DE", "DE", other_geo, other_geo],
            "time": [
                START_YEAR,
                END_YEAR,
                START_YEAR,
                END_YEAR,
            ],
            "sex": [
                SEX_TOTAL,
                SEX_TOTAL,
                SEX_TOTAL,
                SEX_TOTAL,
            ],
            "age": [
                BASELINE_AGE,
                BASELINE_AGE,
                BASELINE_AGE,
                BASELINE_AGE,
            ],
            "pt_share": [22.0, 20.0, 12.0, 10.0],
            "inactive_pop": [25.0, 24.0, 18.0, 17.0],
        }
    )

    prod_long = pd.DataFrame(
        {
            "geo": ["DE", "DE", other_geo, other_geo],
            "time": [
                START_YEAR,
                END_YEAR,
                START_YEAR,
                END_YEAR,
            ],
            "value": [95.0, 102.0, 100.0, 110.0],
        }
    )

    gdppc_long = pd.DataFrame(
        {
            "geo": ["DE", "DE", other_geo, other_geo],
            "time": [
                START_YEAR,
                END_YEAR,
                START_YEAR,
                END_YEAR,
            ],
            "value": [100.0, 105.0, 108.0, 115.0],
        }
    )

    hours_long = pd.DataFrame(
        {
            "geo": ["DE", "DE", other_geo, other_geo],
            "time": [
                START_YEAR,
                END_YEAR,
                START_YEAR,
                END_YEAR,
            ],
            "value": [39.0, 38.5, 37.5, 37.0],
        }
    )

    got = build_eu_changes(
        panel=panel,
        prod_long=prod_long,
        gdppc_long=gdppc_long,
        hours_long=hours_long,
    )
    got = got.sort_values("geo").reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "geo": [other_geo, "DE"],
            "pt_start": [12.0, 22.0],
            "inactive_start": [18.0, 25.0],
            "pt_end": [10.0, 20.0],
            "inactive_end": [17.0, 24.0],
            "prod_start": [100.0, 95.0],
            "prod_end": [110.0, 102.0],
            "gdppc_start": [108.0, 100.0],
            "gdppc_end": [115.0, 105.0],
            "hours_start": [37.5, 39.0],
            "hours_end": [37.0, 38.5],
            "d_pt_share": [-2.0, -2.0],
            "d_inactive_pop": [-1.0, -1.0],
            "d_prod_hw_i15": [10.0, 7.0],
            "d_gdppc_pps": [7.0, 5.0],
            "d_usual_hours": [-0.5, -0.5],
            "is_germany": [False, True],
            "highlight": ["Other EU27", "Germany"],
        }
    )

    assert_frame_equal(got, exp)
