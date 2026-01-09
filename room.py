from dataclasses import dataclass
from materials import Material

@dataclass
class ExternalWall:
    material: Material
    area: float  # m^2


@dataclass
class DoorOrWindow:
    material: Material
    area: float  # m^2


@dataclass
class Room:
    name: str
    external_walls: list[ExternalWall]
    doors_and_windows: list[DoorOrWindow]
    volume: float  # m^3
