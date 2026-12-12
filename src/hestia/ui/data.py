import math
from collections.abc import Iterable
from datetime import datetime, time, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

from hestia.calculations.energy_costs import (
    ThermostatRange,
    calculate_required_total_kwh,
    validate_thermostat_ranges,
)
from hestia.calculations.energy_costs import (
    calculate_average_yearly_cost as calculate_average_yearly_cost_for_data,
)
from hestia.calculations.heat_loss import calculate_heat_loss_coefficients

TIMESTAMP_COLUMN = "timestamp"
HISTORICAL_COST_SETTINGS = {
    "cost_per_kwh": ("historical_cost_per_kwh", 7.82),
    "heating_system_efficiency": ("historical_heating_system_efficiency", 0.9),
}
DEFAULT_THERMOSTAT_RANGES = (
    ThermostatRange(time(6, 0), time(22, 0), 18.0),
    ThermostatRange(time(22, 0), time(6, 0), 15.0),
)
DATA_DIR = Path(__file__).resolve().parents[3] / "data"


@st.cache_data
def _get_temperature_data() -> pd.DataFrame:
    temperature_data = pd.read_csv(DATA_DIR / "nottingham_temperatures.csv")
    temperature_data = temperature_data.set_index(TIMESTAMP_COLUMN)
    temperature_data = temperature_data.drop("Unnamed: 0", axis=1)
    temperature_data = temperature_data.set_index(
        pd.to_datetime(temperature_data.index)
    )
    return temperature_data


def _calculate_required_total_kwh_for_data(
    temperature_data: pd.DataFrame,
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float | Iterable[object] | None = None,
    min_night_temperature: float | None = None,
    heating_system_efficiency: float | None = None,
    *,
    temperature_ranges: Iterable[object] | None = None,
    time_ranges: Iterable[object] | None = None,
    thermostat_ranges: Iterable[object] | None = None,
) -> float:
    supplied_ranges = (
        temperature_ranges
        if temperature_ranges is not None
        else time_ranges
        if time_ranges is not None
        else thermostat_ranges
    )
    if supplied_ranges is None and not isinstance(min_day_temperature, (int, float)):
        supplied_ranges = min_day_temperature
        if isinstance(min_night_temperature, (int, float)):
            heating_system_efficiency = float(min_night_temperature)
        min_day_temperature = None
        min_night_temperature = None
    return calculate_required_total_kwh(
        temperature_data,
        air_loss_coefficient,
        ground_loss_coefficient,
        min_day_temperature,
        min_night_temperature,
        heating_system_efficiency,
        temperature_ranges=supplied_ranges,
    )


@st.cache_data
def _calculate_average_yearly_cost_for_data(
    temperature_data: pd.DataFrame,
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float | Iterable[object] | None = None,
    min_night_temperature: float | None = None,
    heating_system_efficiency: float | None = None,
    cost_per_kwh: float | None = None,
    *,
    temperature_ranges: Iterable[object] | None = None,
    time_ranges: Iterable[object] | None = None,
    thermostat_ranges: Iterable[object] | None = None,
) -> float:
    supplied_ranges = (
        temperature_ranges
        if temperature_ranges is not None
        else time_ranges
        if time_ranges is not None
        else thermostat_ranges
    )
    if supplied_ranges is None and not isinstance(min_day_temperature, (int, float)):
        supplied_ranges = min_day_temperature
        positional_cost = (
            float(heating_system_efficiency)
            if isinstance(heating_system_efficiency, (int, float))
            else None
        )
        if isinstance(min_night_temperature, (int, float)):
            heating_system_efficiency = float(min_night_temperature)
        if positional_cost is not None:
            cost_per_kwh = positional_cost
        min_day_temperature = None
        min_night_temperature = None
    return calculate_average_yearly_cost_for_data(
        temperature_data,
        air_loss_coefficient,
        ground_loss_coefficient,
        min_day_temperature,
        min_night_temperature,
        heating_system_efficiency,
        cost_per_kwh,
        temperature_ranges=supplied_ranges,
    )


def _persist_data_setting(widget_key: str, setting_key: str) -> None:
    st.session_state[setting_key] = st.session_state[widget_key]


def _add_thermostat_range() -> None:
    ranges = list(
        st.session_state.get(
            "historical_temperature_ranges",
            DEFAULT_THERMOSTAT_RANGES,
        )
    )
    ranges.append(ThermostatRange(time(0, 0), time(0, 0), 18.0))
    st.session_state["historical_temperature_ranges"] = tuple(ranges)


def _remove_thermostat_range(index: int) -> None:
    ranges = list(
        st.session_state.get(
            "historical_temperature_ranges",
            DEFAULT_THERMOSTAT_RANGES,
        )
    )
    if len(ranges) > 1:
        ranges.pop(index)
    st.session_state["historical_temperature_ranges"] = tuple(ranges)


def _get_historical_cost_setting(name: str) -> float:
    setting_key, default_value = HISTORICAL_COST_SETTINGS[name]
    return float(st.session_state.get(setting_key, default_value))


def _get_historical_thermostat_ranges() -> tuple[ThermostatRange, ...]:
    ranges = st.session_state.get(
        "historical_temperature_ranges",
        DEFAULT_THERMOSTAT_RANGES,
    )
    return validate_thermostat_ranges(ranges)


