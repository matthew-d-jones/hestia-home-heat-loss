import streamlit as st

from hestia.calculations.heat_loss import calculate_heat_loss_result
from hestia.improvements.home_improvements import (
    ensure_home_improvements_initialized,
    record_home_improvement,
)
from hestia.initial_data import initialise_data
from hestia.persistence.session import (
    SAVE_FILE_NAME,
    load_session_state,
    serialize_session_state,
)
from hestia.ui.charts import display_heat_loss_pie_charts
from hestia.ui.materials import materials_ui
from hestia.ui.materials_swapper import material_swapper_ui
from hestia.ui.rooms import rooms_ui


def _record_home_improvement() -> None:
    name = st.session_state.home_improvement_name.strip()
    if not name:
        st.session_state.home_improvement_feedback = (
            "warning",
            "Enter a name for this home improvement.",
        )
        return

    if record_home_improvement(
        st.session_state,
        name,
        st.session_state.home_improvement_cost,
    ):
        st.session_state.home_improvement_feedback = (
            "success",
            f"Recorded '{name}'.",
        )
        st.session_state.home_improvement_cost = 0.0
        st.session_state.home_improvement_name = (
            f"Home improvement {len(st.session_state.home_improvements) + 1}"
        )
    else:
        st.session_state.home_improvement_feedback = (
            "info",
            "No configuration changes to record.",
        )


def _load_session(uploaded_file) -> None:
    st.session_state = load_session_state(uploaded_file)


def main_ui():
    st.title("Configuration")

    initialise_data()
    ensure_home_improvements_initialized(st.session_state)

    with st.expander("Main Parameters", expanded=False):
        st.info(
            "Set the design temperatures here. These are used to arrive at a "
            "maximum heat loss figure which is useful for determining the "
            "appropriate size of boiler or heat pump for the configured building."
        )

        design_outdoor_temperature = st.number_input(
            label="Design Outdoor Temperature (degrees C)",
            key="design_outdoor_temperature",
        )
        design_indoor_temperature = st.number_input(
            label="Design Indoor Temperature (degrees C)",
            key="design_indoor_temperature",
        )
        design_ground_temperature = st.number_input(
            label="Design Ground Temperature (degrees C)",
            key="design_ground_temperature",
        )

    materials_ui()
    material_swapper_ui()
    rooms_ui()

    st.subheader("Record a home improvement")
    if "home_improvement_name" not in st.session_state:
        st.session_state.home_improvement_name = (
            f"Home improvement {len(st.session_state.home_improvements) + 1}"
        )
    st.text_input("Name", key="home_improvement_name")
    st.number_input(
        "Cost (£)",
        min_value=0.0,
        step=100.0,
        format="%.2f",
        key="home_improvement_cost",
    )
    st.button("Record current changes", on_click=_record_home_improvement)
    if "home_improvement_feedback" in st.session_state:
        feedback_type, feedback_message = st.session_state.home_improvement_feedback
        getattr(st, feedback_type)(feedback_message)

    with st.sidebar:
        st.download_button(
            "Save",
            data=serialize_session_state(st.session_state),
            file_name=SAVE_FILE_NAME,
            mime="application/octet-stream",
        )
        uploaded_file = st.file_uploader("Load session file")
        st.caption("Only load session files from sources you trust.")
        st.button(
            "Load session",
            on_click=_load_session,
            args=(uploaded_file,),
            disabled=uploaded_file is None,
        )

        heat_loss_result = calculate_heat_loss_result(
            st.session_state.materials,
            st.session_state.rooms,
            design_outdoor_temperature,
            design_indoor_temperature,
            design_ground_temperature,
        )
        st.markdown(f"Total heat loss: {heat_loss_result.total_heat_loss:.2f} W")
        display_heat_loss_pie_charts(
            "configuration",
            [room.name for room in st.session_state.rooms],
            heat_loss_result.heat_loss_by_room,
            heat_loss_result.air_change_heat_loss,
            heat_loss_result.conduction_heat_loss,
            heat_loss_result.heat_loss_by_material_type,
        )


main_ui()
