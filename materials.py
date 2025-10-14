from dataclasses import dataclass
from enum import StrEnum


class MaterialType(StrEnum):
    WALL = "Wall"
    FLOOR = "Floor"
    CEILING = "Ceiling"
    WINDOW = "Window"
    DOOR = "Door"


@dataclass
class Material:
    name: str = ""
    type: MaterialType = MaterialType.WALL
    u_value: float = 1.0

