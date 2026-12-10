import streamlit as st

from hestia.initial_data import initialise_data
from hestia.ui.data import data_ui

st.title("Data View")

# Ensure data is initialized even when navigating directly to this page
initialise_data()

data_ui()
