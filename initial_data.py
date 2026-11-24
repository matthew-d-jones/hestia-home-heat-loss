from enum import StrEnum, auto
from typing import Literal

import streamlit as st

from materials import Material, MaterialType
from room import AirOrGround, DoorOrWindow, Room, WallFloorOrCeiling


class Building(StrEnum):
    HOUSE = auto()
    HOUSE_INITIAL = auto()
    WORKSHOP = auto()


BUILDING: Literal[Building.HOUSE_INITIAL] = Building.HOUSE_INITIAL
SINGLE_STORY_HEIGHT = 2.8


def initialise_data():
    # https://www.designingbuildings.co.uk/wiki/U-values
    if "materials" not in st.session_state:
        solid_wall = Material(
            name="Solid Brick (225mm)", type=MaterialType.WALL, u_value=2.16
        )
        ceiling_200 = Material(
            name="Ceiling (200mm rockwool insulation)",
            type=MaterialType.ROOF,
            u_value=0.15,
        )
        double_glazing = Material(
            name="PVC Double Glazed", type=MaterialType.WINDOW, u_value=1.8
        )
        suspended_floor = Material(
            name="Uninsulated Suspended Floor",
            type=MaterialType.SUSPENDED_FLOOR,
            u_value=0.9,  # assuming roughly perimeter/area = 1.0 from https://www.gov.scot/binaries/content/documents/govscot/publications/advice-and-guidance/2020/02/tables-of-u-values-and-thermal-conductivity/documents/6-c---u-values-of-ground-floors-and-basements/6-c---u-values-of-ground-floors-and-basements/govscot%3Adocument/6.C%2B-%2BU-values%2Bof%2Bground%2Bfloors%2Band%2Bbasements%2B%2B.pdf
        )
        insulated_suspended_floor = Material(
            name="Insulated Suspended Floor, 100mm rockwool",
            type=MaterialType.SUSPENDED_FLOOR,
            u_value=0.3,
        )
        solid_wood_door = Material(
            name="Solid Timber Door", type=MaterialType.DOOR, u_value=3.0
        )
        pvc_door = Material(name="uPVC Door", type=MaterialType.DOOR, u_value=1.8)
        solid_floor = Material(
            name="Solid Floor", type=MaterialType.SOLID_FLOOR, u_value=1.1
        )
        insulated_slab_floor = Material(
            name="Insulated Slab Floor (100mm concrete, 100mm PIR)",
            type=MaterialType.SOLID_FLOOR,
            u_value=0.2,
        )
        roof_panel = Material(
            name="Kingspan QuadCore KS1000RW Roof Panel (100mm)",
            type=MaterialType.ROOF,
            u_value=0.18,
        )
        opentherm_120_wall = Material(
            name="OpenTherm 120mm only", type=MaterialType.WALL, u_value=0.26
        )
        cavity_wall = Material(
            name="Insulated Cavity", type=MaterialType.WALL, u_value=0.2
        )
        wood_double_glazed_door = Material(
            name="Wood Double Glazed Door", type=MaterialType.DOOR, u_value=2.0
        )
        solid_insulated_ceiling = Material(
            name="Solid Insulated Ceiling (use for kitchen ceiling Tollerton)",
            type=MaterialType.ROOF,
            u_value=0.2,
        )
        composite_door = Material(
            name="Composite Door", type=MaterialType.DOOR, u_value=1.5
        )
        st.session_state.materials = [
            insulated_slab_floor,
            insulated_suspended_floor,
            roof_panel,
            opentherm_120_wall,
            solid_wall,
            cavity_wall,
            solid_insulated_ceiling,
            Material(
                name="EWI (80mm Wood Fibre + 225mm Solid Brick)",
                type=MaterialType.WALL,
                u_value=1.0 / ((0.225 / 2.0) + (0.08 / 0.04)),
            ),
            Material(
                name="EWI (100mm Wood Fibre + 225mm Solid Brick)",
                type=MaterialType.WALL,
                u_value=1.0 / ((0.225 / 2.0) + (0.1 / 0.04)),
            ),
            Material(
                name="EWI (120mm Wood Fibre + 225mm Solid Brick)",
                type=MaterialType.WALL,
                u_value=1.0 / ((0.225 / 2.0) + (0.12 / 0.04)),
            ),
            Material(
                name="Baumit EWI (100mm openTherm + 225mm Solid Brick + 5mm Star Contact)",
                type=MaterialType.WALL,
                u_value=1 / ((0.225 / 2.0) + (0.1 / 0.031) + (0.05 / 0.82)),
            ),
            Material(
                name="Baumit EWI (120mm openTherm + 225mm Solid Brick + 5mm Star Contact)",
                type=MaterialType.WALL,
                u_value=1.0 / ((0.225 / 2.0) + (0.12 / 0.031) + (0.05 / 0.82)),
            ),
            double_glazing,
            Material(name="PVC Triple Glazed", type=MaterialType.WINDOW, u_value=1.0),
            solid_wood_door,
            wood_double_glazed_door,
            composite_door,
            pvc_door,
            suspended_floor,
            solid_floor,
            Material(
                name="Ceiling (100mm rockwool insulation)",
                type=MaterialType.ROOF,
                u_value=0.22,
            ),
            ceiling_200,
            Material(
                name="Ceiling (300mm rockwool insulation)",
                type=MaterialType.ROOF,
                u_value=0.11,
            ),
        ]

        if BUILDING == Building.WORKSHOP:
            st.session_state.rooms = [
                Room(
                    name="main",
                    volume=6.0 * 2.5 * 2.2,
                    air_changes_per_hour=0.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=roof_panel.id,
                            name="ceiling",
                            area=6.0 * 2.6,
                        ),
                        WallFloorOrCeiling(
                            material_id=insulated_slab_floor.id,
                            name="floor",
                            area=6.0 * 2.5,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="back wall",
                            area=6.0 * 2.3,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="front wall",
                            area=6.0 * 2.0,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.2 * 1.2
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="far wall",
                            area=2.5 * 2.2,
                            doors_and_windows=[
                                DoorOrWindow(material_id=pvc_door.id, area=1.6 * 2.0)
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="near wall",
                            area=2.5 * 2.2,
                            doors_and_windows=[
                                DoorOrWindow(material_id=pvc_door.id, area=1.0 * 2.0)
                            ],
                        ),
                    ],
                )
            ]
        if BUILDING == Building.HOUSE_INITIAL:
            st.session_state.rooms = [
                Room(
                    name="kitchen original",
                    volume=3.0 * 6.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=suspended_floor.id,
                            name="floor",
                            area=3.0 * 6.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="side wall",
                            area=2.87 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(material_id=pvc_door.id, area=0.86 * 2.1)
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="back wall left",
                            area=0.4 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="back wall right",
                            area=0.4 * SINGLE_STORY_HEIGHT,
                        ),
                    ],
                ),
                Room(
                    name="kitchen extension",
                    volume=2.2 * 5.2 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=solid_floor.id,
                            name="floor",
                            area=2.2 * 5.2,
                            air_or_ground_contact=AirOrGround.GROUND,
                        ),
                        WallFloorOrCeiling(
                            material_id=cavity_wall.id,
                            name="side wall left",
                            area=2.2 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=cavity_wall.id,
                            name="side wall right",
                            area=2.2 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=cavity_wall.id,
                            name="back wall",
                            area=5.2 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=wood_double_glazed_door.id,
                                    area=3.0 * 2.1,
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_insulated_ceiling.id,
                            name="ceiling",
                            area=2.2 * 6.0,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.5 * 1.0
                                ),
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.5 * 1.0
                                ),
                            ],
                        ),
                    ],
                ),
                Room(
                    name="living room",
                    volume=4.03 * 4.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=suspended_floor.id,
                            name="floor",
                            area=4.03 * 4.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="front wall",
                            area=4.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=3.0 * 1.2
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="bathroom",
                    volume=2.65 * 2.5 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=2.65 * 2.5,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="side wall",
                            area=2.5 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="back wall",
                            area=2.65 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.9 * 1.0
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="hallway downstairs",
                    volume=4.43 * 2.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=suspended_floor.id,
                            name="floor",
                            area=4.43 * 2.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="side wall",
                            area=4.43 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.0 * 1.2
                                ),
                            ],
                        ),
                        WallFloorOrCeiling(  # we ignore porch for now
                            material_id=solid_wall.id,
                            name="front wall",
                            area=2.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=solid_wood_door.id, area=0.9 * 2.0
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="landing",
                    volume=2.05 * 1.94 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=2.05 * 1.94,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="side wall",
                            area=2.05 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.0 * 1.2
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="downstairs wc",
                    volume=1.0 * 1.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=suspended_floor.id,
                            name="floor",
                            area=1.0 * 1.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="side wall",
                            area=1.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.24 * 0.6
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="bedroom front large",
                    volume=4.03 * 4.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="front wall",
                            area=4.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=3.0 * 1.2
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=4.03 * 4.0,
                        ),
                    ],
                ),
                Room(
                    name="bedroom front small",
                    volume=2.28 * 1.94 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="side wall",
                            area=2.28 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="front wall",
                            area=1.94 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.2 * 1.0
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=2.28 * 1.94,
                        ),
                    ],
                ),
                Room(
                    name="bedroom back",
                    volume=3.35 * 3.12 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=solid_wall.id,
                            name="back wall",
                            area=3.35 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.2 * 1.46
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=3.35 * 3.12,
                        ),
                    ],
                ),
            ]
        else:
            st.session_state.rooms = [
                Room(
                    name="kitchen original",
                    volume=3.0 * 6.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=insulated_suspended_floor.id,
                            name="floor",
                            area=3.0 * 6.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="side wall",
                            area=2.87 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=composite_door.id, area=0.86 * 2.1
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="back wall left",
                            area=0.4 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="back wall right",
                            area=0.4 * SINGLE_STORY_HEIGHT,
                        ),
                    ],
                ),
                Room(
                    name="kitchen extension",
                    volume=2.2 * 5.2 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=solid_floor.id,
                            name="floor",
                            area=2.2 * 5.2,
                            air_or_ground_contact=AirOrGround.GROUND,
                        ),
                        WallFloorOrCeiling(
                            material_id=cavity_wall.id,
                            name="side wall left",
                            area=2.2 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=cavity_wall.id,
                            name="side wall right",
                            area=2.2 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=cavity_wall.id,
                            name="back wall",
                            area=5.2 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=composite_door.id,  # actually aluminium bifold
                                    area=3.0 * 2.1,
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=solid_insulated_ceiling.id,
                            name="ceiling",
                            area=2.2 * 6.0,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.5 * 1.0
                                ),
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.5 * 1.0
                                ),
                            ],
                        ),
                    ],
                ),
                Room(
                    name="living room",
                    volume=4.03 * 4.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=insulated_suspended_floor.id,
                            name="floor",
                            area=4.03 * 4.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="front wall",
                            area=4.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=3.0 * 1.2
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="bathroom",
                    volume=2.65 * 2.5 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=2.65 * 2.5,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="side wall",
                            area=2.5 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="back wall",
                            area=2.65 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.9 * 1.0
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="hallway downstairs",
                    volume=4.43 * 2.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=insulated_suspended_floor.id,
                            name="floor",
                            area=4.43 * 2.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="side wall",
                            area=4.43 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.0 * 1.2
                                ),
                            ],
                        ),
                        WallFloorOrCeiling(  # we ignore porch for now
                            material_id=opentherm_120_wall.id,
                            name="front wall",
                            area=2.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=composite_door.id, area=0.9 * 2.0
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="landing",
                    volume=2.05 * 1.94 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=2.05 * 1.94,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="side wall",
                            area=2.05 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.0 * 1.2
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="downstairs wc",
                    volume=1.0 * 1.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.5,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=insulated_suspended_floor.id,
                            name="floor",
                            area=1.0 * 1.0,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="side wall",
                            area=1.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=0.24 * 0.6
                                )
                            ],
                        ),
                    ],
                ),
                Room(
                    name="bedroom front large",
                    volume=4.03 * 4.0 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="front wall",
                            area=4.0 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=3.0 * 1.2
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=4.03 * 4.0,
                        ),
                    ],
                ),
                Room(
                    name="bedroom front small",
                    volume=2.28 * 1.94 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="side wall",
                            area=2.28 * SINGLE_STORY_HEIGHT,
                        ),
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="front wall",
                            area=1.94 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.2 * 1.0
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=2.28 * 1.94,
                        ),
                    ],
                ),
                Room(
                    name="bedroom back",
                    volume=3.35 * 3.12 * SINGLE_STORY_HEIGHT,
                    air_changes_per_hour=1.0,
                    walls_floors_and_ceilings=[
                        WallFloorOrCeiling(
                            material_id=opentherm_120_wall.id,
                            name="back wall",
                            area=3.35 * SINGLE_STORY_HEIGHT,
                            doors_and_windows=[
                                DoorOrWindow(
                                    material_id=double_glazing.id, area=1.2 * 1.46
                                )
                            ],
                        ),
                        WallFloorOrCeiling(
                            material_id=ceiling_200.id,
                            name="ceiling",
                            area=3.35 * 3.12,
                        ),
                    ],
                ),
            ]
