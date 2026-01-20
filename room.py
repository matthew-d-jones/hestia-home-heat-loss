from dataclasses import dataclass, field

from uuid import UUID, uuid4
from enum import StrEnum, auto


class AirOrGround(StrEnum):
    GROUND = auto()
    AIR = auto()


@dataclass
class DoorOrWindow:
    material_id: UUID
    area: float  # m^2
    id: UUID = field(default_factory=uuid4)


@dataclass
class WallFloorOrCeiling:  # TODO "External component"?
    material_id: UUID
    name: str = "New wall, floor or ceiling"
    area: float = 0  # m^2
    doors_and_windows: list[DoorOrWindow] = field(default_factory=list)
    id: UUID = field(default_factory=uuid4)
    air_or_ground_contact: AirOrGround = AirOrGround.AIR
    is_in_contact_with_ground: bool = False  # If False, assume in contact with air


@dataclass
class Room:
    name: str = "New Room"
    walls_floors_and_ceilings: list[WallFloorOrCeiling] = field(default_factory=list)
    volume: float = 0.0  # m^3
    air_changes_per_hour: float = 0.0
    id: UUID = field(default_factory=uuid4)
