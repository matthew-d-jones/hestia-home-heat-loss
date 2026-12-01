import plotly.graph_objects as go
import streamlit as st

from materials import MaterialType


def display_heat_loss_pie_charts(
    key_prefix: str,
    room_names: list[str],
    heat_loss_by_room: list[float],
    air_change_heat_loss: float,
    conduction_heat_loss: float,
    heat_loss_by_material_type: dict[MaterialType, float],
) -> None:
    fig = go.Figure(data=[go.Pie(labels=room_names, values=heat_loss_by_room)])
    st.text("Heat loss by room:")
    st.plotly_chart(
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
    st.text("Heat loss by type:")
    st.plotly_chart(
        fig2, theme="streamlit", width="stretch", key=f"{key_prefix}_by_type"
    )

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
        st.plotly_chart(
            fig3,
            theme="streamlit",
            width="stretch",
            key=f"{key_prefix}_by_material_type",
        )
    else:
        st.info("No positive heat loss by material type to display.")
