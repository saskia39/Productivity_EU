import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from saskia_epp_project.data_management.eurostat_panel import (
    _add_derived_columns,
    _panel_keys,
    _prepare_employment,
    _prepare_involuntary_part_time,
    _prepare_part_time_share,
    _prepare_unemployment,
    _require_columns,
    build_baseline_panel,
)


def test_panel_keys() -> None:
    got = _panel_keys()
    exp = ["geo", "time", "sex", "age"]

    assert got == exp


def test_require_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
        }
    )

    with pytest.raises(ValueError, match="test_df is missing columns"):
        _require_columns(data, cols=["geo", "time", "sex", "age"], name="test_df")


def test_prepare_employment() -> None:
    keys = _panel_keys()
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "value": [74.5],
            "unit": ["PC"],
        }
    )

    got = _prepare_employment(data, keys)

    exp = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "emp_rate_pop": [74.5],
        }
    )

    assert_frame_equal(got, exp)


def test_prepare_unemployment() -> None:
    keys = _panel_keys()
    data = pd.DataFrame(
        {
            "geo": ["DE", "DE"],
            "time": [2024, 2024],
            "sex": ["T", "T"],
            "age": ["Y20-64", "Y20-64"],
            "unit": ["PC_POP", "PC_ACT"],
            "value": [5.0, 6.5],
        }
    )

    got_pop, got_rate = _prepare_unemployment(data, keys)

    exp_pop = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "unemp_pop": [5.0],
        }
    )

    exp_rate = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "unemp_rate_lf": [6.5],
        }
    )

    assert_frame_equal(got_pop.reset_index(drop=True), exp_pop)
    assert_frame_equal(got_rate.reset_index(drop=True), exp_rate)


def test_prepare_part_time_share() -> None:
    keys = _panel_keys()
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "value": [22.0],
        }
    )

    got = _prepare_part_time_share(data, keys)

    exp = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "pt_share": [22.0],
        }
    )

    assert_frame_equal(got, exp)


def test_prepare_involuntary_part_time() -> None:
    keys = _panel_keys()
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "value": [30.0],
        }
    )

    got = _prepare_involuntary_part_time(data, keys)

    exp = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "inv_within_pt": [30.0],
        }
    )

    assert_frame_equal(got, exp)


def test_add_derived_columns() -> None:
    data = pd.DataFrame(
        {
            "emp_rate_pop": [70.0],
            "unemp_pop": [5.0],
            "pt_share": [20.0],
            "inv_within_pt": [25.0],
        }
    )

    got = _add_derived_columns(data)

    exp = pd.DataFrame(
        {
            "emp_rate_pop": [70.0],
            "unemp_pop": [5.0],
            "pt_share": [20.0],
            "inv_within_pt": [25.0],
            "inactive_pop": [25.0],
            "inv_pt_share_of_emp": [5.0],
            "vol_pt_share_of_emp": [15.0],
            "ft_share_of_emp": [80.0],
        }
    )

    assert_frame_equal(got, exp)


def test_build_baseline_panel() -> None:
    lfsi_emp = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "value": [70.0],
        }
    )

    une_rt = pd.DataFrame(
        {
            "geo": ["DE", "DE"],
            "time": [2024, 2024],
            "sex": ["T", "T"],
            "age": ["Y20-64", "Y20-64"],
            "unit": ["PC_POP", "PC_ACT"],
            "value": [5.0, 6.0],
        }
    )

    lfsa_eppga = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "value": [20.0],
        }
    )

    lfsa_eppgai = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "value": [25.0],
        }
    )

    got = build_baseline_panel(
        lfsi_emp=lfsi_emp,
        une_rt=une_rt,
        lfsa_eppga=lfsa_eppga,
        lfsa_eppgai=lfsa_eppgai,
    )

    exp = pd.DataFrame(
        {
            "geo": ["DE"],
            "time": [2024],
            "sex": ["T"],
            "age": ["Y20-64"],
            "emp_rate_pop": [70.0],
            "unemp_pop": [5.0],
            "unemp_rate_lf": [6.0],
            "pt_share": [20.0],
            "inv_within_pt": [25.0],
            "inactive_pop": [25.0],
            "inv_pt_share_of_emp": [5.0],
            "vol_pt_share_of_emp": [15.0],
            "ft_share_of_emp": [80.0],
        }
    )

    assert_frame_equal(got, exp)
