import streamlit as st

from data_interface import data_ui
from materials_interface import materials_ui
from rooms_interface import rooms_ui
from initial_data import initialise_data

from save_and_load import save_session_state, load_session_state


def _calculate_heat_loss(
    design_outdoor_temperature: float, design_indoor_temperature: float
) -> float:
    delta_t = design_indoor_temperature - design_outdoor_temperature
    air_change_heat_loss = sum(
        [
            0.33 * room.volume * room.air_changes_per_hour * delta_t
            for room in st.session_state.rooms
        ]
    )

    return air_change_heat_loss


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calculations")

    with st.expander("Main Parameters", expanded=False):
        design_outdoor_temperature = st.number_input(
            label="Design Outdoor Temperature (degrees C)", value=-3.0
        )
        design_indoor_temperature = st.number_input(
            label="Design Indoor Temperature (degrees C)", value=19.0
        )
        design_ground_temperature = st.number_input(
            label="Design Ground Temperature (degrees C)", value=10.0
        )

    initialise_data()
    materials_ui()
    rooms_ui()
    data_ui()

    with st.sidebar:
        col1, col2 = st.columns(2)
        with col1:
            st.button("Save", on_click=save_session_state)
        with col2:
            st.button("Load", on_click=load_session_state)

        heat_loss = _calculate_heat_loss(
            design_outdoor_temperature, design_indoor_temperature
        )
        st.markdown(f"Total heat loss: {heat_loss:.2f} W")


main_ui()
