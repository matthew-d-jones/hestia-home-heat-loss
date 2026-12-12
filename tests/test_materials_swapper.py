import logging
from unittest.mock import call, patch
from uuid import uuid4

from streamlit.testing.v1 import AppTest

from hestia.domain.materials import Material
from hestia.ui.materials_swapper import _swap_material
from hestia.domain.room import DoorOrWindow, Room, WallFloorOrCeiling


def test_swap_updates_material_ids_and_surface_widget_state():
    old_material = Material(id=uuid4(), name="Old")
    new_material = Material(id=uuid4(), name="New")
    window = DoorOrWindow(material_id=old_material.id, area=1.0)
    surface = WallFloorOrCeiling(
        material_id=old_material.id,
        doors_and_windows=[window],
    )
    room = Room(walls_floors_and_ceilings=[surface])

    with patch("hestia.ui.materials_swapper.st.session_state") as session_state:
        session_state.materials = [old_material, new_material]
        session_state.rooms = [room]

        _swap_material("Old", "New")

    assert surface.material_id == new_material.id
    assert window.material_id == new_material.id
    assert session_state.__setitem__.call_args_list == [
        call(f"{surface.id}_material_select", "New"),
        call(f"{window.id}_material_select", new_material.id),
    ]
    assert (
        session_state.last_swap_result == "Swapped 2 occurrence(s) of 'Old' with 'New'"
    )


def test_swap_persists_widget_state_without_default_value_warning(caplog):
    app = AppTest.from_string(
        """
import streamlit as st
from hestia.domain.materials import Material
from hestia.domain.room import Room, WallFloorOrCeiling
from hestia.ui.materials_swapper import material_swapper_ui
from hestia.ui.rooms import select_material_ui

if "materials" not in st.session_state:
    st.session_state.materials = [
        Material(name="Old"),
        Material(name="New"),
    ]
if "rooms" not in st.session_state:
    surface = WallFloorOrCeiling(
        material_id=st.session_state.materials[0].id
    )
    st.session_state.rooms = [
        Room(walls_floors_and_ceilings=[surface])
    ]

surface = st.session_state.rooms[0].walls_floors_and_ceilings[0]
material_swapper_ui()
select_material_ui(surface, 0, 0)
"""
    ).run()
    assert not app.exception
    surface = app.session_state.rooms[0].walls_floors_and_ceilings[0]

    caplog.clear()
    app.selectbox(key="swap_new_material").select("New").run()
    with caplog.at_level(logging.WARNING):
        app.button[0].click().run()

    assert not app.exception
    assert app.selectbox(key=f"{surface.id}_material_select").value == "New"
    assert not any(
        "was created with a default value but also had its value set via the Session State API"
        in record.message
        for record in caplog.records
    )

    app.selectbox(key="swap_old_material").select("New").run()
    assert not app.exception
    assert app.selectbox(key=f"{surface.id}_material_select").value == "New"
