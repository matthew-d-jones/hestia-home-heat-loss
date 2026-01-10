from dataclasses import dataclass, field
from materials import Material
from uuid import uuid4, UUID

@dataclass
class ExternalWall:
    material: Material
    area: float  # m^2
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
    external_walls: list[ExternalWall] = field(default_factory=list)
    doors_and_windows: list[DoorOrWindow] = field(default_factory=list)
    volume: float = 0  # m^3
    id: UUID = field(default_factory=uuid4)