def calculate_average_yearly_cost(
    air_loss_coefficient: float, ground_loss_coefficient: float
) -> float:
    return _calculate_average_yearly_cost_for_data(
        _get_temperature_data(),
        air_loss_coefficient,
        ground_loss_coefficient,
        temperature_ranges=_get_historical_thermostat_ranges(),
        heating_system_efficiency=_get_historical_cost_setting(
            "heating_system_efficiency"
        ),
        cost_per_kwh=_get_historical_cost_setting("cost_per_kwh"),
    )


@st.cache_data
def _calculate_required_total_kwh(
    selected_date_range: tuple[datetime, datetime],
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    temperature_ranges: tuple[ThermostatRange, ...],
    heating_system_efficiency: float,
) -> float:
    temperature_data = _get_temperatures_in_date_range(selected_date_range)
    return _calculate_required_total_kwh_for_data(
        temperature_data,
        air_loss_coefficient,
        ground_loss_coefficient,
        temperature_ranges=temperature_ranges,
        heating_system_efficiency=heating_system_efficiency,
    )


@st.fragment
def data_ui():
    start_date = datetime(2009, 1, 1)
    end_date = datetime(2024, 12, 31)

    with st.expander("Data", expanded=False):
        selected_date_range = st.slider(
            "Select a date range",
            min_value=start_date,
            max_value=end_date,
            value=(start_date, start_date + timedelta(days=365)),
            step=timedelta(days=1),
        )
        time_filtered_temperature_data = _get_temperatures_in_date_range(
            selected_date_range
        )
        plottable_temperature_data = _subsample(time_filtered_temperature_data)
        st.line_chart(
            plottable_temperature_data,
            x_label="Datetime",
            y_label="Temperature in Nottingham (degrees C)",
        )
        cost_col, efficiency_col = st.columns(2)
        with cost_col:
            setting_key, default_value = HISTORICAL_COST_SETTINGS["cost_per_kwh"]
            cost_per_kwh = st.number_input(
                label="Cost per kWh (p)",
                value=float(st.session_state.get(setting_key, default_value)),
                key="_data_cost_per_kwh",
                on_change=_persist_data_setting,
                args=("_data_cost_per_kwh", setting_key),
            )
        with efficiency_col:
            setting_key, default_value = HISTORICAL_COST_SETTINGS[
                "heating_system_efficiency"
            ]
            heating_system_efficiency = st.number_input(
                label="Heating system efficiency (SCOP)",
                value=float(st.session_state.get(setting_key, default_value)),
                key="_data_heating_system_efficiency",
                on_change=_persist_data_setting,
                args=("_data_heating_system_efficiency", setting_key),
            )

        st.subheader("Thermostat schedule")
        ranges = list(
            st.session_state.get(
                "historical_temperature_ranges",
                DEFAULT_THERMOSTAT_RANGES,
            )
        )
        for index, range_value in enumerate(ranges):
            start_col, end_col, temperature_col, remove_col = st.columns([2, 2, 2, 1])
            with start_col:
                start_time = st.time_input(
                    f"Start time {index + 1}",
                    value=range_value.start_time,
                    key=f"_data_thermostat_start_{index}",
                    step=60,
                )
            with end_col:
                end_time = st.time_input(
                    f"End time {index + 1}",
                    value=range_value.end_time,
                    key=f"_data_thermostat_end_{index}",
                    step=60,
                )
            with temperature_col:
                temperature = st.number_input(
                    f"Temperature {index + 1} (degrees C)",
                    value=float(range_value.temperature),
                    key=f"_data_thermostat_temperature_{index}",
                )
            with remove_col:
                st.button(
                    "Remove",
                    key=f"_data_remove_thermostat_range_{index}",
                    on_click=_remove_thermostat_range,
                    args=(index,),
                    disabled=len(ranges) <= 1,
                )
            ranges[index] = ThermostatRange(
                start_time=start_time,
                end_time=end_time,
                temperature=float(temperature),
            )

        add_col, _ = st.columns([1, 3])
        with add_col:
            st.button(
                "Add time range",
                key="_data_add_thermostat_range",
                on_click=_add_thermostat_range,
            )

        st.session_state["historical_temperature_ranges"] = tuple(ranges)
        try:
            thermostat_ranges = validate_thermostat_ranges(ranges)
        except ValueError as error:
            st.error(str(error))
            return

        air_loss_coefficient, ground_loss_coefficient = (
            calculate_heat_loss_coefficients(
                st.session_state.materials,
                st.session_state.rooms,
            )
        )
        required_total_kwh = _calculate_required_total_kwh(
            selected_date_range,
            air_loss_coefficient,
            ground_loss_coefficient,
            thermostat_ranges,
            heating_system_efficiency,
        )
        total_cost = required_total_kwh * cost_per_kwh
        st.text(f"Total Cost for period = £{total_cost / 100:.2f}")


@st.cache_data
def _subsample(time_filtered_temperature_data: pd.DataFrame) -> pd.DataFrame:
    # Subsample data to avoid trying to plot too many points
    max_points = 500
    if time_filtered_temperature_data.size > max_points:
        return time_filtered_temperature_data.iloc[
            :: math.floor(time_filtered_temperature_data.size / max_points), :
        ]
    return time_filtered_temperature_data


@st.cache_data
def _get_temperatures_in_date_range(
    selected_date_range: tuple[datetime, datetime],
) -> pd.DataFrame:
    temperature_data = _get_temperature_data()
    time_filtered_temperature_data = temperature_data.loc[
        selected_date_range[0] : selected_date_range[1]
    ]
    return time_filtered_temperature_data
