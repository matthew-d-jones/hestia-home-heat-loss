"""Backward-compatible imports for session persistence."""

import streamlit as st

from hestia.persistence.session import SAVE_FILE_NAME
from hestia.persistence.session import (
    load_session_state as _load_session_state,
)
from hestia.persistence.session import (
    serialize_session_state as _serialize_session_state,
)

__all__ = ["SAVE_FILE_NAME", "load_session_state", "serialize_session_state"]


def serialize_session_state():
    return _serialize_session_state(st.session_state)


def load_session_state(uploaded_file):
    st.session_state = _load_session_state(uploaded_file)
