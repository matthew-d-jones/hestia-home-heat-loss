import streamlit as st
from room import Room, Surface, DoorOrWindow
from materials import Material, MaterialType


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
            u_value=1.0,
        )
        solid_wood_door = Material(
            name="Solid Timber Door", type=MaterialType.DOOR, u_value=3.0
        )
        st.session_state.materials = [
            solid_wall,
            Material(name="Insulated Cavity", type=MaterialType.WALL, u_value=0.2),
            Material(
                name="EWI (80mm Wood Fibre + 225mm Solid Brick)",
                type=MaterialType.WALL,
                u_value=0.37,
            ),
            Material(
                name="EWI (100mm Wood Fibre + 225mm Solid Brick)",
                type=MaterialType.WALL,
                u_value=0.31,
            ),
            Material(
                name="EWI (120mm Wood Fibre + 225mm Solid Brick)",
                type=MaterialType.WALL,
                u_value=0.27,
            ),
            double_glazing,
            Material(name="PVC Triple Glazed", type=MaterialType.WINDOW, u_value=1.0),
            solid_wood_door,
            Material(name="Composite Door", type=MaterialType.DOOR, u_value=1.5),
            Material(name="uPVC Door", type=MaterialType.DOOR, u_value=1.8),
            suspended_floor,
            # update u value, assume air temp on lower surface
            Material(name="Solid Floor", type=MaterialType.SOLID_FLOOR, u_value=1.1),
            # update u value, assume ground temp on lower surface (~10 degrees)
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

        st.session_state.rooms = [
            Room(
                name="kitchen original",
                volume=3.0 * 5.65 * 2.4,
                air_changes_per_hour=1.5,
                surfaces=[],
            ),
            Room(
                name="kitchen extension",
                volume=2.44 * 5.0 * 2.4,
                air_changes_per_hour=1.5,
                surfaces=[],  # assume solid concrete floor, don't forget ceiling and velux windows
            ),
            Room(
                name="living room",
                volume=4.03 * 3.61 * 2.4,
                air_changes_per_hour=1.0,
                surfaces=[
                    Surface(
                        material_id=suspended_floor.id,
                        name="floor",
                        area=4.03 * 3.61,
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="front wall",
                        area=3.61 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=3.0 * 1.2)
                        ],
                    ),
                ],
            ),
            Room(
                name="bathroom",
                volume=2.5 * 2.5 * 2.4,
                air_changes_per_hour=1.5,
                surfaces=[
                    Surface(
                        material_id=ceiling_200.id,
                        name="ceiling",
                        area=2.5 * 2.5,
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="side wall",
                        area=2.5 * 2.4,
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="back wall",
                        area=2.5 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=1.2 * 1.2)
                        ],
                    ),
                ],
            ),
            Room(
                name="hallway downstairs",
                volume=4.43 * 1.74 * 2.4,
                air_changes_per_hour=1.0,
                surfaces=[
                    Surface(
                        material_id=suspended_floor.id,
                        name="floor",
                        area=4.43 * 1.74,
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="side wall",
                        area=4.43 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=1.0 * 1.2),
                        ],
                    ),
                    Surface(  # we ignore porch for now
                        material_id=solid_wall.id,
                        name="front wall",
                        area=1.74 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=solid_wood_door.id, area=1.2 * 2.2)
                        ],
                    ),
                ],
            ),
            Room(
                name="landing",
                volume=2.05 * 1.94 * 2.4,
                air_changes_per_hour=1.0,
                surfaces=[
                    Surface(
                        material_id=ceiling_200.id,
                        name="ceiling",
                        area=2.05 * 1.94,
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="side wall",
                        area=2.05 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=1.0 * 1.2)
                        ],
                    ),
                ],
            ),
            Room(
                name="downstairs wc",
                volume=1.0 * 1.0 * 2.4,
                air_changes_per_hour=1.5,
                surfaces=[
                    Surface(
                        material_id=suspended_floor.id,
                        name="floor",
                        area=1.0 * 1.0,
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="side wall",
                        area=1.0 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=0.4 * 1.2)
                        ],
                    ),
                ],
            ),
            Room(
                name="bedroom front large",
                volume=4.03 * 3.61 * 2.4,
                air_changes_per_hour=1.0,
                surfaces=[
                    Surface(
                        material_id=solid_wall.id,
                        name="front wall",
                        area=3.61 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=3.5 * 1.2)
                        ],
                    ),
                    Surface(
                        material_id=ceiling_200.id,
                        name="ceiling",
                        area=4.03 * 3.61,
                    ),
                ],
            ),
            Room(
                name="bedroom front small",
                volume=2.28 * 1.94 * 2.4,
                air_changes_per_hour=1.0,
                surfaces=[
                    Surface(
                        material_id=solid_wall.id, name="side wall", area=2.28 * 2.4
                    ),
                    Surface(
                        material_id=solid_wall.id,
                        name="front wall",
                        area=1.94 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=1.2 * 1.2)
                        ],
                    ),
                    Surface(
                        material_id=ceiling_200.id,
                        name="ceiling",
                        area=2.28 * 1.94,
                    ),
                ],
            ),
            Room(
                name="bedroom back",
                volume=3.15 * 3.12 * 2.4,
                air_changes_per_hour=1.0,
                surfaces=[
                    Surface(
                        material_id=solid_wall.id,
                        name="back wall",
                        area=3.15 * 2.4,
                        doors_and_windows=[
                            DoorOrWindow(material_id=double_glazing.id, area=2 * 1.2)
                        ],
                    ),
                    Surface(
                        material_id=ceiling_200.id,
                        name="ceiling",
                        area=3.15 * 3.12,
                    ),
                ],
            ),
        ]
