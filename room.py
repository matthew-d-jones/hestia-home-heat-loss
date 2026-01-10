from dataclasses import dataclass, field
from materials import Material

from uuid import UUID, uuid4


@dataclass
class Surface:
    material: Material
    name: str = "New wall, floor or ceiling surface"
    area: float = 0  # m^2
    id: UUID = field(default_factory=uuid4)


@dataclass
class DoorOrWindow:
    material: Material
    area: float  # m^2
    wall_id: UUID  # The id of the wall the door or window is on
    id: UUID = field(default_factory=uuid4)


@dataclass
class Room:
    name: str = "New Room"
    surfaces: list[Surface] = field(default_factory=list)
    doors_and_windows: list[DoorOrWindow] = field(default_factory=list)
    volume: float = 0.0  # m^3
    air_changes_per_hour: float = 0.0
    id: UUID = field(default_factory=uuid4)
