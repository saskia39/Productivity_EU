# Part-time Work and Productivity in Europe


![MIT license](https://img.shields.io/github/license/OpenSourceEconomics/econ-project-templates)
[![Documentation Status](https://readthedocs.org/projects/econ-project-templates/badge/?version=stable)](https://econ-project-templates.readthedocs.io/en/stable/)
[![image](https://github.com/iame-uni-bonn/final-project-saskiaschtz/actions/workflows/main.yml/badge.svg)](https://github.com/iame-uni-bonn/final-project-saskiaschtz/actions/workflows/main.yml)
[![pre-commit.ci status](https://results.pre-commit.ci/badge/github/OpenSourceEconomics/econ-project-templates/main.svg)](https://results.pre-commit.ci/latest/github/OpenSourceEconomics/econ-project-templates/main)

This project studies how part-time employment relates to productivity and labor market
outcomes across European countries, with a particular focus on Germany. It is motivated
by a current policy debate claiming that reducing part-time work would increase economic
performance.

The project builds a fully reproducible research pipeline that:

- downloads and cleans [Eurostat data](https://ec.europa.eu/eurostat/databrowser/explore/all/popul?sort=category&lang=en&subtheme=labour.employ&display=list),
- constructs cross-country datasets for 2024 and panel datasets for 2009–2024,
- creates descriptive figures on part-time work, hours, productivity, GDP per capita,
  and inactivity,
- estimates panel regressions with country and year fixed effects,
- compiles the final paper automatically.

## Research Question

The central question is whether a higher share of part-time employment is systematically
associated with weaker economic outcomes, especially lower productivity. A key point of
the project is that part-time work may affect not only hours worked per employee, but
also labor market participation more broader.

## Data

The analysis uses annual [Eurostat data](https://ec.europa.eu/eurostat/databrowser/explore/all/popul?sort=category&lang=en&subtheme=labour.employ&display=list), including labor market and macro-level
indicators for European countries:

- part-time employment shares,
- usual weekly hours,
- labor productivity per hour,
- GDP per capita,
- inactivity.

> [!WARNING]
> An internet connection is required for a full fresh build of the project, because the
> raw data are downloaded from Eurostat. If the data have not been downloaded and cached
> yet, commands such as `pixi run pytask` will need internet access.

## Quick Start

1. **Install [Pixi](https://pixi.sh/)** (our only prerequisite).
1. **Clone this repository**.
1. **Run and view the results**:

```bash
# Run the tests
pixi run pytest

# Run the full project pipeline
pixi run pytask

# View the research paper in your browser
pixi run view-paper

```

These commands automatically handle environment setup, data cleaning, analysis, and
launching the output servers.

## Documentation

This project is based on
[econ-project-templates.readthedocs.io](https://econ-project-templates.readthedocs.io/),
which provide a reproducible workflow for economic research. 
If you run into any trouble in starting the project go through the steps of "Preparing your system" 
and "How to get started on a second machine" on this [website](https://econ-project-templates.readthedocs.io/en/stable/). 
