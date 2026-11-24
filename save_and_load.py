import pickle
from pathlib import Path

import streamlit as st

from room import AirOrGround

SAVE_FILE_PATH = "session_state.pickle"


def save_session_state():
    with Path(SAVE_FILE_PATH).open("wb") as save_file:
        pickle.dump(st.session_state, save_file)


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


def load_session_state():
    with Path(SAVE_FILE_PATH).open("rb") as save_file:
        loaded_session_state = pickle.load(save_file)

    _migrate_legacy_ground_contact(loaded_session_state)
    st.session_state = loaded_session_state
