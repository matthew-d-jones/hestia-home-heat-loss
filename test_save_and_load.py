from types import SimpleNamespace
from uuid import uuid4

from room import AirOrGround, Room, WallFloorOrCeiling
from save_and_load import _migrate_legacy_ground_contact


def test_migrate_legacy_ground_contact_to_enum():
    ground_surface = WallFloorOrCeiling(material_id=uuid4())
    ground_surface.is_in_contact_with_ground = True
    air_surface = WallFloorOrCeiling(material_id=uuid4())
    air_surface.is_in_contact_with_ground = False
    session_state = SimpleNamespace(
        rooms=[Room(walls_floors_and_ceilings=[ground_surface, air_surface])]
    )

    _migrate_legacy_ground_contact(session_state)

    assert ground_surface.air_or_ground_contact is AirOrGround.GROUND
    assert air_surface.air_or_ground_contact is AirOrGround.AIR
    assert not hasattr(ground_surface, "is_in_contact_with_ground")
    assert not hasattr(air_surface, "is_in_contact_with_ground")
