import streamlit as st
import plotly.graph_objects as go

from calculations import calculate_heat_loss
from data_interface import data_ui
from materials_interface import materials_ui
from rooms_interface import rooms_ui
from initial_data import initialise_data
from materials_swapper import material_swapper_ui

from save_and_load import save_session_state, load_session_state


def _feature_todo_list():
    with st.expander("Development TODO list", expanded=False):
        st.markdown(
            "- Move 'Data' pane into separate page?\n"
            "- More highly configurable energy tariff controls, energy cost between certain times (day/night rate)\n"
            ""
        )


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calculations")

    with st.expander("Main Parameters", expanded=False):
        st.info(
            "Set the design temperatures here. These are used to arrive at a "
            "maximum heat loss figure which is useful for determining the "
            "appropriate size of boiler or heat pump for the configured building."
        )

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
    material_swapper_ui()
    rooms_ui()
    data_ui()
    _feature_todo_list()

    with st.sidebar:
        col1, col2 = st.columns(2)
        with col1:
            st.button("Save", on_click=save_session_state)
        with col2:
            st.button("Load", on_click=load_session_state)

        heat_loss, heat_loss_by_room, air_change_heat_loss, conduction_heat_loss = (
            calculate_heat_loss(
                design_outdoor_temperature,
                design_indoor_temperature,
                design_ground_temperature,
            )
        )
        st.markdown(f"Total heat loss: {heat_loss:.2f} W")
        _display_pie_charts(
            air_change_heat_loss, conduction_heat_loss, heat_loss_by_room
        )


def _display_pie_charts(
    air_change_heat_loss: float,
    conduction_heat_loss: float,
    heat_loss_by_room: list[float],
) -> None:
    fig = go.Figure(
        data=[
            go.Pie(
                labels=[room.name for room in st.session_state.rooms],
                values=heat_loss_by_room,
            )
        ]
    )
    st.text("Heat loss by room:")
    st.plotly_chart(fig, theme="streamlit", width="stretch")
    st.text("Heat loss by type:")
    fig2 = go.Figure(
        data=[
            go.Pie(
                labels=["Ventilation Heat Loss", "Conduction Heat Loss"],
                values=[air_change_heat_loss, conduction_heat_loss],
            )
        ]
    )
    st.plotly_chart(fig2, theme="streamlit", width="stretch")


main_ui()
