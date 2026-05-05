import pandas as pd
import pytest
from plotly.graph_objs import Figure

from saskia_epp_project.final.plot_snapshot import (
    _require_columns,
    plot_labor_status,
    plot_work_time_composition,
)

CON_3 = 3


def test_require_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame({"sex": ["T"], "share": [72.0]})

    with pytest.raises(
        ValueError, match=r"snapshot_long is missing columns: \['status'\]"
    ):
        _require_columns(data, cols=["sex", "status", "share"], name="snapshot_long")


def test_plot_labor_status() -> None:
    snapshot_long = pd.DataFrame(
        {
            "sex": ["T", "T", "T", "M", "M", "M", "F", "F", "F"],
            "status": [
                "employed",
                "unemployed",
                "inactive",
                "employed",
                "unemployed",
                "inactive",
                "employed",
                "unemployed",
                "inactive",
            ],
            "share": [72.0, 4.0, 24.0, 78.0, 6.0, 16.0, 68.0, 4.0, 28.0],
        }
    )

    got = plot_labor_status(snapshot_long)

    assert isinstance(got, Figure)
    assert len(got.data) == CON_3
    assert [trace.type for trace in got.data] == ["bar", "bar", "bar"]
    assert [trace.name for trace in got.data] == ["Employed", "Unemployed", "Inactive"]
    assert list(got.data[0].x) == ["Total", "Men", "Women"]
    assert (
        got.layout.title.text
        == "Germany's labor market status is less<br>gendered (2024, age 20-64)"
    )


def test_plot_work_time_composition() -> None:
    snapshot_long = pd.DataFrame(
        {
            "sex": ["T", "T", "T", "M", "M", "M", "F", "F", "F"],
            "category": [
                "full_time",
                "part_time_voluntary",
                "part_time_involuntary",
                "full_time",
                "part_time_voluntary",
                "part_time_involuntary",
                "full_time",
                "part_time_voluntary",
                "part_time_involuntary",
            ],
            "share": [78.0, 15.4, 6.6, 90.0, 6.0, 4.0, 70.0, 24.0, 6.0],
        }
    )

    got = plot_work_time_composition(snapshot_long)

    assert isinstance(got, Figure)
    assert len(got.data) == CON_3
    assert [trace.type for trace in got.data] == ["bar", "bar", "bar"]
    assert [trace.name for trace in got.data] == [
        "Full-time",
        "Voluntary<br>part-time",
        "Involuntary<br>part-time",
    ]
    assert list(got.data[0].x) == ["Total", "Men", "Women"]


def test_plot_labor_status_raises_for_missing_columns() -> None:
    snapshot_long = pd.DataFrame(
        {
            "sex": ["T"],
            "share": [72.0],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"snapshot_long is missing columns: \['status'\]",
    ):
        plot_labor_status(snapshot_long)


def test_plot_work_time_composition_raises_for_missing_columns() -> None:
    snapshot_long = pd.DataFrame(
        {
            "sex": ["T"],
            "share": [78.0],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"snapshot_long is missing columns: \['category'\]",
    ):
        plot_work_time_composition(snapshot_long)
