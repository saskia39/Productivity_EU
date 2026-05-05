import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from saskia_epp_project.analysis.snapshot import (
    _ensure_labor_status_columns,
    _ensure_work_time_columns,
    _require_columns,
    create_country_year_snapshot,
    snapshot_labor_status_long,
    snapshot_work_time_long,
)


def test_require_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame({"geo": ["DE"], "time": [2024]})

    with pytest.raises(ValueError, match="panel is missing columns"):
        _require_columns(data, cols=["geo", "time", "sex"], name="panel")


def test_ensure_labor_status_columns_adds_inactive_pop() -> None:
    data = pd.DataFrame(
        {
            "emp_rate_pop": [70.0],
            "unemp_pop": [5.0],
        }
    )

    got = _ensure_labor_status_columns(data)

    exp = pd.DataFrame(
        {
            "emp_rate_pop": [70.0],
            "unemp_pop": [5.0],
            "inactive_pop": [25.0],
        }
    )

    assert_frame_equal(got, exp)


def test_ensure_work_time_columns_adds_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "pt_share": [20.0],
            "inv_within_pt": [25.0],
        }
    )

    got = _ensure_work_time_columns(data)

    exp = pd.DataFrame(
        {
            "pt_share": [20.0],
            "inv_within_pt": [25.0],
            "inv_pt_share_of_emp": [5.0],
            "vol_pt_share_of_emp": [15.0],
            "ft_share_of_emp": [80.0],
        }
    )

    assert_frame_equal(got, exp)


def test_create_country_year_snapshot() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "DE", "DE", "DE", "DE", "FR"],
            "time": [2024, 2024, 2024, 2024, 2023, 2024],
            "age": ["Y20-64", "Y20-64", "Y20-64", "Y20-64", "Y20-64", "Y20-64"],
            "sex": ["T", "T", "F", "M", "T", "T"],
            "emp_rate_pop": [70.0, 74.0, 68.0, 78.0, 99.0, 88.0],
            "unemp_pop": [5.0, 3.0, 4.0, 6.0, 99.0, 2.0],
            "pt_share": [20.0, 24.0, 30.0, 10.0, 99.0, 5.0],
            "inv_within_pt": [25.0, 35.0, 20.0, 40.0, 99.0, 5.0],
        }
    )

    got = create_country_year_snapshot(data)

    exp = pd.DataFrame(
        {
            "geo": ["DE", "DE", "DE"],
            "time": [2024, 2024, 2024],
            "age": ["Y20-64", "Y20-64", "Y20-64"],
            "sex": ["F", "M", "T"],
            "emp_rate_pop": [68.0, 78.0, 72.0],
            "unemp_pop": [4.0, 6.0, 4.0],
            "inactive_pop": [28.0, 16.0, 24.0],
            "pt_share": [30.0, 10.0, 22.0],
            "ft_share_of_emp": [70.0, 90.0, 78.0],
            "vol_pt_share_of_emp": [24.0, 6.0, 15.4],
            "inv_pt_share_of_emp": [6.0, 4.0, 6.6],
        }
    )

    assert_frame_equal(got.reset_index(drop=True), exp)


def test_create_country_year_snapshot_raises_for_empty_snapshot() -> None:
    data = pd.DataFrame(
        {
            "geo": ["FR"],
            "time": [2024],
            "age": ["Y20-64"],
            "sex": ["T"],
            "emp_rate_pop": [80.0],
            "unemp_pop": [4.0],
            "pt_share": [10.0],
            "inv_within_pt": [20.0],
        }
    )

    with pytest.raises(
        ValueError, match=r"No snapshot data found for geo=DE, year=2024, age=Y20-64\."
    ):
        create_country_year_snapshot(data)


def test_snapshot_labor_status_long() -> None:
    snapshot = pd.DataFrame(
        {
            "sex": ["F", "T"],
            "emp_rate_pop": [68.0, 72.0],
            "unemp_pop": [4.0, 5.0],
            "inactive_pop": [28.0, 23.0],
        }
    )

    got = snapshot_labor_status_long(snapshot).reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "sex": ["F", "F", "F", "T", "T", "T"],
            "status": [
                "employed",
                "inactive",
                "unemployed",
                "employed",
                "inactive",
                "unemployed",
            ],
            "share": [68.0, 28.0, 4.0, 72.0, 23.0, 5.0],
        }
    )

    assert_frame_equal(got, exp)


def test_snapshot_work_time_long() -> None:
    snapshot = pd.DataFrame(
        {
            "sex": ["F", "T"],
            "ft_share_of_emp": [70.0, 80.0],
            "vol_pt_share_of_emp": [24.0, 15.0],
            "inv_pt_share_of_emp": [6.0, 5.0],
        }
    )

    got = snapshot_work_time_long(snapshot).reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "sex": ["F", "F", "F", "T", "T", "T"],
            "category": [
                "full_time",
                "part_time_involuntary",
                "part_time_voluntary",
                "full_time",
                "part_time_involuntary",
                "part_time_voluntary",
            ],
            "share": [70.0, 6.0, 24.0, 80.0, 5.0, 15.0],
        }
    )

    assert_frame_equal(got, exp)
