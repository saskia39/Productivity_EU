import pandas as pd
import pytest
from plotly.graph_objs import Figure
from plotly.subplots import make_subplots

from saskia_epp_project.final.plot_eu_2024_panel import (
    GERMANY_CODE,
    PCT_TOTAL,
    _add_scatter_panel,
    _require_columns,
    plot_eu_2024_panel,
)

CON_2 = 2
CON_4 = 4
CON_8 = 8


def test_require_columns_raises_for_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE"],
            "pt_share": [20.0],
            "usual_hours": [38.5],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"df is missing columns: \['prod_hw_i15', 'gdppc_pps', 'inactive_pop'\]",
    ):
        _require_columns(
            data,
            cols=[
                "geo",
                "pt_share",
                "usual_hours",
                "prod_hw_i15",
                "gdppc_pps",
                "inactive_pop",
            ],
            name="df",
        )


def test_add_scatter_panel_adds_other_and_germany_traces() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "FR", "IT"],
            "pt_share": [20.0, 10.0, 14.0],
            "usual_hours": [38.5, 37.0, 38.0],
        }
    )

    fig = make_subplots(rows=1, cols=1)

    _add_scatter_panel(
        fig=fig,
        df=data,
        y_col="usual_hours",
        row=1,
        col=1,
    )

    assert isinstance(fig, Figure)
    assert len(fig.data) == CON_2

    other_trace = fig.data[0]
    germany_trace = fig.data[1]

    assert other_trace.type == "scatter"
    assert germany_trace.type == "scatter"

    assert list(other_trace.x) == [10.0, 14.0]
    assert list(other_trace.y) == [37.0, 38.0]

    assert list(germany_trace.x) == [20.0]
    assert list(germany_trace.y) == [38.5]
    assert list(germany_trace.text) == ["DE"]


def test_plot_eu_2024_panel() -> None:
    data = pd.DataFrame(
        {
            "geo": ["DE", "FR", "IT"],
            "pt_share": [20.0, 10.0, 14.0],
            "usual_hours": [38.5, 37.0, 38.0],
            "prod_hw_i15": [102.0, 110.0, 106.0],
            "gdppc_pps": [105.0, 115.0, 109.0],
            "inactive_pop": [24.0, 17.0, 19.0],
        }
    )

    got = plot_eu_2024_panel(data)

    assert isinstance(got, Figure)
    assert len(got.data) == CON_8
    assert all(trace.type == "scatter" for trace in got.data)
    assert got.layout.title.text == "Part-time share and economic outcomes"

    subplot_titles = [annotation.text for annotation in got.layout.annotations]
    assert subplot_titles == [
        "Usual weekly hours",
        "Labor productivity per hour (2015=100)",
        "GDP per capita (PPS)",
        "Inactivity (% of population)",
    ]

    assert list(got.layout.xaxis.range) == [0, PCT_TOTAL]
    assert got.layout.xaxis4.title.text == "Part-time share (%)"

    germany_traces = [
        trace for trace in got.data if list(getattr(trace, "text", []) or []) == ["DE"]
    ]
    other_traces = [trace for trace in got.data if trace not in germany_traces]

    assert len(germany_traces) == CON_4
    assert len(other_traces) == CON_4


def test_plot_eu_2024_panel_raises_for_missing_columns() -> None:
    data = pd.DataFrame(
        {
            "geo": [GERMANY_CODE],
            "pt_share": [20.0],
            "usual_hours": [38.5],
            "prod_hw_i15": [102.0],
        }
    )

    with pytest.raises(
        ValueError,
        match=r"df is missing columns: \['gdppc_pps', 'inactive_pop'\]",
    ):
        plot_eu_2024_panel(data)
