import streamlit as st

from data_interface import data_ui
from materials_interface import materials_ui


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calcs")

    _main_params_ui()
    materials_ui()
    _rooms_ui()
    _ventilation_ui()
    data_ui()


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
        col1, col2 = st.columns(2)
        with col1:
            air_changes_per_hour = st.number_input(label="Air Changes per Hour", value=1.5)
            volume = st.number_input(label="Total volume of house (m^3)", value=5 * 6 * 6)
        with col2:
            st.image("air_changes.JPG", width=600)

    # delta_t = design_indoor_temperature - design_outdoor_temperature
    # heat_loss = 0.33 * volume * air_changes_per_hour * delta_t


main_ui()
