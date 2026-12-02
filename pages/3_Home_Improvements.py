import streamlit as st

from heat_loss_charts import display_heat_loss_pie_charts
from home_improvements import ensure_home_improvements_initialized
from initial_data import initialise_data

st.title("Home Improvements")

initialise_data()
ensure_home_improvements_initialized()

home_improvements = st.session_state.home_improvements
if not home_improvements:
    st.info(
        "No home improvements recorded yet. Make configuration changes and record "
        "them from the Configuration page."
    )
else:
    for index in reversed(range(len(home_improvements))):
        improvement = home_improvements[index]
        with st.container(border=True):
            st.subheader(improvement.name)
            st.caption(
                f"Recorded {improvement.recorded_at.strftime('%Y-%m-%d %H:%M %Z')}"
            )

            before_col, after_col, change_col = st.columns(3)
            before_col.metric(
                "Heat loss before", f"{improvement.heat_loss_before:.2f} W"
            )
            after_col.metric("Heat loss after", f"{improvement.heat_loss_after:.2f} W")
            change_col.metric(
                "Change in heat loss",
                f"{improvement.heat_loss_change:+.2f} W",
                delta_color="inverse",
            )

            heat_loss_breakdown = getattr(improvement, "heat_loss_breakdown", None)
            if heat_loss_breakdown is None:
                st.info(
                    "Heat loss charts are not available for this saved improvement."
                )
            else:
                display_heat_loss_pie_charts(
                    key_prefix=f"home_improvement_{index}",
                    room_names=[
                        room_name
                        for room_name, _ in heat_loss_breakdown.heat_loss_by_room
                    ],
                    heat_loss_by_room=[
                        heat_loss
                        for _, heat_loss in heat_loss_breakdown.heat_loss_by_room
                    ],
                    air_change_heat_loss=heat_loss_breakdown.air_change_heat_loss,
                    conduction_heat_loss=heat_loss_breakdown.conduction_heat_loss,
                    heat_loss_by_material_type=(
                        heat_loss_breakdown.heat_loss_by_material_type
                    ),
                    horizontal=True,
                )

            with st.expander("Configuration changes", expanded=False):
                for change in improvement.changes:
                    st.write(change)
