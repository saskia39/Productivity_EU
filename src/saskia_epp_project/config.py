"""All the general configuration of the project."""

from pathlib import Path

import plotly.io as pio

pio.templates.default = "plotly_white+presentation"

SRC: Path = Path(__file__).parent.resolve()
ROOT: Path = SRC.joinpath("..", "..").resolve()

BLD: Path = ROOT.joinpath("bld").resolve()


DOCUMENTS: Path = ROOT.joinpath("documents").resolve()

BASELINE_AGE = "Y20-64"
BASELINE_SEX = ["T", "M", "F"]

START_YEAR = 2009
END_YEAR = 2024

EU27_GEOS = [
    "AT",
    "BE",
    "BG",
    "HR",
    "CY",
    "CZ",
    "DK",
    "EE",
    "FI",
    "FR",
    "DE",
    "EL",
    "HU",
    "IE",
    "IT",
    "LV",
    "LT",
    "LU",
    "MT",
    "NL",
    "PL",
    "PT",
    "RO",
    "SK",
    "SI",
    "ES",
    "SE",
]
