import streamlit as st
import plotly.graph_objects as go

from data_interface import data_ui
from materials_interface import materials_ui
from rooms_interface import rooms_ui
from initial_data import initialise_data
from uuid import UUID
from materials import Material
from room import DoorOrWindow, AirOrGround

from save_and_load import save_session_state, load_session_state


def _get_material(material_id: UUID) -> Material:
    return next(
        _material
        for _material in st.session_state.materials
        if _material.id == material_id
    )


def _calculate_heat_loss_for_door_or_window(
    door_or_window: DoorOrWindow, delta_t_air: float
) -> float:
    material = _get_material(door_or_window.material_id)
    return delta_t_air * material.u_value * door_or_window.area  # Watts


def _calculate_heat_loss(
    design_outdoor_temperature: float,
    design_indoor_temperature: float,
    design_ground_temperature: float,
) -> tuple[float, list[float], float, float]:
    delta_t_air = design_indoor_temperature - design_outdoor_temperature
    air_change_heat_loss_by_room = [
        0.33 * room.volume * room.air_changes_per_hour * delta_t_air
        for room in st.session_state.rooms
    ]
    air_change_heat_loss = sum(air_change_heat_loss_by_room)

    delta_t_ground = design_indoor_temperature - design_ground_temperature
    conduction_heat_loss_by_room = []
    for room in st.session_state.rooms:
        heat_loss_by_conduction = 0
        for surface in room.surfaces:
            if surface.air_or_ground_contact == AirOrGround.AIR:
                delta_t = delta_t_air
            else:
                delta_t = delta_t_ground
            door_and_window_area = sum(
                [door_or_window.area for door_or_window in surface.doors_and_windows]
            )
            area = surface.area - door_and_window_area
            material = _get_material(surface.material_id)
            heat_loss = delta_t * material.u_value * area  # Watts
            heat_loss_from_doors_and_windows = sum(
                [
                    _calculate_heat_loss_for_door_or_window(door_or_window, delta_t)
                    for door_or_window in surface.doors_and_windows
                ]
            )
            heat_loss_by_conduction += heat_loss + heat_loss_from_doors_and_windows
        conduction_heat_loss_by_room.append(heat_loss_by_conduction)
    conduction_heat_loss = sum(conduction_heat_loss_by_room)

    return air_change_heat_loss + conduction_heat_loss, [
        vent_heat_loss + conduct_heat_loss
        for vent_heat_loss, conduct_heat_loss in zip(
            air_change_heat_loss_by_room, conduction_heat_loss_by_room
        )
    ], air_change_heat_loss, conduction_heat_loss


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

        heat_loss, heat_loss_by_room, air_change_heat_loss, conduction_heat_loss = _calculate_heat_loss(
            design_outdoor_temperature,
            design_indoor_temperature,
            design_ground_temperature,
        )
        st.markdown(f"Total heat loss: {heat_loss:.2f} W")
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=[room.name for room in st.session_state.rooms],
                    values=heat_loss_by_room,
                )
            ]
        )
        st.text("Heat loss by room:")
        st.plotly_chart(fig, theme="streamlit", use_container_width=True)
        st.text("Heat loss by type:")
        fig2 = go.Figure(
            data=[
                go.Pie(
                    labels=["Ventilation Heat Loss", "Conduction Heat Loss"],
                    values=[air_change_heat_loss, conduction_heat_loss],
                )
            ]
        )
        st.plotly_chart(fig2, theme="streamlit", use_container_width=True)


main_ui()
