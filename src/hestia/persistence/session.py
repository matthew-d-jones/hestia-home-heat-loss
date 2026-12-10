import pickle
from typing import Any, BinaryIO

from hestia.domain.room import AirOrGround

SAVE_FILE_NAME = "session_state.pickle"


def serialize_session_state(session_state: object) -> bytes:
    return pickle.dumps(session_state)


def _migrate_legacy_ground_contact(loaded_session_state) -> None:
    for room in loaded_session_state.rooms:
        for surface in room.walls_floors_and_ceilings:
            if hasattr(surface, "is_in_contact_with_ground"):
                surface.air_or_ground_contact = (
                    AirOrGround.GROUND
                    if surface.is_in_contact_with_ground
                    else AirOrGround.AIR
                )
                del surface.is_in_contact_with_ground


def load_session_state(uploaded_file: BinaryIO) -> Any:
    loaded_session_state = pickle.load(uploaded_file)

    _migrate_legacy_ground_contact(loaded_session_state)
    return loaded_session_state
