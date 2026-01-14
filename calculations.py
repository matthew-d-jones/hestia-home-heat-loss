from uuid import UUID

import streamlit as st

from materials import Material
from room import DoorOrWindow, AirOrGround


def _get_material(material_id: UUID) -> Material:
    return next(
        _material
        for _material in st.session_state.materials
        if _material.id == material_id
    )


def _calculate_heat_loss_for_door_or_window(
    door_or_window: DoorOrWindow, delta_t_air: float
) -> float:
    material = _get_material(door_or_window.material_id)
    return delta_t_air * material.u_value * door_or_window.area  # Watts


def _calculate_heat_loss(
    design_outdoor_temperature: float,
    design_indoor_temperature: float,
    design_ground_temperature: float,
) -> tuple[float, list[float], float, float]:
    delta_t_air = design_indoor_temperature - design_outdoor_temperature
    air_change_heat_loss_by_room = [
        0.33 * room.volume * room.air_changes_per_hour * delta_t_air
        for room in st.session_state.rooms
    ]
    air_change_heat_loss = sum(air_change_heat_loss_by_room)

    delta_t_ground = design_indoor_temperature - design_ground_temperature
    conduction_heat_loss_by_room = []
    for room in st.session_state.rooms:
        heat_loss_by_conduction = 0
        for surface in room.surfaces:
            if surface.air_or_ground_contact == AirOrGround.AIR:
                delta_t = delta_t_air
            else:
                delta_t = delta_t_ground
            door_and_window_area = sum(
                [door_or_window.area for door_or_window in surface.doors_and_windows]
            )
            area = surface.area - door_and_window_area
            material = _get_material(surface.material_id)
            heat_loss = delta_t * material.u_value * area  # Watts
            heat_loss_from_doors_and_windows = sum(
                [
                    _calculate_heat_loss_for_door_or_window(door_or_window, delta_t)
                    for door_or_window in surface.doors_and_windows
                ]
            )
            heat_loss_by_conduction += heat_loss + heat_loss_from_doors_and_windows
        conduction_heat_loss_by_room.append(heat_loss_by_conduction)
    conduction_heat_loss = sum(conduction_heat_loss_by_room)

    return (
        air_change_heat_loss + conduction_heat_loss,
        [
            vent_heat_loss + conduct_heat_loss
            for vent_heat_loss, conduct_heat_loss in zip(
                air_change_heat_loss_by_room, conduction_heat_loss_by_room
            )
        ],
        air_change_heat_loss,
        conduction_heat_loss,
    )
