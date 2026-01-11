from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID, uuid4


class MaterialType(StrEnum):
    WALL = "Wall"
    SUSPENDED_FLOOR = "Suspended Floor"
    SOLID_FLOOR = "Solid Floor"
    ROOF = "Roof"
    WINDOW = "Window"
    DOOR = "Door"


@dataclass
class Material:
    id: UUID = field(default_factory=uuid4)
    name: str = ""
    type: MaterialType = MaterialType.WALL
    u_value: float = 1.0  # W / m^2 K
