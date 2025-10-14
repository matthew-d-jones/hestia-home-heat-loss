import streamlit as st

from materials import MaterialType, Material


def main_ui():
    st.set_page_config(layout="wide")
    st.title("Heat Loss Calcs")

    _main_params_ui()
    _materials_ui()
    _rooms_ui()


def _materials_ui():
    materials = [Material(name="Solid Brick", type=MaterialType.WALL),
                 Material(name="Insulated Cavity", type=MaterialType.WALL),
                 Material(name="PVC Double Glazed", type=MaterialType.WINDOW)]

    def _add_new_material():
        materials.append(Material())

    with st.expander("Materials", expanded=True):
        col1, col2, col3, col4, col5, col6 = st.columns(6)
        with col1:
            st.text("Name")
        with col2:
            st.text("Type")
        with col3:
            st.text("U Value (UNITS)")
        for material_number, material in enumerate(materials):
            with col1:
                st.text_input(key=f"name_{material_number}", label="Material Name", value=material.name,
                              label_visibility="collapsed")
            with col2:
                st.selectbox(key=f"type_{material_number}", label="Material", options=list(MaterialType),
                             index=list(MaterialType).index(material.type), label_visibility="collapsed")
            with col3:
                st.number_input(key=f"u_value_{material_number}", label="U Value", value=material.u_value,
                                label_visibility="collapsed")

        st.button(label="Add material", on_click=_add_new_material)


def _main_params_ui():
    with st.expander("Main Parameters", expanded=True):
        design_outdoor_temperature = st.number_input(label="Design Outdoor Temperature (degrees C)", value=-3.0)
        design_indoor_temperature = st.number_input(label="Design Indoor Temperature (degrees C)", value=19.0)


def _rooms_ui():
    pass


main_ui()
