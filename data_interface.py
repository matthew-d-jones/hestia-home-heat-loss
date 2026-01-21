import math
from datetime import datetime, timedelta, time
from pathlib import Path

import pandas as pd
import streamlit as st

from calculations import calculate_heat_loss

TIMESTAMP_COLUMN = "timestamp"
TEMPERATURE_COLUMN = "temperature"
HEAT_LOSS_COLUMN = "Heat Loss (kWh)"
DESIGN_GROUND_TEMPERATURE = (
    10.0  # degrees C TODO change this to use value from interface
)
WATTS_TO_KILOWATTS = 0.001


@st.cache_data
def _get_temperature_data() -> pd.DataFrame:
    temperature_data = pd.read_csv(Path("data") / "nottingham_temperatures.csv")
    temperature_data = temperature_data.set_index(TIMESTAMP_COLUMN)
    temperature_data = temperature_data.drop("Unnamed: 0", axis=1)
    temperature_data = temperature_data.set_index(
        pd.to_datetime(temperature_data.index)
    )
    return temperature_data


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
            cost_per_kwh = st.number_input(label="Cost per kWh (p)", value=5.79)
        with col2:
            heating_system_efficiency = st.number_input(
                label="Heating system efficiency (SCOP)", value=0.9
            )
        with col3:
            min_day_temperature = st.number_input(
                label="Minimum day temperature (degrees C)", value=18
            )
        with col4:
            min_night_temperature = st.number_input(
                label="Minimum night temperature (degrees C)", value=15
            )

        def _calculate_heat_loss(row: pd.Series) -> float:
            timestamp = row.name.to_pydatetime().time()  # type: ignore
            target_temperature = (
                min_day_temperature
                if time(6, 0) < timestamp < time(22, 0)
                else min_night_temperature
            )
            delta_t = target_temperature - float(row.iloc[0])
            if delta_t <= 0.0:
                return 0
            total_heat_loss, _, _, _ = calculate_heat_loss(
                float(row.iloc[0]), float(target_temperature), DESIGN_GROUND_TEMPERATURE
            )
            return total_heat_loss

        time_filtered_temperature_data[HEAT_LOSS_COLUMN] = (
            time_filtered_temperature_data.apply(_calculate_heat_loss, axis=1)
        )
        required_total_kwh = (
            time_filtered_temperature_data[HEAT_LOSS_COLUMN].sum() * WATTS_TO_KILOWATTS
        ) / heating_system_efficiency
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
