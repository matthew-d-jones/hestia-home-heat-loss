import plotly.graph_objects as go
import streamlit as st

from calculations import calculate_heat_loss, calculate_heat_loss_by_material_type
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


def main_ui():
    st.title("Configuration")

    with st.expander("Main Parameters", expanded=False):
        st.info(
            "Set the design temperatures here. These are used to arrive at a "
            "maximum heat loss figure which is useful for determining the "
            "appropriate size of boiler or heat pump for the configured building."
        )

        design_outdoor_temperature = st.number_input(
            label="Design Outdoor Temperature (degrees C)", value=-3.0
        )
        design_indoor_temperature = st.number_input(
            label="Design Indoor Temperature (degrees C)", value=19.0
        )
        design_ground_temperature = st.number_input(
            label="Design Ground Temperature (degrees C)", value=10.0
        )

    initialise_data()
    materials_ui()
    material_swapper_ui()
    rooms_ui()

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
