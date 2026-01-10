import streamlit as st

from data_interface import data_ui
from materials_interface import materials_ui
from rooms_interface import rooms_ui


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calculations")

    _main_params_ui()
    materials_ui()
    rooms_ui()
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


main_ui()
