"""Backward-compatible imports for heat-loss calculations."""

import streamlit as st

from hestia.calculations.heat_loss import (
    _calculate_heat_loss_for_door_or_window as _pure_door_window_heat_loss,
)
from hestia.calculations.heat_loss import (
    _get_material as _pure_get_material,
)
from hestia.calculations.heat_loss import (
    calculate_heat_loss as _calculate_heat_loss,
)
from hestia.calculations.heat_loss import (
    calculate_heat_loss_by_material_type as _calculate_heat_loss_by_material_type,
)
from hestia.calculations.heat_loss import (
    calculate_heat_loss_coefficients_for_configuration,
)
from hestia.calculations.heat_loss import (
    calculate_heat_loss_result as _calculate_heat_loss_result,
)


def _get_material(material_id):
    return _pure_get_material(material_id, st.session_state.materials)


def _calculate_heat_loss_for_door_or_window(door_or_window, delta_t_air):
    return _pure_door_window_heat_loss(
        door_or_window,
        delta_t_air,
        st.session_state.materials,
    )


def calculate_heat_loss_result(
    design_outdoor_temperature,
    design_indoor_temperature,
    design_ground_temperature,
):
    return _calculate_heat_loss_result(
        st.session_state.materials,
        st.session_state.rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    )


def calculate_heat_loss_coefficients():
    return calculate_heat_loss_coefficients_for_configuration(
        st.session_state.materials,
        st.session_state.rooms,
    )


def calculate_heat_loss_by_material_type(
    design_outdoor_temperature,
    design_indoor_temperature,
    design_ground_temperature,
):
    return _calculate_heat_loss_by_material_type(
        st.session_state.materials,
        st.session_state.rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    )


def calculate_heat_loss(
    design_outdoor_temperature,
    design_indoor_temperature,
    design_ground_temperature,
):
    return _calculate_heat_loss(
        st.session_state.materials,
        st.session_state.rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    )
