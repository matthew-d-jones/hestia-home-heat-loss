import math
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

from calculations import calculate_heat_loss_coefficients

TIMESTAMP_COLUMN = "timestamp"
TEMPERATURE_COLUMN = "temperature"
DESIGN_GROUND_TEMPERATURE = (
    10.0  # degrees C TODO change this to use value from interface
)
WATTS_TO_KILOWATTS = 0.001
HISTORICAL_COST_SETTINGS = {
    "cost_per_kwh": ("historical_cost_per_kwh", 5.79),
    "heating_system_efficiency": ("historical_heating_system_efficiency", 0.9),
    "min_day_temperature": ("historical_min_day_temperature", 18.0),
    "min_night_temperature": ("historical_min_night_temperature", 15.0),
}
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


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
    min_day_temperature: float,
    min_night_temperature: float,
    heating_system_efficiency: float,
) -> float:
    temperatures = temperature_data[TEMPERATURE_COLUMN].astype(float)
    timestamps = pd.DatetimeIndex(temperatures.index)
    minute_of_day = (
        timestamps.hour * 60
        + timestamps.minute
        + timestamps.second / 60
        + timestamps.microsecond / 60_000_000
    )
    is_daytime = (minute_of_day > 6 * 60) & (minute_of_day < 22 * 60)
    target_temperatures = pd.Series(
        min_night_temperature, index=timestamps, dtype="float64"
    ).where(~is_daytime, min_day_temperature)

    delta_t_air = target_temperatures - temperatures
    heat_loss = (
        delta_t_air * air_loss_coefficient
        + (target_temperatures - DESIGN_GROUND_TEMPERATURE) * ground_loss_coefficient
    ).where(delta_t_air > 0.0, 0.0)
    return float(heat_loss.sum() * WATTS_TO_KILOWATTS / heating_system_efficiency)


@st.cache_data
def _calculate_average_yearly_cost_for_data(
    temperature_data: pd.DataFrame,
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float,
    min_night_temperature: float,
    heating_system_efficiency: float,
    cost_per_kwh: float,
) -> float:
    if not isinstance(temperature_data.index, pd.DatetimeIndex):
        raise TypeError("Historical temperature data must have a datetime index.")

    annual_costs = [
        _calculate_required_total_kwh_for_data(
            yearly_temperature_data,
            air_loss_coefficient,
            ground_loss_coefficient,
            min_day_temperature,
            min_night_temperature,
            heating_system_efficiency,
        )
        * cost_per_kwh
        / 100
        for _, yearly_temperature_data in temperature_data.groupby(
            temperature_data.index.year
        )
    ]
    if not annual_costs:
        raise ValueError("Historical temperature data contains no yearly records.")
    return sum(annual_costs) / len(annual_costs)


def _persist_data_setting(widget_key: str, setting_key: str) -> None:
    st.session_state[setting_key] = st.session_state[widget_key]


def _get_historical_cost_setting(name: str) -> float:
    setting_key, default_value = HISTORICAL_COST_SETTINGS[name]
    return float(st.session_state.get(setting_key, default_value))


def calculate_average_yearly_cost(
    air_loss_coefficient: float, ground_loss_coefficient: float
) -> float:
    return _calculate_average_yearly_cost_for_data(
        _get_temperature_data(),
        air_loss_coefficient,
        ground_loss_coefficient,
        _get_historical_cost_setting("min_day_temperature"),
        _get_historical_cost_setting("min_night_temperature"),
        _get_historical_cost_setting("heating_system_efficiency"),
        _get_historical_cost_setting("cost_per_kwh"),
    )


@st.cache_data
def _calculate_required_total_kwh(
    selected_date_range: tuple[datetime, datetime],
    air_loss_coefficient: float,
    ground_loss_coefficient: float,
    min_day_temperature: float,
    min_night_temperature: float,
    heating_system_efficiency: float,
) -> float:
    temperature_data = _get_temperatures_in_date_range(selected_date_range)
    return _calculate_required_total_kwh_for_data(
        temperature_data,
        air_loss_coefficient,
        ground_loss_coefficient,
        min_day_temperature,
        min_night_temperature,
        heating_system_efficiency,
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
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            setting_key, default_value = HISTORICAL_COST_SETTINGS["cost_per_kwh"]
            cost_per_kwh = st.number_input(
                label="Cost per kWh (p)",
                value=float(st.session_state.get(setting_key, default_value)),
                key="_data_cost_per_kwh",
                on_change=_persist_data_setting,
                args=("_data_cost_per_kwh", setting_key),
            )
        with col2:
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
        with col3:
            setting_key, default_value = HISTORICAL_COST_SETTINGS["min_day_temperature"]
            min_day_temperature = st.number_input(
                label="Minimum day temperature (degrees C)",
                value=float(st.session_state.get(setting_key, default_value)),
                key="_data_min_day_temperature",
                on_change=_persist_data_setting,
                args=("_data_min_day_temperature", setting_key),
            )
        with col4:
            setting_key, default_value = HISTORICAL_COST_SETTINGS[
                "min_night_temperature"
            ]
            min_night_temperature = st.number_input(
                label="Minimum night temperature (degrees C)",
                value=float(st.session_state.get(setting_key, default_value)),
                key="_data_min_night_temperature",
                on_change=_persist_data_setting,
                args=("_data_min_night_temperature", setting_key),
            )

        air_loss_coefficient, ground_loss_coefficient = (
            calculate_heat_loss_coefficients()
        )
        required_total_kwh = _calculate_required_total_kwh(
            selected_date_range,
            air_loss_coefficient,
            ground_loss_coefficient,
            min_day_temperature,
            min_night_temperature,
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
