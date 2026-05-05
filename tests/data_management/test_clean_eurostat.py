import pandas as pd
from pandas.testing import assert_frame_equal

from saskia_epp_project.data_management.clean_eurostat import (
    _get_year_columns,
    _rename_geo_column,
    _wide_to_long,
    clean_eurostat_wide_to_long,
)


def test_clean_eurostat_wide_to_long() -> None:
    data = pd.DataFrame(
        {
            "geo\\TIME_PERIOD": ["DE", "FR"],
            "unit": ["PC", "PC"],
            "sex": ["T", "T"],
            "2023": ["10.0", ":"],
            "2024": ["", "20.5"],
        }
    )

    got = clean_eurostat_wide_to_long(data).reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "geo": ["DE", "FR"],
            "unit": ["PC", "PC"],
            "sex": ["T", "T"],
            "time": [2023, 2024],
            "value": [10.0, 20.5],
        }
    )

    assert_frame_equal(got, exp)


def test_rename_geo_column() -> None:
    data = pd.DataFrame(
        {
            "geo\\TIME_PERIOD": ["DE", "FR"],
            "2024": [1.0, 2.0],
        }
    )

    got = _rename_geo_column(data)

    assert "geo" in got.columns
    assert "geo\\TIME_PERIOD" not in got.columns

    exp = pd.DataFrame(
        {
            "geo": ["DE", "FR"],
            "2024": [1.0, 2.0],
        }
    )

    assert_frame_equal(got, exp)


def test_wide_to_long() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "unit": ["PC"],
            "2021": ["2.0"],
            "2022": ["1.5"],
            "2023": [":"],
            "2024": [""],
        }
    )

    got = _wide_to_long(data).reset_index(drop=True)

    exp = pd.DataFrame(
        {
            "geo": ["DE", "DE"],
            "unit": ["PC", "PC"],
            "time": [2021, 2022],
            "value": [2.0, 1.5],
        }
    )

    assert_frame_equal(got, exp)


def test_get_year_columns() -> None:
    data = pd.DataFrame(
        columns=["geo", "sex", "2022", " 2023 ", "abc", "20", 2024, 10.75, "value"]
    )

    got = _get_year_columns(data)

    exp = ["2022", " 2023 ", 2024]

    assert got == exp
