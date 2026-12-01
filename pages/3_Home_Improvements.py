import streamlit as st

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
    for improvement in reversed(home_improvements):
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

            st.markdown("**Configuration changes**")
            for change in improvement.changes:
                st.write(change)
