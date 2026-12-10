from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from uuid import UUID

from hestia.calculations.heat_loss import (
    calculate_heat_loss_coefficients_for_configuration,
    calculate_heat_loss_result,
)
from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import DoorOrWindow, Room, WallFloorOrCeiling

DESIGN_TEMPERATURE_DEFAULTS = {
    "design_outdoor_temperature": -3.0,
    "design_indoor_temperature": 19.0,
    "design_ground_temperature": 10.0,
}


@dataclass
class ConfigurationSnapshot:
    materials: list[Material]
    rooms: list[Room]
    design_outdoor_temperature: float
    design_indoor_temperature: float
    design_ground_temperature: float


@dataclass
class HeatLossBreakdown:
    heat_loss_by_room: list[tuple[str, float]]
    air_change_heat_loss: float
    conduction_heat_loss: float
    heat_loss_by_material_type: dict[MaterialType, float]


@dataclass
class HomeImprovement:
    name: str
    recorded_at: datetime
    changes: list[str]
    heat_loss_before: float
    heat_loss_after: float
    heat_loss_breakdown: HeatLossBreakdown | None = None
    cost_gbp: float = 0.0
    air_loss_coefficient_before: float | None = None
    ground_loss_coefficient_before: float | None = None
    air_loss_coefficient_after: float | None = None
    ground_loss_coefficient_after: float | None = None

    @property
    def heat_loss_change(self) -> float:
        return self.heat_loss_after - self.heat_loss_before


def _has_state_value(session_state: Any, key: str) -> bool:
    try:
        return key in session_state
    except TypeError:
        return hasattr(session_state, key)


def _get_state_value(session_state: Any, key: str):
    if hasattr(session_state, "get"):
        return session_state.get(key)
    return getattr(session_state, key)


def _set_state_value(session_state: Any, key: str, value: object) -> None:
    if hasattr(session_state, "__setitem__"):
        session_state[key] = value
    else:
        setattr(session_state, key, value)


def _snapshot_current_configuration(session_state: object) -> ConfigurationSnapshot:
    return ConfigurationSnapshot(
        materials=deepcopy(_get_state_value(session_state, "materials")),
        rooms=deepcopy(_get_state_value(session_state, "rooms")),
        design_outdoor_temperature=_get_state_value(
            session_state, "design_outdoor_temperature"
        ),
        design_indoor_temperature=_get_state_value(
            session_state, "design_indoor_temperature"
        ),
        design_ground_temperature=_get_state_value(
            session_state, "design_ground_temperature"
        ),
    )


def _current_heat_loss(session_state: object) -> float:
    materials = _get_state_value(session_state, "materials")
    rooms = _get_state_value(session_state, "rooms")
    return calculate_heat_loss_result(
        materials,
        rooms,
        _get_state_value(session_state, "design_outdoor_temperature"),
        _get_state_value(session_state, "design_indoor_temperature"),
        _get_state_value(session_state, "design_ground_temperature"),
    ).total_heat_loss


def _current_heat_loss_breakdown(
    session_state: object,
) -> tuple[float, HeatLossBreakdown]:
    materials = _get_state_value(session_state, "materials")
    rooms = _get_state_value(session_state, "rooms")
    design_temperatures = (
        _get_state_value(session_state, "design_outdoor_temperature"),
        _get_state_value(session_state, "design_indoor_temperature"),
        _get_state_value(session_state, "design_ground_temperature"),
    )
    heat_loss_result = calculate_heat_loss_result(
        materials, rooms, *design_temperatures
    )

    return heat_loss_result.total_heat_loss, HeatLossBreakdown(
        heat_loss_by_room=[
            (room.name, room_heat_loss)
            for room, room_heat_loss in zip(
                rooms,
                heat_loss_result.heat_loss_by_room,
                strict=True,
            )
        ],
        air_change_heat_loss=heat_loss_result.air_change_heat_loss,
        conduction_heat_loss=heat_loss_result.conduction_heat_loss,
        heat_loss_by_material_type=heat_loss_result.heat_loss_by_material_type,
    )


def ensure_home_improvements_initialized(session_state: object) -> None:
    for key, default_value in DESIGN_TEMPERATURE_DEFAULTS.items():
        if not _has_state_value(session_state, key):
            _set_state_value(session_state, key, default_value)

    if not _has_state_value(session_state, "home_improvements"):
        _set_state_value(session_state, "home_improvements", [])

    if not _has_state_value(session_state, "home_improvement_baseline"):
        _set_state_value(
            session_state,
            "home_improvement_baseline",
            (
                _snapshot_current_configuration(session_state),
                _current_heat_loss(session_state),
            ),
        )


