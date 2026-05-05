from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest
from pandas.testing import assert_frame_equal

from saskia_epp_project.data_management.eurostat_api import download_eurostat


def test_download_eurostat_reads_from_cache_if_cache_exists(tmp_path: Path) -> None:
    expected = pd.DataFrame({"geo": ["DE"], "2024": [12.3]})

    cache_path = tmp_path / "raw" / "lfsa_eppga.pickle"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    expected.to_pickle(cache_path)

    with patch(
        "saskia_epp_project.data_management.eurostat_api.eurostat.get_data_df"
    ) as mock_get_data_df:
        got = download_eurostat(
            code="lfsa_eppga",
            filter_pars={"geo": ["DE"]},
            cache_path=cache_path,
        )

    assert_frame_equal(got, expected)
    mock_get_data_df.assert_not_called()


def test_download_eurostat_downloads_and_caches_data(tmp_path: Path) -> None:
    expected = pd.DataFrame({"geo": ["DE", "FR"], "2024": [12.3, 15.1]})
    cache_path = tmp_path / "raw" / "lfsa_eppga.pickle"

    with patch(
        "saskia_epp_project.data_management.eurostat_api.eurostat.get_data_df",
        return_value=expected,
    ) as mock_get_data_df:
        got = download_eurostat(
            code="lfsa_eppga",
            filter_pars={"geo": ["DE", "FR"]},
            cache_path=cache_path,
        )

    assert_frame_equal(got, expected)
    assert_frame_equal(pd.read_pickle(cache_path), expected)

    mock_get_data_df.assert_called_once_with(
        "lfsa_eppga",
        flags=False,
        filter_pars={"geo": ["DE", "FR"]},
        verbose=True,
    )


@pytest.mark.parametrize(
    ("api_return", "error_message"),
    [
        (None, r"Eurostat returned None \(code=lfsa_eppga\)\."),
        (pd.DataFrame(), r"Eurostat returned empty data \(code=lfsa_eppga\)\."),
    ],
)
def test_download_eurostat_raises_valueerror_for_invalid_api_response(
    tmp_path: Path,
    api_return,
    error_message: str,
) -> None:
    cache_path = tmp_path / "raw" / "lfsa_eppga.pickle"

    with (
        patch(
            "saskia_epp_project.data_management.eurostat_api.eurostat.get_data_df",
            return_value=api_return,
        ),
        pytest.raises(ValueError, match=error_message),
    ):
        download_eurostat(
            code="lfsa_eppga",
            filter_pars={"geo": ["DE"]},
            cache_path=cache_path,
        )
