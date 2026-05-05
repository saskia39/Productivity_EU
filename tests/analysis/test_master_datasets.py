import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from saskia_epp_project.analysis.master_datasets import (
    BASELINE_AGE,
    DE_GEO,
    END_YEAR,
    EU27_GEOS,
    START_YEAR,
    TOTAL_SEX,
    _add_country_flags,
    _collapse_duplicates_mean,
    _prepare_long_series,
    _require_columns,
    _select_existing_columns,
    _validate_unique_keys,
    build_eu_master_2024,
    build_eu_panel_master,
)


def test_require_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame({"geo": ["DE"], "time": [2024]})

    with pytest.raises(ValueError, match="panel is missing columns"):
        _require_columns(data, cols=["geo", "time", "sex"], name="panel")


def test_validate_unique_keys_raises_for_duplicates() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "DE"],
            "time": [2024, 2024],
            "value": [1.0, 2.0],
        }
    )

    with pytest.raises(ValueError, match="test data has non-unique keys"):
        _validate_unique_keys(data, key_cols=["geo", "time"], name="test data")


def test_collapse_duplicates_mean() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "DE", "FR"],
            "time": [2024, 2024, 2024],
            "value": [10.0, 14.0, 20.0],
            "other_value": [2.0, 4.0, 8.0],
            "label": ["a", "b", "c"],
        }
    )

    got = _collapse_duplicates_mean(data, key_cols=["geo", "time"])

    exp = pd.DataFrame(
        {
            "geo": ["DE", "FR"],
            "time": [2024, 2024],
            "value": [12.0, 20.0],
            "other_value": [3.0, 8.0],
        }
    )

    assert_frame_equal(got, exp)


def test_select_existing_columns() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "pt_share": [20.0],
            "unused": [999],
        }
    )

    got = _select_existing_columns(data, ["geo", "time", "pt_share", "gdppc_pps"])

    exp = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "pt_share": [20.0],
        }
    )

    assert_frame_equal(got, exp)


def test_add_country_flags() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != DE_GEO)

    data = pd.DataFrame({"geo": [DE_GEO, other_geo]})

    got = _add_country_flags(data)

    exp = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo],
            "is_germany": [True, False],
            "highlight": ["Germany", "Other EU27"],
        }
    )

    assert_frame_equal(got, exp)


def test_prepare_long_series() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != DE_GEO)

    data = pd.DataFrame(
        {
            "geo": [DE_GEO, DE_GEO, other_geo, other_geo],
            "time": [START_YEAR, START_YEAR, END_YEAR, END_YEAR],
            "value": [100.0, 104.0, 110.0, 114.0],
            "unit": ["I15", "I15", "I15", "I15"],
            "na_item": ["RLPR_HW", "RLPR_HW", "RLPR_HW", "RLPR_HW"],
        }
    )

    got = _prepare_long_series(
        data,
        value_name="prod_hw_i15",
        key_cols=["geo", "time"],
        geos=[DE_GEO, other_geo],
        start_year=START_YEAR,
        end_year=END_YEAR,
        extra_filters={
            "unit": ["I15"],
            "na_item": ["RLPR_HW"],
        },
    )

    exp = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo],
            "time": [START_YEAR, END_YEAR],
            "prod_hw_i15": [102.0, 112.0],
        }
    )

    got = got.sort_values(["geo", "time"]).reset_index(drop=True)
    exp = exp.sort_values(["geo", "time"]).reset_index(drop=True)

    assert_frame_equal(got, exp)


def test_build_eu_master_2024() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != DE_GEO)

    panel = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo, other_geo],
            "time": [END_YEAR, END_YEAR, START_YEAR],
            "sex": [TOTAL_SEX, TOTAL_SEX, TOTAL_SEX],
            "age": [BASELINE_AGE, BASELINE_AGE, BASELINE_AGE],
            "pt_share": [20.0, 10.0, 99.0],
            "inv_within_pt": [25.0, 15.0, 99.0],
            "emp_rate_pop": [72.0, 80.0, 99.0],
            "unemp_pop": [4.0, 3.0, 99.0],
            "unemp_rate_lf": [5.0, 4.0, 99.0],
            "inactive_pop": [24.0, 17.0, 99.0],
        }
    )

    prod_2024 = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo],
            "time": [END_YEAR, END_YEAR],
            "value": [102.0, 110.0],
            "na_item": ["RLPR_HW", "RLPR_HW"],
            "unit": ["I15", "I15"],
        }
    )

    gdppc_2024 = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo],
            "time": [END_YEAR, END_YEAR],
            "value": [105.0, 115.0],
            "na_item": ["B1GQ", "B1GQ"],
            "unit": ["CP_PPS_EU27_2020_HAB", "CP_PPS_EU27_2020_HAB"],
        }
    )

    hours_2024 = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo],
            "time": [END_YEAR, END_YEAR],
            "value": [38.5, 37.0],
            "sex": [TOTAL_SEX, TOTAL_SEX],
            "age": [BASELINE_AGE, BASELINE_AGE],
            "worktime": ["TOTAL", "TOTAL"],
            "wstatus": ["EMP", "EMP"],
            "nace_r2": ["TOTAL", "TOTAL"],
        }
    )

    got = build_eu_master_2024(
        panel=panel,
        prod_2024=prod_2024,
        gdppc_2024=gdppc_2024,
        hours_2024=hours_2024,
    )

    exp = pd.DataFrame(
        {
            "geo": [DE_GEO, other_geo],
            "time": [END_YEAR, END_YEAR],
            "sex": [TOTAL_SEX, TOTAL_SEX],
            "age": [BASELINE_AGE, BASELINE_AGE],
            "is_germany": [True, False],
            "highlight": ["Germany", "Other EU27"],
            "pt_share": [20.0, 10.0],
            "inv_within_pt": [25.0, 15.0],
            "emp_rate_pop": [72.0, 80.0],
            "unemp_pop": [4.0, 3.0],
            "unemp_rate_lf": [5.0, 4.0],
            "inactive_pop": [24.0, 17.0],
            "prod_hw_i15": [102.0, 110.0],
            "gdppc_pps": [105.0, 115.0],
            "usual_hours": [38.5, 37.0],
        }
    )

    assert_frame_equal(got.reset_index(drop=True), exp)


