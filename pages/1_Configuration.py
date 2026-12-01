import plotly.graph_objects as go
import streamlit as st

from calculations import calculate_heat_loss, calculate_heat_loss_by_material_type
from home_improvements import (
    ensure_home_improvements_initialized,
    record_home_improvement,
)
from initial_data import initialise_data
from materials import MaterialType
from materials_interface import materials_ui
from materials_swapper import material_swapper_ui
from rooms_interface import rooms_ui
from save_and_load import (
    SAVE_FILE_NAME,
    load_session_state,
    serialize_session_state,
)


def _record_home_improvement() -> None:
    name = st.session_state.home_improvement_name.strip()
    if not name:
        st.session_state.home_improvement_feedback = (
            "warning",
            "Enter a name for this home improvement.",
        )
        return

    if record_home_improvement(name):
        st.session_state.home_improvement_feedback = (
            "success",
            f"Recorded '{name}'.",
        )
        st.session_state.home_improvement_name = (
            f"Home improvement {len(st.session_state.home_improvements) + 1}"
        )
    else:
        st.session_state.home_improvement_feedback = (
            "info",
            "No configuration changes to record.",
        )


def main_ui():
    st.title("Configuration")

    initialise_data()
    ensure_home_improvements_initialized()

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
    st.button("Record current changes", on_click=_record_home_improvement)
    if "home_improvement_feedback" in st.session_state:
        feedback_type, feedback_message = st.session_state.home_improvement_feedback
        getattr(st, feedback_type)(feedback_message)

    with st.sidebar:
        st.download_button(
            "Save",
            data=serialize_session_state(),
            file_name=SAVE_FILE_NAME,
            mime="application/octet-stream",
        )
        uploaded_file = st.file_uploader("Load session file")
        st.caption("Only load session files from sources you trust.")
        st.button(
            "Load session",
            on_click=load_session_state,
            args=(uploaded_file,),
            disabled=uploaded_file is None,
        )

        heat_loss, heat_loss_by_room, air_change_heat_loss, conduction_heat_loss = (
            calculate_heat_loss(
                design_outdoor_temperature,
                design_indoor_temperature,
                design_ground_temperature,
            )
        )
        heat_loss_by_material_type = calculate_heat_loss_by_material_type(
            design_outdoor_temperature,
            design_indoor_temperature,
            design_ground_temperature,
        )
        st.markdown(f"Total heat loss: {heat_loss:.2f} W")
        _display_pie_charts(
            air_change_heat_loss,
            conduction_heat_loss,
            heat_loss_by_room,
            heat_loss_by_material_type,
        )


def _display_pie_charts(
    air_change_heat_loss: float,
    conduction_heat_loss: float,
    heat_loss_by_room: list[float],
    heat_loss_by_material_type: dict[MaterialType, float],
) -> None:
    fig = go.Figure(
        data=[
            go.Pie(
                labels=[room.name for room in st.session_state.rooms],
                values=heat_loss_by_room,
            )
        ]
    )
    st.text("Heat loss by room:")
    st.plotly_chart(fig, theme="streamlit", width="stretch")
    st.text("Heat loss by type:")
    fig2 = go.Figure(
        data=[
            go.Pie(
                labels=["Ventilation Heat Loss", "Conduction Heat Loss"],
                values=[air_change_heat_loss, conduction_heat_loss],
            )
        ]
    )
    st.plotly_chart(fig2, theme="streamlit", width="stretch")
    st.text("Conductive heat loss by surface type:")
    positive_heat_loss_by_material_type = {
        material_type.value: heat_loss
        for material_type, heat_loss in heat_loss_by_material_type.items()
        if heat_loss > 0
    }
    if positive_heat_loss_by_material_type:
        fig3 = go.Figure(
            data=[
                go.Pie(
                    labels=list(positive_heat_loss_by_material_type),
                    values=list(positive_heat_loss_by_material_type.values()),
                )
            ]
        )
        st.plotly_chart(fig3, theme="streamlit", width="stretch")
    else:
        st.info("No positive heat loss by material type to display.")


main_ui()
