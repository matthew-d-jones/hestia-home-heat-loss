"""Backward-compatible imports for material swapping."""

import streamlit as st

from hestia.ui.materials_swapper import (
    _swap_material,
    get_material_by_name,
    material_swapper_ui,
)

__all__ = ["_swap_material", "get_material_by_name", "material_swapper_ui", "st"]
__all__ = ["_swap_material", "get_material_by_name", "material_swapper_ui"]