def record_home_improvement(
    session_state: object, name: str, cost_gbp: float = 0.0
) -> bool:
    baseline, heat_loss_before = _get_state_value(
        session_state, "home_improvement_baseline"
    )
    current_snapshot = _snapshot_current_configuration(session_state)
    changes = describe_configuration_changes(baseline, current_snapshot)
    if not changes:
        return False

    air_loss_coefficient_before, ground_loss_coefficient_before = (
        calculate_heat_loss_coefficients_for_configuration(
            baseline.materials, baseline.rooms
        )
    )
    air_loss_coefficient_after, ground_loss_coefficient_after = (
        calculate_heat_loss_coefficients_for_configuration(
            current_snapshot.materials, current_snapshot.rooms
        )
    )
    heat_loss_after, heat_loss_breakdown = _current_heat_loss_breakdown(session_state)
    improvements = _get_state_value(session_state, "home_improvements")
    improvements.append(
        HomeImprovement(
            name=name,
            recorded_at=datetime.now().astimezone(),
            changes=changes,
            heat_loss_before=heat_loss_before,
            heat_loss_after=heat_loss_after,
            heat_loss_breakdown=heat_loss_breakdown,
            cost_gbp=cost_gbp,
            air_loss_coefficient_before=air_loss_coefficient_before,
            ground_loss_coefficient_before=ground_loss_coefficient_before,
            air_loss_coefficient_after=air_loss_coefficient_after,
            ground_loss_coefficient_after=ground_loss_coefficient_after,
        )
    )
    _set_state_value(
        session_state,
        "home_improvement_baseline",
        (current_snapshot, heat_loss_after),
    )
    return True


def _display_value(value: object, unit: str = "") -> tuple[object, str]:
    if isinstance(value, float):
        display = f"{value:.2f}{unit}"
    else:
        display = f"{value}{unit}"
    return value, display


def _append_field_changes(
    changes: list[str],
    entity_label: str,
    before: dict[str, tuple[object, str]],
    after: dict[str, tuple[object, str]],
) -> None:
    for field_name in dict.fromkeys((*before, *after)):
        old_value = before.get(field_name)
        new_value = after.get(field_name)
        if old_value is None or new_value is None or old_value[0] != new_value[0]:
            old_display = old_value[1] if old_value else "not set"
            new_display = new_value[1] if new_value else "not set"
            changes.append(
                f"{entity_label}: {field_name} changed from "
                f"{old_display} to {new_display}"
            )


def _material_fields(material: Material) -> dict[str, tuple[object, str]]:
    return {
        "name": _display_value(material.name),
        "type": _display_value(material.type.value),
        "U-value": _display_value(material.u_value, " W/m²K"),
    }


def _room_fields(room: Room) -> dict[str, tuple[object, str]]:
    return {
        "name": _display_value(room.name),
        "volume": _display_value(room.volume, " m³"),
        "air changes per hour": _display_value(room.air_changes_per_hour),
    }


def _material_reference(
    material_id: UUID, materials_by_id: dict[UUID, Material]
) -> tuple[object, str]:
    material = materials_by_id.get(material_id)
    return material_id, material.name if material else "Unknown material"


def _surface_fields(
    surface: WallFloorOrCeiling, materials_by_id: dict[UUID, Material]
) -> dict[str, tuple[object, str]]:
    return {
        "name": _display_value(surface.name),
        "area": _display_value(surface.area, " m²"),
        "material": _material_reference(surface.material_id, materials_by_id),
        "contact": _display_value(surface.air_or_ground_contact.value),
    }


def _opening_fields(
    opening: DoorOrWindow, materials_by_id: dict[UUID, Material]
) -> dict[str, tuple[object, str]]:
    return {
        "area": _display_value(opening.area, " m²"),
        "material": _material_reference(opening.material_id, materials_by_id),
    }


def _surface_locations(
    rooms: list[Room],
) -> dict[UUID, tuple[str, WallFloorOrCeiling]]:
    return {
        surface.id: (room.name, surface)
        for room in rooms
        for surface in room.walls_floors_and_ceilings
    }


