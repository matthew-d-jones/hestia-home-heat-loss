import streamlit as st

from room import Room, WallFloorOrCeiling
from uuid import UUID
import pandas as pd
from materials_swapper import get_material_by_name
from materials import Material


def rooms_ui() -> None:
    def _add_room() -> None:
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


def _delete_room(room_id: UUID) -> None:
    st.session_state.rooms = [
        _room for _room in st.session_state.rooms if not _room.id == room_id
    ]


def room_ui(index: int) -> None:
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

    def _add_wall_floor_or_ceiling() -> None:
        st.session_state.rooms[index].walls_floors_and_ceilings.append(
            WallFloorOrCeiling(material_id=st.session_state.materials[0].id)
        )

    with st.expander("Walls, Floors and Ceilings", expanded=True):
        tabs_col, new_wall_col = st.columns((6, 1))
        with tabs_col:
            surface_names = [
                surface.name
                for surface in st.session_state.rooms[index].walls_floors_and_ceilings
            ]
            if surface_names:
                tabs = st.tabs(surface_names)
                for surface_index, surface_tab in enumerate(tabs):
                    with surface_tab:
                        surface_ui(index, surface_index)

        with new_wall_col:
            st.button(
                key=f"{current_room.id}_add_wall_floor_or_ceiling",
                label="Add wall, floor or ceiling",
                on_click=_add_wall_floor_or_ceiling,
            )

        # doors
        # windows


def _delete_surface(room_index: int, surface_id: UUID) -> None:
    st.session_state.rooms[room_index].walls_floors_and_ceilings = [
        _surface
        for _surface in st.session_state.rooms[room_index].walls_floors_and_ceilings
        if not _surface.id == surface_id
    ]


def surface_ui(room_index: int, surface_index: int) -> None:
    current_surface = st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ]
    st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ].name = st.text_input(
        label="Edit wall, floor or ceiling name",
        key=f"{current_surface.id}_name_edit",
        value=current_surface.name,
    )
    st.button(
        key=f"delete_{current_surface.id}",
        label="Delete Wall, Floor or Ceiling",
        type="primary",
        on_click=_delete_surface,
        args=(
            room_index,
            current_surface.id,
        ),
    )

    st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ].area = st.number_input(
        label="Surface area in m^2",
        key=f"{current_surface.id}_volume_edit",
        value=current_surface.area,
    )

    st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ].is_in_contact_with_ground = st.checkbox(
        label="Tick if the external surface of this wall, floor or ceiling is in contact with the ground rather than air",
        key=f"{current_surface.id}_ground_contact",
    )

    select_material_ui(current_surface, room_index, surface_index)

    doors_and_windows_ui(room_index, surface_index)


def doors_and_windows_ui(room_index, surface_index) -> None:
    def _delete_door_or_window(door_or_window_id: UUID) -> None:
        pass

    with st.expander("Doors and Windows", expanded=True):
        area_col, material_col, delete_col = st.columns(3)
        with area_col:
            st.text("Area (m^3)")
        with material_col:
            st.text("Material")
        with delete_col:
            st.text("|")
        for door_or_window in (
            st.session_state.rooms[room_index]
            .walls_floors_and_ceilings[surface_index]
            .doors_and_windows
        ):
            with area_col:
                st.number_input(
                    label_visibility="collapsed",
                    label="Area",
                    key=f"{door_or_window.id}_area_edit",
                    value=door_or_window.area,
                    format="%0.2f",
                    step=0.01,
                )
            with material_col:
                st.text("SELECT MATERIAL")
            with delete_col:
                st.button(
                    key=f"delete_{door_or_window.id}",
                    label="Delete",
                    type="primary",
                    on_click=_delete_door_or_window,
                    args=(door_or_window.id,),
                )


def select_material_ui(
    current_surface: WallFloorOrCeiling, room_index: int, surface_index: int
) -> None:
    def _get_material_by_id(_id: UUID) -> Material:
        return next(
            material for material in st.session_state.materials if material.id == _id
        )

    selected_material_index = st.session_state.materials.index(
        _get_material_by_id(
            st.session_state.rooms[room_index]
            .walls_floors_and_ceilings[surface_index]
            .material_id
        )
    )
    material_names = [material.name for material in st.session_state.materials]
    selected_material_name = st.selectbox(
        label="Select material",
        key=f"{current_surface.id}_material_select",
        options=material_names,
        index=selected_material_index,
    )
    st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ].material_id = get_material_by_name(selected_material_name).id
