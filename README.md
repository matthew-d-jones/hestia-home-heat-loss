# Hestia

[![GitHub Actions CI](https://github.com/matthew-d-jones/hestia-home-heat-loss/actions/workflows/ci.yml/badge.svg)](https://github.com/matthew-d-jones/hestia-home-heat-loss/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/matthew-d-jones/hestia-home-heat-loss)](https://github.com/matthew-d-jones/hestia-home-heat-loss/blob/HEAD/LICENSE)

Named for the Greek goddess of the hearth and home, Hestia calculates heat loss for houses.

Install uv https://docs.astral.sh/uv/

and then run the application with
```commandline
uv run streamlit run src/Home.py
```

uv will automatically pull dependencies and set up a virtual environment as part of executing this command.

The app is also hosted here: https://hestia-home-heat-loss.streamlit.app/

## File structure

```text
src/
  Home.py                 Streamlit application entry point
  pages/                  Streamlit multi-page application pages
  hestia/
    calculations/         Heat-loss and energy-cost calculations
    data/                 Historical weather loading and transformation
    domain/               Building, room, surface, and material models
    improvements/         Home-improvement snapshots and change tracking
    persistence/          Session serialization and legacy migration
    ui/                   Streamlit widgets and chart components
    initial_data.py       Default materials and building configuration
tests/                    Automated unit and Streamlit tests
data/                     Historical weather data used by the application
```

The `src/hestia` package separates domain models and calculations from
Streamlit-specific code. Modules in the top level of `src` remain as
backward-compatible imports while existing users migrate to the
`hestia` package.

This project is licensed under the BSD 2-Clause License. See [LICENSE](LICENSE).
