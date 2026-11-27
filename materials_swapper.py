import streamlit as st

from materials import Material


def get_material_by_name(name: str) -> Material:
    return next(
        material for material in st.session_state.materials if material.name == name
    )


def _swap_material(old_material_name: str, new_material_name: str):
    old_material = get_material_by_name(old_material_name)
    new_material = get_material_by_name(new_material_name)

    swap_count = 0

    for room in st.session_state.rooms:
        for surface in room.walls_floors_and_ceilings:
            if surface.material_id == old_material.id:
                surface.material_id = new_material.id
                st.session_state[f"{surface.id}_material_select"] = new_material_name
                swap_count += 1
            for door_or_window in surface.doors_and_windows:
                if door_or_window.material_id == old_material.id:
                    door_or_window.material_id = new_material.id
                    st.session_state[f"{door_or_window.id}_material_select"] = (
                        new_material.id
                    )
                    swap_count += 1

    # Store swap result in session state to display after rerun
    st.session_state.last_swap_result = (
        f"Swapped {swap_count} occurrence(s) of '{old_material_name}' "
        f"with '{new_material_name}'"
    )


def material_swapper_ui():
    with st.expander(label="Material Swapper", expanded=False):
        st.info(
            "Use this tool to swap between different materials in the configuration. "
            "For example explore the effect of adding external wall insulation by "
            "swapping all occurrences of the 'Solid Brick (225mm)' material with "
            "the 'EWI (100mm Wood Fibre + 225mm Solid Brick)' material."
        )

        material_names = [material.name for material in st.session_state.materials]

        old_material = st.selectbox(
            label="Target material", options=material_names, key="swap_old_material"
        )
        new_material = st.selectbox(
            label="Replace target material with this material",
            options=material_names,
            key="swap_new_material",
        )

        # Validate that different materials are selected
        if old_material == new_material:
            st.warning("Please select two different materials to swap.")

        st.button(
            label="Swap",
            on_click=_swap_material,
            args=(old_material, new_material),
            disabled=(old_material == new_material),
        )

        # Display result of last swap operation
        if "last_swap_result" in st.session_state:
            st.success(st.session_state.last_swap_result)
