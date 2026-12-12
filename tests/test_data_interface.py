from datetime import time
from types import SimpleNamespace
from unittest.mock import patch

import pandas as pd
import pytest

from hestia.calculations.heat_loss import (
    calculate_heat_loss,
    calculate_heat_loss_coefficients,
)
from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import AirOrGround, DoorOrWindow, Room, WallFloorOrCeiling
from hestia.ui.data import (
    _calculate_average_yearly_cost_for_data,
    _calculate_required_total_kwh_for_data,
)


def test_vectorized_heat_loss_matches_per_timestamp_calculation():
    wall = Material(name="Wall", type=MaterialType.WALL, u_value=2.0)
    window = Material(name="Window", type=MaterialType.WINDOW, u_value=1.5)
    floor = Material(name="Floor", type=MaterialType.SOLID_FLOOR, u_value=0.3)
    room = Room(
        volume=50.0,
        air_changes_per_hour=0.5,
        walls_floors_and_ceilings=[
            WallFloorOrCeiling(
                material_id=wall.id,
                area=20.0,
                doors_and_windows=[DoorOrWindow(material_id=window.id, area=2.0)],
            ),
            WallFloorOrCeiling(
                material_id=floor.id,
                area=10.0,
                air_or_ground_contact=AirOrGround.GROUND,
            ),
        ],
    )
    temperatures = pd.DataFrame(
        {"temperature": [0.0, 0.0, 5.0, 10.0, 10.0, 20.0]},
        index=pd.to_datetime(
            [
                "2024-01-01 05:00",
                "2024-01-01 06:00",
                "2024-01-01 06:30",
                "2024-01-01 07:00",
                "2024-01-01 21:59",
                "2024-01-01 22:00",
            ]
        ),
    )

    materials = [wall, window, floor]
    with patch(
        "streamlit.session_state",
        SimpleNamespace(materials=materials, rooms=[room]),
    ):
        air_coefficient, ground_coefficient = calculate_heat_loss_coefficients(
            materials, [room]
        )
        actual = _calculate_required_total_kwh_for_data(
            temperatures,
            air_coefficient,
            ground_coefficient,
            min_day_temperature=20.0,
            min_night_temperature=15.0,
            heating_system_efficiency=0.9,
        )

        expected_watt_hours = 0.0
        for timestamp, outdoor_temperature in zip(
            pd.DatetimeIndex(temperatures.index),
            temperatures["temperature"].to_numpy(),
            strict=True,
        ):
            target_temperature = (
                20.0 if time(6, 0) < timestamp.time() < time(22, 0) else 15.0
            )
            if target_temperature > outdoor_temperature:
                expected_watt_hours += calculate_heat_loss(
                    materials,
                    [room],
                    float(outdoor_temperature),
                    target_temperature,
                    10.0,
                )[0]

    assert actual == pytest.approx(expected_watt_hours * 0.001 / 0.9)


def test_average_yearly_cost_averages_historical_years_in_gbp():
    temperatures = pd.DataFrame(
        {"temperature": [0.0, 20.0]},
        index=pd.to_datetime(["2023-01-01 12:00", "2024-01-01 12:00"]),
    )

    actual = _calculate_average_yearly_cost_for_data(
        temperatures,
        air_loss_coefficient=100.0,
        ground_loss_coefficient=0.0,
        min_day_temperature=20.0,
        min_night_temperature=20.0,
        heating_system_efficiency=1.0,
        cost_per_kwh=10.0,
    )

    assert actual == pytest.approx(0.10)
