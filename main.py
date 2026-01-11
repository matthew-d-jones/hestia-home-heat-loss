import streamlit as st

from data_interface import data_ui
from materials_interface import materials_ui
from rooms_interface import rooms_ui
from materials import Material, MaterialType
from room import Room

from save_and_load import save_session_state, load_session_state


def _initialise_data():
    # https://www.designingbuildings.co.uk/wiki/U-values
    if "materials" not in st.session_state:
        st.session_state.materials = [
            Material(name="Solid Brick (225mm)", type=MaterialType.WALL, u_value=2.16),
            Material(name="Insulated Cavity", type=MaterialType.WALL, u_value=0.2),
            Material(name="EWI (80mm Wood Fibre + 225mm Solid Brick)", type=MaterialType.WALL, u_value=0.37),
            Material(name="EWI (100mm Wood Fibre + 225mm Solid Brick)", type=MaterialType.WALL, u_value=0.31),
            Material(name="EWI (120mm Wood Fibre + 225mm Solid Brick)", type=MaterialType.WALL, u_value=0.27),
            Material(name="PVC Double Glazed", type=MaterialType.WINDOW, u_value=1.8),
            Material(name="PVC Triple Glazed", type=MaterialType.WINDOW, u_value=1.0),
            Material(name="Solid Timber Door", type=MaterialType.DOOR, u_value=3.0),
            Material(name="Composite Door", type=MaterialType.DOOR, u_value=1.5),
            Material(
                name="Uninsulated Suspended Floor", type=MaterialType.SUSPENDED_FLOOR, u_value=1.0
            ),
            # update u value, assume air temp on lower surface
            Material(name="Solid Floor", type=MaterialType.SOLID_FLOOR, u_value=1.0),
            # update u value, assume ground temp on lower surface (~10 degrees)
            Material(name="Ceiling (100mm rockwool insulation)", type=MaterialType.ROOF, u_value=0.22),
            Material(name="Ceiling (200mm rockwool insulation)", type=MaterialType.ROOF, u_value=0.15),
            Material(name="Ceiling (300mm rockwool insulation)", type=MaterialType.ROOF, u_value=0.11),
        ]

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


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calculations")

    _initialise_data()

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
