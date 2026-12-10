"""Backward-compatible imports for home improvement tracking."""

import streamlit as st

from hestia.calculations.energy_costs import calculate_payback_time_years
from hestia.improvements.home_improvements import (
    ConfigurationSnapshot,
    HeatLossBreakdown,
    HomeImprovement,
    describe_configuration_changes,
)
from hestia.improvements.home_improvements import (
    ensure_home_improvements_initialized as _ensure_initialized,
)
from hestia.improvements.home_improvements import (
    record_home_improvement as _record_improvement,
)

__all__ = [
    "ConfigurationSnapshot",
    "HeatLossBreakdown",
    "HomeImprovement",
    "calculate_payback_time_years",
    "describe_configuration_changes",
    "ensure_home_improvements_initialized",
    "record_home_improvement",
]


def ensure_home_improvements_initialized():
    _ensure_initialized(st.session_state)


def record_home_improvement(name: str, cost_gbp: float = 0.0) -> bool:
    return _record_improvement(st.session_state, name, cost_gbp)
