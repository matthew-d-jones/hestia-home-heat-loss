import streamlit as st
from room import Room


def rooms_ui():
    if "rooms" not in st.session_state:
        st.session_state.rooms = [
            Room(name="kitchen"),
            Room(name="living room"),
            Room(name="bathroom"),
            Room(name="hallway"),
            Room(name="bedroom 1"),
            Room(name="bedroom 2"),
            Room(name="bedroom 3"),
        ]

    with st.expander("Rooms", expanded=False):
        tabs_col, new_room_col = st.columns((6, 1))
        with tabs_col:
            rooms = [
                "kitchen",
                "living room",
                "bathroom",
                "hallway",
                "bedroom 1",
                "bedroom 2",
                "bedroom 3",
            ]
            st.tabs(rooms)
        with new_room_col:
            st.button(label="Add room")
    #external walls
    #doors
    #windows