def _opening_locations(
    rooms: list[Room],
) -> dict[UUID, tuple[str, str, DoorOrWindow]]:
    return {
        opening.id: (room.name, surface.name, opening)
        for room in rooms
        for surface in room.walls_floors_and_ceilings
        for opening in surface.doors_and_windows
    }


def describe_configuration_changes(
    before: ConfigurationSnapshot, after: ConfigurationSnapshot
) -> list[str]:
    changes: list[str] = []
    for label, field_name in (
        ("Design outdoor temperature", "design_outdoor_temperature"),
        ("Design indoor temperature", "design_indoor_temperature"),
        ("Design ground temperature", "design_ground_temperature"),
    ):
        old_value = getattr(before, field_name)
        new_value = getattr(after, field_name)
        if old_value != new_value:
            changes.append(f"{label}: {old_value:.2f}°C to {new_value:.2f}°C")

    before_materials = {material.id: material for material in before.materials}
    after_materials = {material.id: material for material in after.materials}
    for material_id in dict.fromkeys((*before_materials, *after_materials)):
        old_material = before_materials.get(material_id)
        new_material = after_materials.get(material_id)
        if old_material is None:
            if new_material is not None:
                changes.append(f"Added material '{new_material.name}'")
        elif new_material is None:
            changes.append(f"Removed material '{old_material.name}'")
        else:
            _append_field_changes(
                changes,
                f"Material '{old_material.name}'",
                _material_fields(old_material),
                _material_fields(new_material),
            )

    before_rooms = {room.id: room for room in before.rooms}
    after_rooms = {room.id: room for room in after.rooms}
    for room_id in dict.fromkeys((*before_rooms, *after_rooms)):
        old_room = before_rooms.get(room_id)
        new_room = after_rooms.get(room_id)
        if old_room is None:
            if new_room is not None:
                changes.append(f"Added room '{new_room.name}'")
        elif new_room is None:
            changes.append(f"Removed room '{old_room.name}'")
        else:
            _append_field_changes(
                changes,
                f"Room '{old_room.name}'",
                _room_fields(old_room),
                _room_fields(new_room),
            )

    before_surfaces = _surface_locations(before.rooms)
    after_surfaces = _surface_locations(after.rooms)
    before_materials_by_id = before_materials
    after_materials_by_id = after_materials
    for surface_id in dict.fromkeys((*before_surfaces, *after_surfaces)):
        old_location = before_surfaces.get(surface_id)
        new_location = after_surfaces.get(surface_id)
        if old_location is None:
            if new_location is not None:
                room_name, surface = new_location
                changes.append(f"Added surface '{surface.name}' in room '{room_name}'")
        elif new_location is None:
            room_name, surface = old_location
            changes.append(f"Removed surface '{surface.name}' from room '{room_name}'")
        else:
            old_room_name, old_surface = old_location
            new_room_name, new_surface = new_location
            old_fields = _surface_fields(old_surface, before_materials_by_id)
            new_fields = _surface_fields(new_surface, after_materials_by_id)
            if old_room_name != new_room_name:
                old_fields["room"] = _display_value(old_room_name)
                new_fields["room"] = _display_value(new_room_name)
            _append_field_changes(
                changes,
                f"Surface '{old_surface.name}'",
                old_fields,
                new_fields,
            )

    before_openings = _opening_locations(before.rooms)
    after_openings = _opening_locations(after.rooms)
    for opening_id in dict.fromkeys((*before_openings, *after_openings)):
        old_location = before_openings.get(opening_id)
        new_location = after_openings.get(opening_id)
        if old_location is None:
            if new_location is not None:
                room_name, surface_name, _opening = new_location
                changes.append(
                    f"Added door or window in '{room_name} / {surface_name}'"
                )
        elif new_location is None:
            room_name, surface_name, _opening = old_location
            changes.append(
                f"Removed door or window from '{room_name} / {surface_name}'"
            )
        else:
            old_room, old_surface, old_opening = old_location
            new_room, new_surface, new_opening = new_location
            old_fields = _opening_fields(old_opening, before_materials_by_id)
            new_fields = _opening_fields(new_opening, after_materials_by_id)
            if (old_room, old_surface) != (new_room, new_surface):
                old_fields["location"] = _display_value(f"{old_room} / {old_surface}")
                new_fields["location"] = _display_value(f"{new_room} / {new_surface}")
            _append_field_changes(
                changes,
                f"Door or window in '{old_room} / {old_surface}'",
                old_fields,
                new_fields,
            )

    return changes