def test_build_eu_panel_master() -> None:
    other_geo = next(geo for geo in EU27_GEOS if geo != DE_GEO)

    panel = pd.DataFrame(
        {
            "geo": [DE_GEO, DE_GEO, other_geo, other_geo],
            "time": [START_YEAR, END_YEAR, START_YEAR, END_YEAR],
            "sex": [TOTAL_SEX, TOTAL_SEX, TOTAL_SEX, TOTAL_SEX],
            "age": [BASELINE_AGE, BASELINE_AGE, BASELINE_AGE, BASELINE_AGE],
            "pt_share": [22.0, 20.0, 12.0, 10.0],
            "inv_within_pt": [30.0, 25.0, 18.0, 15.0],
            "ft_share_of_emp": [78.0, 80.0, 88.0, 90.0],
            "vol_pt_share_of_emp": [15.4, 15.0, 9.8, 8.5],
            "inv_pt_share_of_emp": [6.6, 5.0, 2.2, 1.5],
            "emp_rate_pop": [70.0, 72.0, 78.0, 80.0],
            "unemp_pop": [5.0, 4.0, 4.0, 3.0],
            "unemp_rate_lf": [6.0, 5.0, 5.0, 4.0],
            "inactive_pop": [25.0, 24.0, 18.0, 17.0],
        }
    )

    prod_eu = pd.DataFrame(
        {
            "geo": [DE_GEO, DE_GEO, other_geo, other_geo],
            "time": [START_YEAR, END_YEAR, START_YEAR, END_YEAR],
            "value": [95.0, 102.0, 100.0, 110.0],
            "na_item": ["RLPR_HW", "RLPR_HW", "RLPR_HW", "RLPR_HW"],
            "unit": ["I15", "I15", "I15", "I15"],
        }
    )

    gdppc_eu = pd.DataFrame(
        {
            "geo": [DE_GEO, DE_GEO, other_geo, other_geo],
            "time": [START_YEAR, END_YEAR, START_YEAR, END_YEAR],
            "value": [100.0, 105.0, 108.0, 115.0],
            "na_item": ["B1GQ", "B1GQ", "B1GQ", "B1GQ"],
            "unit": ["CP_PPS_EU27_2020_HAB"] * 4,
        }
    )

    hours_eu = pd.DataFrame(
        {
            "geo": [DE_GEO, DE_GEO, other_geo, other_geo],
            "time": [START_YEAR, END_YEAR, START_YEAR, END_YEAR],
            "value": [39.0, 38.5, 37.5, 37.0],
            "sex": [TOTAL_SEX, TOTAL_SEX, TOTAL_SEX, TOTAL_SEX],
            "age": [BASELINE_AGE] * 4,
            "worktime": ["TOTAL"] * 4,
            "wstatus": ["EMP"] * 4,
            "nace_r2": ["TOTAL"] * 4,
        }
    )

    got = build_eu_panel_master(
        panel=panel,
        prod_eu=prod_eu,
        gdppc_eu=gdppc_eu,
        hours_eu=hours_eu,
    )

    exp = pd.DataFrame(
        {
            "geo": [DE_GEO, DE_GEO, other_geo, other_geo],
            "time": [START_YEAR, END_YEAR, START_YEAR, END_YEAR],
            "sex": [TOTAL_SEX, TOTAL_SEX, TOTAL_SEX, TOTAL_SEX],
            "age": [BASELINE_AGE, BASELINE_AGE, BASELINE_AGE, BASELINE_AGE],
            "is_germany": [True, True, False, False],
            "highlight": ["Germany", "Germany", "Other EU27", "Other EU27"],
            "pt_share": [22.0, 20.0, 12.0, 10.0],
            "inv_within_pt": [30.0, 25.0, 18.0, 15.0],
            "ft_share_of_emp": [78.0, 80.0, 88.0, 90.0],
            "vol_pt_share_of_emp": [15.4, 15.0, 9.8, 8.5],
            "inv_pt_share_of_emp": [6.6, 5.0, 2.2, 1.5],
            "emp_rate_pop": [70.0, 72.0, 78.0, 80.0],
            "unemp_pop": [5.0, 4.0, 4.0, 3.0],
            "unemp_rate_lf": [6.0, 5.0, 5.0, 4.0],
            "inactive_pop": [25.0, 24.0, 18.0, 17.0],
            "prod_hw_i15": [95.0, 102.0, 100.0, 110.0],
            "gdppc_pps": [100.0, 105.0, 108.0, 115.0],
            "usual_hours": [39.0, 38.5, 37.5, 37.0],
        }
    )

    got = got.sort_values(["geo", "time"]).reset_index(drop=True)
    exp = exp.sort_values(["geo", "time"]).reset_index(drop=True)

    assert_frame_equal(got, exp)
