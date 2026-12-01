import streamlit as st

st.set_page_config(page_title="Heat Loss Calculator", page_icon="🏠", layout="wide")

st.title("🏠 Heat Loss Calculator")

st.markdown("""
Welcome to the Heat Loss Calculator application.

Use the sidebar to navigate between pages:
- **Configuration**: Configure temperatures, materials, and rooms
- **Data**: Get an idea of energy use and cost using real temperature data
- **Home Improvements**: Record and review configuration changes and their impact on heat loss

### Development TODO list
- More highly configurable energy tariff controls, energy cost between certain times (day/night rate)
""")

st.info("👈 Select a page from the sidebar to get started")
