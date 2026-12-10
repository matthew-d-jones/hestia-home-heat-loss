from dataclasses import dataclass
from uuid import UUID

from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import AirOrGround, DoorOrWindow, Room


@dataclass
class HeatLossResult:
    total_heat_loss: float
    heat_loss_by_room: list[float]
    air_change_heat_loss: float
    conduction_heat_loss: float
    heat_loss_by_material_type: dict[MaterialType, float]


def _get_material(material_id: UUID, materials: list[Material]) -> Material:
    return next(_material for _material in materials if _material.id == material_id)


def _get_material_from_lookup(
    materials_by_id: dict[UUID, Material], material_id: UUID
) -> Material:
    try:
        return materials_by_id[material_id]
    except KeyError:
        raise StopIteration from None


def _calculate_heat_loss_for_door_or_window(
    door_or_window: DoorOrWindow,
    delta_t_air: float,
    materials: list[Material],
) -> float:
    material = _get_material(door_or_window.material_id, materials)
    return delta_t_air * material.u_value * door_or_window.area  # Watts


def calculate_heat_loss_result(
    materials: list[Material],
    rooms: list[Room],
    design_outdoor_temperature: float,
    design_indoor_temperature: float,
    design_ground_temperature: float,
) -> HeatLossResult:
    delta_t_air = design_indoor_temperature - design_outdoor_temperature
    delta_t_ground = design_indoor_temperature - design_ground_temperature
    materials_by_id = {material.id: material for material in materials}
    air_change_heat_loss_by_room = [
        0.33 * room.volume * room.air_changes_per_hour * delta_t_air for room in rooms
    ]
    air_change_heat_loss = sum(air_change_heat_loss_by_room)
    conduction_heat_loss_by_room: list[float] = []
    heat_loss_by_material_type: dict[MaterialType, float] = {}

    for room in rooms:
        room_conduction_heat_loss = 0.0
        for surface in room.walls_floors_and_ceilings:
            is_ground_contact = surface.air_or_ground_contact is AirOrGround.GROUND
            delta_t = delta_t_ground if is_ground_contact else delta_t_air
            surface_material = _get_material_from_lookup(
                materials_by_id, surface.material_id
            )
            openings_area = sum(opening.area for opening in surface.doors_and_windows)
            surface_heat_loss = (
                delta_t * surface_material.u_value * (surface.area - openings_area)
            )
            room_conduction_heat_loss += surface_heat_loss
            heat_loss_by_material_type[surface_material.type] = (
                heat_loss_by_material_type.get(surface_material.type, 0.0)
                + surface_heat_loss
            )

            for opening in surface.doors_and_windows:
                opening_material = _get_material_from_lookup(
                    materials_by_id, opening.material_id
                )
                opening_heat_loss = delta_t * opening_material.u_value * opening.area
                room_conduction_heat_loss += opening_heat_loss
                heat_loss_by_material_type[opening_material.type] = (
                    heat_loss_by_material_type.get(opening_material.type, 0.0)
                    + opening_heat_loss
                )

        conduction_heat_loss_by_room.append(room_conduction_heat_loss)

    conduction_heat_loss = sum(conduction_heat_loss_by_room)
    return HeatLossResult(
        total_heat_loss=air_change_heat_loss + conduction_heat_loss,
        heat_loss_by_room=[
            vent_heat_loss + conduct_heat_loss
            for vent_heat_loss, conduct_heat_loss in zip(
                air_change_heat_loss_by_room,
                conduction_heat_loss_by_room,
                strict=True,
            )
        ],
        air_change_heat_loss=air_change_heat_loss,
        conduction_heat_loss=conduction_heat_loss,
        heat_loss_by_material_type=heat_loss_by_material_type,
    )


def calculate_heat_loss_coefficients(
    materials: list[Material], rooms: list[Room]
) -> tuple[float, float]:
    return calculate_heat_loss_coefficients_for_configuration(materials, rooms)


def calculate_heat_loss_coefficients_for_configuration(
    materials: list[Material], rooms: list[Room]
) -> tuple[float, float]:
    materials_by_id = {material.id: material for material in materials}
    air_coefficient = sum(
        0.33 * room.volume * room.air_changes_per_hour for room in rooms
    )
    ground_coefficient = 0.0

    for room in rooms:
        for surface in room.walls_floors_and_ceilings:
            surface_material = _get_material_from_lookup(
                materials_by_id, surface.material_id
            )
            openings_area = sum(opening.area for opening in surface.doors_and_windows)
            surface_coefficient = surface_material.u_value * (
                surface.area - openings_area
            )
            if surface.air_or_ground_contact is AirOrGround.GROUND:
                ground_coefficient += surface_coefficient
            else:
                air_coefficient += surface_coefficient

            for opening in surface.doors_and_windows:
                opening_material = _get_material_from_lookup(
                    materials_by_id, opening.material_id
                )
                opening_coefficient = opening_material.u_value * opening.area
                if surface.air_or_ground_contact is AirOrGround.GROUND:
                    ground_coefficient += opening_coefficient
                else:
                    air_coefficient += opening_coefficient

    return air_coefficient, ground_coefficient


def calculate_heat_loss_by_material_type(
    materials: list[Material],
    rooms: list[Room],
    design_outdoor_temperature: float,
    design_indoor_temperature: float,
    design_ground_temperature: float,
) -> dict[MaterialType, float]:
    return calculate_heat_loss_result(
        materials,
        rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    ).heat_loss_by_material_type


def calculate_heat_loss(
    materials: list[Material],
    rooms: list[Room],
    design_outdoor_temperature: float,
    design_indoor_temperature: float,
    design_ground_temperature: float,
) -> tuple[float, list[float], float, float]:
    result = calculate_heat_loss_result(
        materials,
        rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    )
    return (
        result.total_heat_loss,
        result.heat_loss_by_room,
        result.air_change_heat_loss,
        result.conduction_heat_loss,
    )
