import streamlit as st

from data_interface import data_ui
from initial_data import initialise_data

st.title("Data View")

# Ensure data is initialized even when navigating directly to this page
initialise_data()

data_ui()
