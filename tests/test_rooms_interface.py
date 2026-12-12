from types import SimpleNamespace
from uuid import uuid4

import pytest
from streamlit.testing.v1 import AppTest

from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import DoorOrWindow, Room, WallFloorOrCeiling
from hestia.ui.rooms import (
    _add_door_or_window,
    _delete_door_or_window,
    _set_door_or_window_material,
)


class SessionState(SimpleNamespace):
    def __getitem__(self, key: str):
        return getattr(self, key)

    def __setitem__(self, key: str, value):
        setattr(self, key, value)


def test_add_door_or_window_uses_selected_opening_material(monkeypatch):
    material = Material(type=MaterialType.WINDOW)
    surface = WallFloorOrCeiling(material_id=uuid4())
    monkeypatch.setattr(
        "hestia.ui.rooms.st.session_state",
        SessionState(
            materials=[material],
            rooms=[Room(walls_floors_and_ceilings=[surface])],
        ),
    )

    _add_door_or_window(surface.id, material.id)

    assert len(surface.doors_and_windows) == 1
    assert surface.doors_and_windows[0].material_id == material.id
    assert surface.doors_and_windows[0].area == 0.0


def test_add_door_or_window_rejects_non_opening_material(monkeypatch):
    material = Material(type=MaterialType.WALL)
    surface = WallFloorOrCeiling(material_id=uuid4())
    monkeypatch.setattr(
        "hestia.ui.rooms.st.session_state",
        SessionState(
            materials=[material],
            rooms=[Room(walls_floors_and_ceilings=[surface])],
        ),
    )

    with pytest.raises(ValueError, match="Invalid door or window material"):
        _add_door_or_window(surface.id, material.id)

    assert surface.doors_and_windows == []


def test_set_and_delete_door_or_window(monkeypatch):
    old_material = Material(type=MaterialType.DOOR)
    new_material = Material(type=MaterialType.WINDOW)
    opening = DoorOrWindow(material_id=old_material.id, area=1.5)
    surface = WallFloorOrCeiling(material_id=uuid4(), doors_and_windows=[opening])
    session_state = SessionState(
        materials=[old_material, new_material],
        rooms=[Room(walls_floors_and_ceilings=[surface])],
    )
    session_state[f"{opening.id}_material_select"] = new_material.id
    monkeypatch.setattr("hestia.ui.rooms.st.session_state", session_state)

    _set_door_or_window_material(opening.id)
    assert opening.material_id == new_material.id

    _delete_door_or_window(surface.id, opening.id)
    assert surface.doors_and_windows == []


def test_door_or_window_widgets_add_edit_and_delete():
    app = AppTest.from_string(
        """
import streamlit as st
from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import Room, WallFloorOrCeiling
from hestia.ui.rooms import doors_and_windows_ui

if "materials" not in st.session_state:
    st.session_state.materials = [
        Material(name="Timber door", type=MaterialType.DOOR),
        Material(name="Double glazing", type=MaterialType.WINDOW),
    ]
if "rooms" not in st.session_state:
    surface = WallFloorOrCeiling(
        material_id=st.session_state.materials[0].id
    )
    st.session_state.rooms = [
        Room(walls_floors_and_ceilings=[surface])
    ]

doors_and_windows_ui(0, 0)
"""
    ).run()
    assert not app.exception

    surface = app.session_state.rooms[0].walls_floors_and_ceilings[0]
    add_button_key = f"{surface.id}_add_door_or_window"
    app.button(key=add_button_key).click().run()
    assert not app.exception
    assert len(surface.doors_and_windows) == 1

    opening = surface.doors_and_windows[0]
    app.number_input(key=f"{opening.id}_area_edit").set_value(2.5).run()
    assert not app.exception
    assert opening.area == 2.5

    new_material = app.session_state.materials[1]
    app.selectbox(key=f"{opening.id}_material_select").select(new_material.id).run()
    assert not app.exception
    assert opening.material_id == new_material.id

    app.button(key=f"delete_{opening.id}").click().run()
    assert not app.exception
    assert surface.doors_and_windows == []
