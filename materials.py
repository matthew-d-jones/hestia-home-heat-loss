from dataclasses import dataclass
from enum import StrEnum


class MaterialType(StrEnum):
    WALL = "Wall"
    SUSPENDED_FLOOR = "Suspended Floor"
    SOLID_FLOOR = "Solid Floor"
    ROOF = "Roof"
    WINDOW = "Window"
    DOOR = "Door"


@dataclass
class Material:
    name: str = ""
    type: MaterialType = MaterialType.WALL
    u_value: float = 1.0

