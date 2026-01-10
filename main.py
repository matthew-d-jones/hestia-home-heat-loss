import streamlit as st

from data_interface import data_ui
from materials_interface import materials_ui
from rooms_interface import rooms_ui
from materials import Material, MaterialType
from room import Room
import pickle
from pathlib import Path


def _initialise_data():
    # https://www.designingbuildings.co.uk/wiki/U-values
    if "materials" not in st.session_state:
        st.session_state.materials = [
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

    if "rooms" not in st.session_state:
        st.session_state.rooms = [
            Room(name="kitchen", volume=10.0, air_changes_per_hour=1.5),
            Room(name="living room", volume=10.0, air_changes_per_hour=1.0),
            Room(name="bathroom", volume=10.0, air_changes_per_hour=1.5),
            Room(name="hallway", volume=10.0, air_changes_per_hour=1.0),
            Room(name="downstairs wc", volume=3.0, air_changes_per_hour=1.5),
            Room(name="bedroom 1", volume=10.0, air_changes_per_hour=1.0),
            Room(name="bedroom 2", volume=10.0, air_changes_per_hour=1.0),
            Room(name="bedroom 3", volume=10.0, air_changes_per_hour=1.0),
        ]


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


def _save_session_state():
    with Path("session_state.pickle").open("wb") as save_file:
        pickle.dump(st.session_state, save_file)


def _load_session_state():
    with Path("session_state.pickle").open("wb") as save_file:
        st.session_state = pickle.load(save_file)


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calculations")

    st.button("Save", on_click=_save_session_state)
    st.button("Load", on_click=_load_session_state)

    _initialise_data()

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

    heat_loss = _calculate_heat_loss(
        design_outdoor_temperature, design_indoor_temperature
    )
    st.markdown(f"Total heat loss: {heat_loss:.2f} W")

    materials_ui()
    rooms_ui()
    data_ui()


main_ui()
