from materials import Material, MaterialType
import streamlit as st
from uuid import UUID


def materials_ui():
    # https://www.designingbuildings.co.uk/wiki/U-values
    if "materials" not in st.session_state:
        st.session_state.materials = [
            Material(name="Solid Brick", type=MaterialType.WALL, u_value=2),
            Material(name="Insulated Cavity", type=MaterialType.WALL, u_value=0.2),
            Material(name="PVC Double Glazed", type=MaterialType.WINDOW, u_value=1.8),
            Material(name="PVC Triple Glazed", type=MaterialType.WINDOW, u_value=1.0),
            Material(name="Solid Timber Door", type=MaterialType.DOOR, u_value=3.0),
            Material(name="Composite Door", type=MaterialType.DOOR, u_value=1.5),
            Material(
                name="Suspended Floor", type=MaterialType.SUSPENDED_FLOOR, u_value=1.0
            ),
            # update u value, assume air temp on lower surface
            Material(name="Solid Floor", type=MaterialType.SOLID_FLOOR, u_value=1.0),
            # update u value, assume ground temp on lower surface (~10 degrees)
            Material(name="Roof", type=MaterialType.ROOF, u_value=0.5),
        ]  # update u value

    def _add_new_material():
        st.session_state.materials.append(Material())

    def _remove_material(material_id: UUID):
        st.session_state.materials = [_material for _material in st.session_state.materials if
                                      not _material.id == material_id]

    with st.expander("Materials", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.text("Name")
        with col2:
            st.text("Type")
        with col3:
            st.markdown("U Value (m<sup>2</sup>K)", unsafe_allow_html=True)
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
