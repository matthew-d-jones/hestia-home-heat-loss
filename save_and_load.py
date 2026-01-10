import pickle
from pathlib import Path

import streamlit as st


SAVE_FILE_PATH = "session_state.pickle"


def save_session_state():
    with Path(SAVE_FILE_PATH).open("wb") as save_file:
        pickle.dump(st.session_state, save_file)


def load_session_state():
    with Path(SAVE_FILE_PATH).open("rb") as save_file:
        st.session_state = pickle.load(save_file)
