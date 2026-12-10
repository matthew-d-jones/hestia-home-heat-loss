import plotly.graph_objects as go
import streamlit as st

from hestia.domain.materials import MaterialType


def display_heat_loss_pie_charts(
    key_prefix: str,
    room_names: list[str],
    heat_loss_by_room: list[float],
    air_change_heat_loss: float,
    conduction_heat_loss: float,
    heat_loss_by_material_type: dict[MaterialType, float],
    horizontal: bool = False,
) -> None:
    if horizontal:
        room_chart_container, type_chart_container, material_chart_container = (
            st.columns(3)
        )
    else:
        room_chart_container = type_chart_container = material_chart_container = st

    fig = go.Figure(data=[go.Pie(labels=room_names, values=heat_loss_by_room)])
    room_chart_container.text("Heat loss by room:")
    room_chart_container.plotly_chart(
        fig, theme="streamlit", width="stretch", key=f"{key_prefix}_by_room"
    )

    fig2 = go.Figure(
        data=[
            go.Pie(
                labels=["Ventilation Heat Loss", "Conduction Heat Loss"],
                values=[air_change_heat_loss, conduction_heat_loss],
            )
        ]
    )
    type_chart_container.text("Heat loss by type:")
    type_chart_container.plotly_chart(
        fig2, theme="streamlit", width="stretch", key=f"{key_prefix}_by_type"
    )

    material_chart_container.text("Conductive heat loss by surface type:")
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
        material_chart_container.plotly_chart(
            fig3,
            theme="streamlit",
            width="stretch",
            key=f"{key_prefix}_by_material_type",
        )
    else:
        material_chart_container.info(
            "No positive heat loss by material type to display."
        )
