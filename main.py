import streamlit as st
from datetime import datetime, timedelta, time
import pandas as pd
from pathlib import Path
import math

from materials import MaterialType, Material

TIMESTAMP_COLUMN = "timestamp"
TEMPERATURE_COLUMN = "temperature"
HEAT_LOSS_COLUMN = "Heat Loss (kWh)"


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calcs")

    _main_params_ui()
    _materials_ui()
    _rooms_ui()
    _ventilation_ui()
    _data_ui()


def _materials_ui():
    # https://www.designingbuildings.co.uk/wiki/U-values
    materials = [
        Material(name="Solid Brick", type=MaterialType.WALL, u_value=2),
        Material(name="Insulated Cavity", type=MaterialType.WALL, u_value=0.2),
        Material(name="PVC Double Glazed", type=MaterialType.WINDOW, u_value=1.8),
        Material(name="PVC Triple Glazed", type=MaterialType.WINDOW, u_value=1.0),
        Material(name="Solid Timber Door", type=MaterialType.DOOR, u_value=3.0),
        Material(name="Composite Door", type=MaterialType.DOOR, u_value=1.5),
        Material(
            name="Suspended Floor", type=MaterialType.SUSPENDED_FLOOR, u_value=1.0
        ),
        # update u value, assume air temp on lower surface
        Material(name="Solid Floor", type=MaterialType.SOLID_FLOOR, u_value=1.0),
        # update u value, assume ground temp on lower surface (~10 degrees)
        Material(name="Roof", type=MaterialType.ROOF, u_value=0.5),
    ]  # update u value

    def _add_new_material():
        materials.append(Material())

    def _remove_material():
        pass

    with st.expander("Materials", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.text("Name")
        with col2:
            st.text("Type")
        with col3:
            st.markdown("U Value (m<sup>2</sup>K)", unsafe_allow_html=True)
        with col4:
            st.markdown("|")

        for material_number, material in enumerate(materials):
            with col1:
                material.name = st.text_input(
                    key=f"name_{material_number}",
                    label="Material Name",
                    value=material.name,
                    label_visibility="collapsed",
                )
            with col2:
                material.type = st.selectbox(
                    key=f"type_{material_number}",
                    label="Material",
                    options=list(MaterialType),
                    index=list(MaterialType).index(material.type),
                    label_visibility="collapsed",
                )
            with col3:
                material.u_value = st.number_input(
                    key=f"u_value_{material_number}",
                    label="U Value",
                    value=material.u_value,
                    label_visibility="collapsed",
                )
            with col4:
                st.button(
                    key=f"remove_{material_number}",
                    label="Remove",
                    on_click=_remove_material,
                )

        st.button(label="Add material", on_click=_add_new_material)


def _main_params_ui():
    with st.expander("Main Parameters", expanded=True):
        design_outdoor_temperature = st.number_input(
            label="Design Outdoor Temperature (degrees C)", value=-3.0
        )
        design_indoor_temperature = st.number_input(
            label="Design Indoor Temperature (degrees C)", value=19.0
        )
        design_ground_temperature = st.number_input(
            label="Design Ground Temperature (degrees C)", value=10.0
        )


def _rooms_ui():
    with st.expander("Rooms", expanded=True):
        tabs_col, new_room_col = st.columns((6, 1))
        with tabs_col:
            rooms = [
                "kitchen",
                "living room",
                "bathroom",
                "hallway",
                "bedroom 1",
                "bedroom 2",
                "bedroom 3",
            ]
            st.tabs(rooms)
        with new_room_col:
            st.button(label="Add room")


def _ventilation_ui():
    # https://www.designingbuildings.co.uk/wiki/Air_change_rates
    # https://docs.openenergymonitor.org/heatpumps/air_change_rate_calculations.html
    # CIBSE values are usually worse case scenario and are 1-3 depending on room type
    # for a house built pre-2000 (3 for small rooms like bathroom and WC).
    # 1.5 seems like a reasonable guess to use as an average

    with st.expander("Ventilation", expanded=True):
        air_changes_per_hour = st.number_input(label="Air Changes per Hour", value=1.5)
        volume = st.number_input(label="Total volume of house (m^3)", value=5 * 6 * 6)

    # delta_t = design_indoor_temperature - design_outdoor_temperature
    # heat_loss = (volume * air_changes_per_hour * delta_t)/3


@st.cache_data
def _get_temperature_data() -> pd.DataFrame:
    temperature_data = pd.read_csv(Path("data") / "nottingham_temperatures.csv")
    temperature_data = temperature_data.set_index(TIMESTAMP_COLUMN)
    temperature_data = temperature_data.drop("Unnamed: 0", axis=1)
    temperature_data = temperature_data.set_index(
        pd.to_datetime(temperature_data.index)
    )
    return temperature_data


def _data_ui():
    start_date = datetime(2009, 1, 1)
    end_date = datetime(2024, 12, 31)

    with st.expander("Data", expanded=True):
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
            cost_per_kwh = st.number_input(label="Cost per kWh (p)", value=45.0)
        with col2:
            heating_system_efficiency = st.number_input(
                label="Heating system efficiency (%)", value=90
            )
        with col3:
            min_day_temperature = st.number_input(
                label="Minimum day temperature (degrees C)", value=18
            )
        with col4:
            min_night_temperature = st.number_input(
                label="Minimum day temperature (degrees C)", value=15
            )

        def calculate_heat_loss(row: pd.Series):
            timestamp = row.name.to_pydatetime().time()
            target_temperature = (
                min_day_temperature
                if time(6, 0) < timestamp < time(22, 0)
                else min_night_temperature
            )
            delta_t = target_temperature - int(row.iloc[0])
            return 0 if delta_t <= 0.0 else 1.0

        time_filtered_temperature_data[HEAT_LOSS_COLUMN] = (
            time_filtered_temperature_data.apply(calculate_heat_loss, axis=1)
        )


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


main_ui()
