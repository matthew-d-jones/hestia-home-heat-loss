from uuid import UUID

import streamlit as st

from hestia.domain.materials import Material, MaterialType


def materials_ui():
    def _add_new_material():
        st.session_state.materials.append(Material())

    def _remove_material(material_id: UUID):
        st.session_state.materials = [
            _material
            for _material in st.session_state.materials
            if _material.id != material_id
        ]

    with st.expander("Materials", expanded=False):
        st.info(
            "Add or update materials here, which can later be assigned to walls, "
            "ceilings, floors, doors and windows in the 'Rooms' configuration."
        )

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.text("Name")
        with col2:
            st.text("Type")
        with col3:
            st.markdown("U Value (W / m<sup>2</sup>K)", unsafe_allow_html=True)
        with col4:
            st.markdown("|")

        for material in st.session_state.materials:
            with col1:
                material.name = st.text_input(
                    key=f"name_{material.id}",
                    label="Material Name",
                    value=material.name,
                    label_visibility="collapsed",
                )
            with col2:
                material.type = st.selectbox(
                    key=f"type_{material.id}",
                    label="Material",
                    options=list(MaterialType),
                    index=list(MaterialType).index(material.type),
                    label_visibility="collapsed",
                )
            with col3:
                material.u_value = st.number_input(
                    key=f"u_value_{material.id}",
                    label="U Value",
                    value=material.u_value,
                    label_visibility="collapsed",
                )
            with col4:
                st.button(
                    key=f"remove_{material.id}",
                    label="Remove",
                    on_click=_remove_material,
                    args=(material.id,),
                    type="primary",
                )

        st.button(label="Add material", on_click=_add_new_material)
