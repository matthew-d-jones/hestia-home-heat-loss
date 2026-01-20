import streamlit as st
from materials import Material


def _get_material_by_name(name: str) -> Material:
    return next(
        material for material in st.session_state.materials if material.name == name
    )


def _swap_material(old_material_name: str, new_material_name: str):
    old_material = _get_material_by_name(old_material_name)
    new_material = _get_material_by_name(new_material_name)
    for room in st.session_state.rooms:
        for surface in room.walls_floors_and_ceilings:
            if surface.material_id == old_material.id:
                surface.material_id = new_material.id
            for door_or_window in surface.doors_and_windows:
                if door_or_window.material_id == old_material.id:
                    door_or_window.material_id = new_material.id


def material_swapper_ui():
    with st.expander(label="Material Swapper", expanded=False):
        st.info(
            "Use this tool to swap between different materials in the configuration. "
            "For example explore the effect of adding external wall insulation by "
            "swapping all occurrences of the 'Solid Brick (225mm)' material with "
            "the 'EWI (100mm Wood Fibre + 225mm Solid Brick)' material."
        )

        material_names = [material.name for material in st.session_state.materials]
        old_material = st.selectbox(label="Target material", options=material_names)
        new_material = st.selectbox(
            label="Replace target material with this material", options=material_names
        )
        st.button(
            label="Swap", on_click=_swap_material, args=(old_material, new_material)
        )
