from uuid import UUID

import pandas as pd
import streamlit as st

from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import AirOrGround, DoorOrWindow, Room, WallFloorOrCeiling
from hestia.ui.materials_swapper import get_material_by_name

RECOMMENDED_ACPH_VALUES = pd.DataFrame(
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
        _room for _room in st.session_state.rooms if _room.id != room_id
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
        st.text("Recommended Air Change Rates:")
        st.table(RECOMMENDED_ACPH_VALUES)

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


def _delete_surface(room_index: int, surface_id: UUID) -> None:
    st.session_state.rooms[room_index].walls_floors_and_ceilings = [
        _surface
        for _surface in st.session_state.rooms[room_index].walls_floors_and_ceilings
        if _surface.id != surface_id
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
        label="Surface area in m²",
        key=f"{current_surface.id}_volume_edit",
        value=current_surface.area,
    )

    st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ].air_or_ground_contact = st.selectbox(
        label="External surface contact",
        options=list(AirOrGround),
        index=list(AirOrGround).index(current_surface.air_or_ground_contact),
        format_func=lambda contact: contact.value.title(),
        key=f"{current_surface.id}_air_or_ground_contact",
    )

    select_material_ui(current_surface, room_index, surface_index)

    doors_and_windows_ui(room_index, surface_index)


def doors_and_windows_ui(room_index: int, surface_index: int) -> None:
    surface = st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ]
    opening_materials = [
        material
        for material in st.session_state.materials
        if material.type in (MaterialType.DOOR, MaterialType.WINDOW)
    ]
    material_names_by_id = {
        material.id: material.name for material in st.session_state.materials
    }

    with st.expander("Doors and Windows", expanded=True):
        if not opening_materials:
            st.info("Add a material with type Door or Window to manage openings.")

        for door_or_window in surface.doors_and_windows:
            area_col, material_col, delete_col = st.columns(
                (1, 2, 1), vertical_alignment="bottom"
            )
            with area_col:
                door_or_window.area = st.number_input(
                    label="Area (m²)",
                    key=f"{door_or_window.id}_area_edit",
                    value=door_or_window.area,
                    format="%0.2f",
                    step=0.01,
                )
            with material_col:
                material_options = [material.id for material in opening_materials]
                if door_or_window.material_id not in material_options:
                    material_options.append(door_or_window.material_id)
                material_select_key = f"{door_or_window.id}_material_select"
                st.selectbox(
                    label="Material",
                    options=material_options,
                    index=(
                        None
                        if material_select_key in st.session_state
                        else material_options.index(door_or_window.material_id)
                    ),
                    format_func=lambda material_id: material_names_by_id.get(
                        material_id, "Unknown material"
                    ),
                    key=material_select_key,
                    on_change=_set_door_or_window_material,
                    args=(door_or_window.id,),
                )
            with delete_col:
                st.button(
                    key=f"delete_{door_or_window.id}",
                    label="Delete",
                    type="primary",
                    on_click=_delete_door_or_window,
                    args=(surface.id, door_or_window.id),
                )

        st.button(
            label="Add door or window",
            key=f"{surface.id}_add_door_or_window",
            on_click=_add_door_or_window,
            args=(surface.id, opening_materials[0].id if opening_materials else None),
            disabled=not opening_materials,
        )


def _get_surface_by_id(surface_id: UUID) -> WallFloorOrCeiling:
    for room in st.session_state.rooms:
        for surface in room.walls_floors_and_ceilings:
            if surface.id == surface_id:
                return surface
    raise ValueError(f"No surface found with ID {surface_id}")


def _get_door_or_window_by_id(door_or_window_id: UUID) -> DoorOrWindow:
    for room in st.session_state.rooms:
        for surface in room.walls_floors_and_ceilings:
            for door_or_window in surface.doors_and_windows:
                if door_or_window.id == door_or_window_id:
                    return door_or_window
    raise ValueError(f"No door or window found with ID {door_or_window_id}")


def _add_door_or_window(surface_id: UUID, material_id: UUID | None) -> None:
    if material_id is None:
        raise ValueError("A door or window material must be selected")
    material = next(
        (
            material
            for material in st.session_state.materials
            if material.id == material_id
        ),
        None,
    )
    if material is None or material.type not in (
        MaterialType.DOOR,
        MaterialType.WINDOW,
    ):
        raise ValueError(f"Invalid door or window material ID {material_id}")

    _get_surface_by_id(surface_id).doors_and_windows.append(
        DoorOrWindow(material_id=material_id, area=0.0)
    )


def _set_door_or_window_material(door_or_window_id: UUID) -> None:
    door_or_window = _get_door_or_window_by_id(door_or_window_id)
    material_id = st.session_state[f"{door_or_window_id}_material_select"]
    material = next(
        (
            material
            for material in st.session_state.materials
            if material.id == material_id
        ),
        None,
    )
    if material is None or material.type not in (
        MaterialType.DOOR,
        MaterialType.WINDOW,
    ):
        raise ValueError(f"Invalid door or window material ID {material_id}")
    door_or_window.material_id = material_id


def _delete_door_or_window(surface_id: UUID, door_or_window_id: UUID) -> None:
    surface = _get_surface_by_id(surface_id)
    surface.doors_and_windows = [
        door_or_window
        for door_or_window in surface.doors_and_windows
        if door_or_window.id != door_or_window_id
    ]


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
    material_select_key = f"{current_surface.id}_material_select"
    selected_material_name = st.selectbox(
        label="Select material",
        key=material_select_key,
        options=material_names,
        index=(
            None if material_select_key in st.session_state else selected_material_index
        ),
    )
    st.session_state.rooms[room_index].walls_floors_and_ceilings[
        surface_index
    ].material_id = get_material_by_name(selected_material_name).id
