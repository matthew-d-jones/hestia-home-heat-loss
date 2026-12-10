import streamlit as st

from hestia.calculations.energy_costs import calculate_payback_time_years
from hestia.improvements.home_improvements import ensure_home_improvements_initialized
from hestia.initial_data import initialise_data
from hestia.ui.charts import display_heat_loss_pie_charts
from hestia.ui.data import calculate_average_yearly_cost

st.title("Home Improvements")

initialise_data()
ensure_home_improvements_initialized(st.session_state)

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
            cost_gbp = getattr(improvement, "cost_gbp", None)
            if cost_gbp is None:
                st.caption("Improvement cost: Not recorded")
            else:
                st.caption(f"Improvement cost: £{cost_gbp:.2f}")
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

            air_loss_before = getattr(improvement, "air_loss_coefficient_before", None)
            ground_loss_before = getattr(
                improvement, "ground_loss_coefficient_before", None
            )
            air_loss_after = getattr(improvement, "air_loss_coefficient_after", None)
            ground_loss_after = getattr(
                improvement, "ground_loss_coefficient_after", None
            )
            if (
                isinstance(air_loss_before, (int, float))
                and isinstance(ground_loss_before, (int, float))
                and isinstance(air_loss_after, (int, float))
                and isinstance(ground_loss_after, (int, float))
            ):
                yearly_cost_before = calculate_average_yearly_cost(
                    float(air_loss_before), float(ground_loss_before)
                )
                yearly_cost_after = calculate_average_yearly_cost(
                    float(air_loss_after), float(ground_loss_after)
                )
                st.markdown("**Average yearly heating cost (historical data)**")
                st.caption(
                    "Averages all available historical years using the Data page "
                    "cost, efficiency, and temperature assumptions."
                )
                cost_before_col, cost_after_col, cost_change_col = st.columns(3)
                cost_before_col.metric(
                    "Before improvement", f"£{yearly_cost_before:.2f}"
                )
                cost_after_col.metric("After improvement", f"£{yearly_cost_after:.2f}")
                cost_change_col.metric(
                    "Yearly cost change",
                    f"£{yearly_cost_after - yearly_cost_before:+.2f}",
                    delta_color="inverse",
                )

                annual_savings_gbp = yearly_cost_before - yearly_cost_after
                if cost_gbp is None:
                    payback_time = None
                else:
                    payback_time = calculate_payback_time_years(
                        float(cost_gbp),
                        annual_savings_gbp,
                    )

                if payback_time is None:
                    payback_display = "Not available"
                else:
                    payback_display = f"{payback_time:.2f} years"
                st.metric("Payback time", payback_display)
            else:
                st.info(
                    "Historical yearly cost estimates are unavailable for this "
                    "saved improvement."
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
