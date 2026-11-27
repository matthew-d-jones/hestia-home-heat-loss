from unittest.mock import call, patch
from uuid import uuid4

from materials import Material
from materials_swapper import _swap_material
from room import DoorOrWindow, Room, WallFloorOrCeiling


def test_swap_updates_material_ids_and_surface_widget_state():
    old_material = Material(id=uuid4(), name="Old")
    new_material = Material(id=uuid4(), name="New")
    window = DoorOrWindow(material_id=old_material.id, area=1.0)
    surface = WallFloorOrCeiling(
        material_id=old_material.id,
        doors_and_windows=[window],
    )
    room = Room(walls_floors_and_ceilings=[surface])

    with patch("materials_swapper.st.session_state") as session_state:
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
