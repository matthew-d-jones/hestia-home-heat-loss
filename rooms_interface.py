import streamlit as st

from room import Room, Surface
from uuid import UUID
import pandas as pd


def rooms_ui():
    if "rooms" not in st.session_state:
        st.session_state.rooms = [
            Room(name="kitchen", volume=10.0, air_changes_per_hour=1.5),
            Room(name="living room", volume=10.0, air_changes_per_hour=1.0),
            Room(name="bathroom", volume=10.0, air_changes_per_hour=1.5),
            Room(name="hallway", volume=10.0, air_changes_per_hour=1.0),
            Room(name="downstairs wc", volume=3.0, air_changes_per_hour=1.5),
            Room(name="bedroom front large", volume=10.0, air_changes_per_hour=1.0),
            Room(name="bedroom front small", volume=10.0, air_changes_per_hour=1.0),
            Room(
                name="bedroom back", volume=10.0, air_changes_per_hour=1.0, surfaces=[]
            ),
        ]

    def _add_room():
        st.session_state.rooms.append(Room())

    with st.expander("Rooms", expanded=False):
        tabs_col, new_room_col = st.columns((6, 1))
        with tabs_col:
            room_names = [room.name for room in st.session_state.rooms]
            tabs = st.tabs(room_names)
        with new_room_col:
            st.button(label="Add room", on_click=_add_room)

        for room_index, room_tab in enumerate(tabs):
            with room_tab:
                room_ui(room_index)


def _delete_room(room_id: UUID):
    st.session_state.rooms = [
        _room for _room in st.session_state.rooms if not _room.id == room_id
    ]


def room_ui(index: int):
    current_room = st.session_state.rooms[index]
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.rooms[index].name = st.text_input(
            label="Edit room name",
            key=f"{current_room.id}_name_edit",
            value=current_room.name,
        )
        st.button(
            key=f"delete_{current_room.id}",
            label="Delete Room",
            type="primary",
            on_click=_delete_room,
            args=(current_room.id,),
        )

        st.session_state.rooms[index].volume = st.number_input(
            label="Room volume in m^3",
            key=f"{current_room.id}_volume_edit",
            value=current_room.volume,
        )
        st.session_state.rooms[index].air_changes_per_hour = st.number_input(
            label="Air Changes Per Hour",
            key=f"{current_room.id}_acph_edit",
            value=current_room.air_changes_per_hour,
            format="%0.1f",
            step=0.5,
        )
    with col2:
        recommended_acph_values = pd.DataFrame(
            {
                "Built before 2000": [
                    "1.5",
                    "1.5",
                    "2.0",
                    "3.0",
                    "2.0",
                    "1.0",
                    "3.0",
                    "2.0",
                    "1.5",
                    "1.0",
                ],
                "Built between 2000 and 2006": [
                    "1.0",
                    "1.0",
                    "1.5",
                    "2.0",
                    "1.0",
                    "1.0",
                    "1.5",
                    "1.5",
                    "1.5",
                    "0.5",
                ],
                "Built after 2006": [
                    "0.5",
                    "0.5",
                    "0.5",
                    "0.5",
                    "0.5",
                    "0.5",
                    "0.5",
                    "1.5",
                    "0.5",
                    "0.5",
                ],
            },
            index=[
                "Living Room",
                "Dining Room",
                "Kitchen",
                "Utility Room",
                "Hall/Landing",
                "Bedroom",
                "Bathroom",
                "Cloakroom WC",
                "Study",
                "Store Room",
            ],
        )
        st.text("Recommended Air Change Rates:")
        st.table(recommended_acph_values)

    def _add_surface():
        st.session_state.rooms[index].surfaces.append(
            Surface(material=st.session_state.materials[0])
        )

    with st.expander("External Surfaces", expanded=True):
        tabs_col, new_surface_col = st.columns((6, 1))
        with tabs_col:
            surface_names = [
                surface.name for surface in st.session_state.rooms[index].surfaces
            ]
            if surface_names:
                tabs = st.tabs(surface_names)

        with new_surface_col:
            st.button(
                key=f"{current_room.id}_add_surface",
                label="Add surface",
                on_click=_add_surface,
            )

        # doors
        # windows
