import pandas as pd
import pytest
from plotly.graph_objs import Figure

from saskia_epp_project.final.plot_eu_changes_2009_2024 import (
    _require_columns as require_change_columns,
)
from saskia_epp_project.final.plot_eu_changes_2009_2024 import (
    plot_dpt_vs_dprod,
)
from saskia_epp_project.final.plot_eu_usual_hours_2024 import (
    _require_columns as require_hours_columns,
)
from saskia_epp_project.final.plot_eu_usual_hours_2024 import (
    plot_eu_pt_vs_usual_hours_2024,
)

CON_2 = 2


def test_require_hours_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "pt_share": [20.0],
            "highlight": ["Germany"],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"df is missing columns: \['usual_hours'\]",
    ):
        require_hours_columns(
            data,
            cols=["geo", "pt_share", "usual_hours", "highlight"],
            name="df",
        )


def test_plot_eu_pt_vs_usual_hours_2024() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "FR", "IT"],
            "pt_share": [20.0, 10.0, 14.0],
            "usual_hours": [38.5, 37.0, 38.0],
            "highlight": ["Germany", "Other EU27", "Other EU27"],
        }
    )

    got = plot_eu_pt_vs_usual_hours_2024(data)

    assert isinstance(got, Figure)
    assert len(got.data) == CON_2
    assert [trace.type for trace in got.data] == ["scatter", "scatter"]
    assert sorted(trace.name for trace in got.data) == ["Germany", "Other EU27"]
    assert got.layout.title.text == "Part-time work is associated with lower work hours"

    total_points = sum(len(trace.x) for trace in got.data)
    assert total_points == len(data)


def test_require_change_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "d_pt_share": [-2.0],
            "highlight": ["Germany"],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"df is missing columns: \['d_prod_hw_i15'\]",
    ):
        require_change_columns(
            data,
            cols=["geo", "d_pt_share", "d_prod_hw_i15", "highlight"],
            name="df",
        )


def test_plot_dpt_vs_dprod() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "FR", "IT"],
            "d_pt_share": [-2.0, -1.0, 1.5],
            "d_prod_hw_i15": [7.0, 10.0, 4.0],
            "highlight": ["Germany", "Other EU27", "Other EU27"],
        }
    )

    got = plot_dpt_vs_dprod(data)

    assert isinstance(got, Figure)
    assert len(got.data) == CON_2
    assert [trace.type for trace in got.data] == ["scatter", "scatter"]
    assert sorted(trace.name for trace in got.data) == ["Germany", "Other EU27"]
    assert got.layout.xaxis.title.text == "Change in part-time share (%)"

    total_points = sum(len(trace.x) for trace in got.data)
    assert total_points == len(data)
