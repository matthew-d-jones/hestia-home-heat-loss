import streamlit as st
from room import Room
from uuid import UUID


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

    def _add_room():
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


def _delete_room(room_id: UUID):
    st.session_state.rooms = [_room for _room in st.session_state.rooms if
                              not _room.id == room_id]


def room_ui(index: int):
    current_room = st.session_state.rooms[index]
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.rooms[index].name = st.text_input(label="Edit room name", key=f"{current_room.id}_name_edit",
                                                           value=current_room.name)
    with col2:
        st.button(
            key=f"delete_{current_room.id}",
            label="Delete Room",
            on_click=_delete_room,
            args=(current_room.id,),
        )

    with st.expander("External Walls", expanded=False):
        pass

    # doors
    # windows
