from datetime import time
from unittest.mock import patch
from uuid import uuid4

import pandas as pd
import pytest
import streamlit as st

from hestia.calculations.energy_costs import (
    ThermostatRange,
    calculate_payback_time_years,
    calculate_required_total_kwh,
    validate_thermostat_ranges,
)
from hestia.calculations.heat_loss import (
    _calculate_heat_loss_for_door_or_window as _canonical_calculate_heat_loss_for_door_or_window,
)
from hestia.calculations.heat_loss import _get_material as _canonical_get_material
from hestia.calculations.heat_loss import (
    calculate_heat_loss as _canonical_calculate_heat_loss,
)
from hestia.calculations.heat_loss import (
    calculate_heat_loss_by_material_type as _canonical_calculate_heat_loss_by_material_type,
)
from hestia.domain.materials import Material, MaterialType
from hestia.domain.room import AirOrGround, DoorOrWindow, Room, WallFloorOrCeiling


def _get_material(material_id):
    return _canonical_get_material(material_id, st.session_state.materials)


def _calculate_heat_loss_for_door_or_window(door_or_window, delta_t):
    return _canonical_calculate_heat_loss_for_door_or_window(
        door_or_window, delta_t, st.session_state.materials
    )


def calculate_heat_loss(
    design_outdoor_temperature,
    design_indoor_temperature,
    design_ground_temperature,
):
    return _canonical_calculate_heat_loss(
        st.session_state.materials,
        st.session_state.rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    )


def calculate_heat_loss_by_material_type(
    design_outdoor_temperature,
    design_indoor_temperature,
    design_ground_temperature,
):
    return _canonical_calculate_heat_loss_by_material_type(
        st.session_state.materials,
        st.session_state.rooms,
        design_outdoor_temperature,
        design_indoor_temperature,
        design_ground_temperature,
    )


def test_calculate_payback_time_years():
    assert calculate_payback_time_years(1250.0, 250.0) == 5.0


def test_calculate_payback_time_years_is_zero_for_free_improvement():
    assert calculate_payback_time_years(0.0, 250.0) == 0.0


def test_calculate_payback_time_years_is_unavailable_without_savings():
    assert calculate_payback_time_years(1250.0, 0.0) is None
    assert calculate_payback_time_years(1250.0, -100.0) is None


def test_thermostat_ranges_may_wrap_across_midnight():
    ranges = validate_thermostat_ranges(
        (
            ThermostatRange(time(6, 0), time(22, 0), 18.0),
            ThermostatRange(time(22, 0), time(6, 0), 15.0),
        )
    )

    assert ranges == (
        ThermostatRange(time(6, 0), time(22, 0), 18.0),
        ThermostatRange(time(22, 0), time(6, 0), 15.0),
    )


@pytest.mark.parametrize(
    "ranges",
    (
        (
            ThermostatRange(time(0, 0), time(12, 0), 18.0),
            ThermostatRange(time(13, 0), time(0, 0), 15.0),
        ),
        (
            ThermostatRange(time(0, 0), time(10, 0), 18.0),
            ThermostatRange(time(8, 0), time(0, 0), 15.0),
        ),
    ),
)
def test_thermostat_ranges_must_be_contiguous_and_non_overlapping(ranges):
    with pytest.raises(ValueError):
        validate_thermostat_ranges(ranges)


def test_calculation_uses_custom_thermostat_ranges():
    temperatures = pd.DataFrame(
        {"temperature": [10.0, 10.0, 10.0]},
        index=pd.to_datetime(
            [
                "2024-01-01 05:00",
                "2024-01-01 08:00",
                "2024-01-01 23:00",
            ]
        ),
    )
    ranges = (
        {"start": time(7, 0), "end": time(9, 0), "temperature": 20.0},
        {"start": time(9, 0), "end": time(7, 0), "temperature": 12.0},
    )

    actual = calculate_required_total_kwh(
        temperatures,
        air_loss_coefficient=10.0,
        ground_loss_coefficient=0.0,
        temperature_ranges=ranges,
        heating_system_efficiency=1.0,
    )

    assert actual == pytest.approx((20.0 + 100.0 + 20.0) * 0.001)


@pytest.fixture
def mock_streamlit():
    """Mock streamlit session state"""
    with patch("streamlit.session_state") as mock_st:
        yield mock_st


@pytest.fixture
def sample_materials():
    """Create sample materials with known U-values"""
    return [
        Material(id=uuid4(), name="Brick Wall", u_value=2.0),
        Material(id=uuid4(), name="Insulated Wall", u_value=0.3),
        Material(id=uuid4(), name="Double Glazed Window", u_value=1.5),
        Material(id=uuid4(), name="Door", u_value=2.5),
    ]


@pytest.fixture
def sample_door_or_window(sample_materials):
    """Create a sample door/window"""
    return DoorOrWindow(
        material_id=sample_materials[2].id,  # Double Glazed Window
        area=2.0,  # 2 square meters
    )


@pytest.fixture
def sample_surface(sample_materials, sample_door_or_window):
    """Create a sample wall/floor/ceiling surface"""
    return WallFloorOrCeiling(
        material_id=sample_materials[0].id,  # Brick Wall
        area=20.0,  # 20 square meters
        air_or_ground_contact=AirOrGround.AIR,
        doors_and_windows=[sample_door_or_window],
    )


@pytest.fixture
def sample_room(sample_surface):
    """Create a sample room"""
    return Room(
        name="Living Room",
        volume=50.0,  # 50 cubic meters
        air_changes_per_hour=0.5,
        walls_floors_and_ceilings=[sample_surface],
    )


class TestGetMaterial:
    """Tests for _get_material function"""

    def test_get_existing_material(self, mock_streamlit, sample_materials):
        """Should return the correct material when it exists"""
        mock_streamlit.materials = sample_materials
        target_material = sample_materials[1]

        result = _get_material(target_material.id)

        assert result == target_material
        assert result.name == "Insulated Wall"
        assert result.u_value == 0.3

    def test_get_first_material(self, mock_streamlit, sample_materials):
        """Should return the first material in the list"""
        mock_streamlit.materials = sample_materials

        result = _get_material(sample_materials[0].id)

        assert result == sample_materials[0]

    def test_get_last_material(self, mock_streamlit, sample_materials):
        """Should return the last material in the list"""
        mock_streamlit.materials = sample_materials

        result = _get_material(sample_materials[-1].id)

        assert result == sample_materials[-1]

    def test_material_not_found_raises_stop_iteration(
        self, mock_streamlit, sample_materials
    ):
        """Should raise StopIteration when material ID doesn't exist"""
        mock_streamlit.materials = sample_materials
        non_existent_id = uuid4()

        with pytest.raises(StopIteration):
            _get_material(non_existent_id)

    def test_empty_materials_list_raises_stop_iteration(self, mock_streamlit):
        """Should raise StopIteration when materials list is empty"""
        mock_streamlit.materials = []

        with pytest.raises(StopIteration):
            _get_material(uuid4())


class TestCalculateHeatLossForDoorOrWindow:
    """Tests for _calculate_heat_loss_for_door_or_window function"""

    def test_basic_heat_loss_calculation(
        self, mock_streamlit, sample_materials, sample_door_or_window
    ):
        """Should calculate heat loss correctly with positive delta_t"""
        mock_streamlit.materials = sample_materials
        delta_t = 22.0  # 22 degree difference

        # Expected: 22 * 1.5 (u_value) * 2.0 (area) = 66.0 Watts
        result = _calculate_heat_loss_for_door_or_window(sample_door_or_window, delta_t)

        assert result == pytest.approx(66.0)

    def test_zero_delta_t(
        self, mock_streamlit, sample_materials, sample_door_or_window
    ):
        """Should return zero heat loss when temperature difference is zero"""
        mock_streamlit.materials = sample_materials

        result = _calculate_heat_loss_for_door_or_window(sample_door_or_window, 0.0)

        assert result == 0.0

    def test_negative_delta_t(
        self, mock_streamlit, sample_materials, sample_door_or_window
    ):
        """Should handle negative temperature difference (heat gain)"""
        mock_streamlit.materials = sample_materials
        delta_t = -10.0

        # Expected: -10 * 1.5 * 2.0 = -30.0 Watts (heat gain)
        result = _calculate_heat_loss_for_door_or_window(sample_door_or_window, delta_t)

        assert result == pytest.approx(-30.0)

    def test_zero_area_door_or_window(self, mock_streamlit, sample_materials):
        """Should return zero heat loss for zero area"""
        mock_streamlit.materials = sample_materials
        zero_area_window = DoorOrWindow(material_id=sample_materials[2].id, area=0.0)

        result = _calculate_heat_loss_for_door_or_window(zero_area_window, 20.0)

        assert result == 0.0

    def test_high_u_value_material(self, mock_streamlit, sample_materials):
        """Should calculate correctly with high U-value (poor insulation)"""
        mock_streamlit.materials = sample_materials
        poorly_insulated = DoorOrWindow(
            material_id=sample_materials[3].id,
            area=2.0,  # Door with u_value=2.5
        )

        result = _calculate_heat_loss_for_door_or_window(poorly_insulated, 20.0)

        # Expected: 20 * 2.5 * 2.0 = 100.0 Watts
        assert result == pytest.approx(100.0)

    def test_low_u_value_material(self, mock_streamlit, sample_materials):
        """Should calculate correctly with low U-value (good insulation)"""
        mock_streamlit.materials = sample_materials
        well_insulated = DoorOrWindow(
            material_id=sample_materials[1].id,
            area=2.0,  # u_value=0.3
        )

        result = _calculate_heat_loss_for_door_or_window(well_insulated, 20.0)

        # Expected: 20 * 0.3 * 2.0 = 12.0 Watts
        assert result == pytest.approx(12.0)


class TestCalculateHeatLoss:
    """Tests for calculate_heat_loss function"""

    def test_empty_rooms_list(self, mock_streamlit, sample_materials):
        """Should handle empty rooms list"""
        mock_streamlit.materials = sample_materials
        mock_streamlit.rooms = []

        (
            total_heat_loss,
            heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert total_heat_loss == 0.0
        assert air_change_heat_loss == 0.0
        assert conduction_heat_loss == 0.0
        assert heat_loss_by_room == []

    def test_single_room_no_surfaces(self, mock_streamlit, sample_materials):
        """Should handle room with no walls/floors/ceilings"""
        mock_streamlit.materials = sample_materials

        room = Room(
            name="Empty Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[],
        )

        mock_streamlit.rooms = [room]

        (
            total_heat_loss,
            heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t_air = 22.0
        # Air change only: 0.33 * 50 * 0.5 * 22 = 181.5 W
        expected_air_change = 0.33 * 50.0 * 0.5 * delta_t_air

        assert air_change_heat_loss == pytest.approx(expected_air_change)
        assert conduction_heat_loss == 0.0
        assert total_heat_loss == pytest.approx(expected_air_change)
        assert len(heat_loss_by_room) == 1
        assert heat_loss_by_room[0] == pytest.approx(expected_air_change)

    def test_single_room_no_doors_windows(self, mock_streamlit, sample_materials):
        """Should calculate heat loss for a simple room without doors/windows"""
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=30.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Simple Room",
            volume=60.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            total_heat_loss,
            heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t_air = 22.0
        # Air change: 0.33 * 60 * 0.5 * 22 = 217.8 W
        expected_air_change = 0.33 * 60.0 * 0.5 * delta_t_air
        # Conduction: 22 * 2.0 * 30.0 = 1320.0 W
        expected_conduction = delta_t_air * 2.0 * 30.0

        assert air_change_heat_loss == pytest.approx(expected_air_change)
        assert conduction_heat_loss == pytest.approx(expected_conduction)

        assert total_heat_loss == pytest.approx(
            expected_air_change + expected_conduction
        )
        assert len(heat_loss_by_room) == 1
        assert heat_loss_by_room[0] == pytest.approx(
            expected_air_change + expected_conduction
        )

    def test_ground_contact_surface(self, mock_streamlit, sample_materials):
        """Should use ground temperature for surfaces in contact with ground"""
        mock_streamlit.materials = sample_materials

        floor = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.GROUND,
            doors_and_windows=[],
        )

        room = Room(
            name="Room with Floor",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[floor],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t_ground = 9.0  # 19 - 10
        # Conduction through floor: 9 * 2.0 * 20.0 = 360.0 W
        expected_floor_loss = delta_t_ground * 2.0 * 20.0

        assert conduction_heat_loss == pytest.approx(expected_floor_loss)

    def test_mixed_ground_and_air_surfaces(self, mock_streamlit, sample_materials):
        """Should correctly handle both ground and air contact surfaces"""
        floor_material = Material(
            id=uuid4(),
            name="Floor",
            type=MaterialType.SOLID_FLOOR,
            u_value=1.0,
        )
        mock_streamlit.materials = [*sample_materials, floor_material]

        floor = WallFloorOrCeiling(
            material_id=floor_material.id,
            area=20.0,
            air_or_ground_contact=AirOrGround.GROUND,
            doors_and_windows=[],
        )

        wall = WallFloorOrCeiling(
            material_id=sample_materials[0].id,  # Brick Wall, u_value=2.0
            area=15.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Mixed Room",
            volume=40.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[floor, wall],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t_air = 22.0
        delta_t_ground = 9.0
        # Floor: 9 * 1.0 * 20.0 = 180.0 W
        # Wall: 22 * 2.0 * 15.0 = 660.0 W
        expected_conduction = (delta_t_ground * 1.0 * 20.0) + (delta_t_air * 2.0 * 15.0)

        assert conduction_heat_loss == pytest.approx(expected_conduction)

    def test_room_with_doors_and_windows(self, mock_streamlit, sample_materials):
        """Should account for doors and windows in surface area and heat loss"""
        mock_streamlit.materials = sample_materials

        window = DoorOrWindow(material_id=sample_materials[2].id, area=4.0)

        wall = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[window],
        )

        room = Room(
            name="Room with Window",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[wall],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t = 22.0
        # Wall area minus window: 16 m²
        # Wall loss: 22 * 2.0 * 16 = 704.0 W
        # Window loss: 22 * 1.5 * 4.0 = 132.0 W
        expected_conduction = (delta_t * 2.0 * 16.0) + (delta_t * 1.5 * 4.0)

        assert conduction_heat_loss == pytest.approx(expected_conduction)

    def test_multiple_rooms(self, mock_streamlit, sample_materials):
        """Should correctly aggregate heat loss across multiple rooms"""
        mock_streamlit.materials = sample_materials

        surface1 = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        surface2 = WallFloorOrCeiling(
            material_id=sample_materials[1].id,
            area=15.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room1 = Room(
            name="Room 1",
            volume=40.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface1],
        )

        room2 = Room(
            name="Room 2",
            volume=30.0,
            air_changes_per_hour=1.0,
            walls_floors_and_ceilings=[surface2],
        )

        mock_streamlit.rooms = [room1, room2]

        (
            total_heat_loss,
            heat_loss_by_room,
            _air_change_heat_loss,
            _conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert len(heat_loss_by_room) == 2
        # Both rooms should contribute to total
        assert total_heat_loss == sum(heat_loss_by_room)
        assert total_heat_loss > 0

    def test_zero_temperature_difference(self, mock_streamlit, sample_materials):
        """Should return zero heat loss when indoor equals outdoor temperature"""
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            total_heat_loss,
            heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=20.0,
            design_indoor_temperature=20.0,
            design_ground_temperature=20.0,
        )

        assert total_heat_loss == 0.0
        assert air_change_heat_loss == 0.0
        assert conduction_heat_loss == 0.0
        assert all(loss == 0.0 for loss in heat_loss_by_room)

    def test_negative_temperature_difference_heat_gain(
        self, mock_streamlit, sample_materials
    ):
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=10.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Hot Room",
            volume=30.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            total_heat_loss,
            _heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=25.0,
            design_indoor_temperature=20.0,
            design_ground_temperature=15.0,
        )

        assert total_heat_loss < 0.0
        assert air_change_heat_loss < 0.0
        assert conduction_heat_loss < 0.0

    def test_room_with_multiple_doors_and_windows(
        self, mock_streamlit, sample_materials
    ):
        mock_streamlit.materials = sample_materials

        window1 = DoorOrWindow(material_id=sample_materials[2].id, area=2.0)
        window2 = DoorOrWindow(material_id=sample_materials[2].id, area=3.0)
        door = DoorOrWindow(material_id=sample_materials[3].id, area=2.5)

        wall = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=25.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[window1, window2, door],
        )

        room = Room(
            name="Multiple Openings Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[wall],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t = 22.0
        total_door_window_area = 2.0 + 3.0 + 2.5
        wall_area = 25.0 - total_door_window_area
        expected_wall_loss = delta_t * 2.0 * wall_area
        expected_window_loss = delta_t * 1.5 * (2.0 + 3.0)
        expected_door_loss = delta_t * 2.5 * 2.5
        expected_conduction = (
            expected_wall_loss + expected_window_loss + expected_door_loss
        )

        assert conduction_heat_loss == pytest.approx(expected_conduction)

    def test_room_with_multiple_surfaces(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        north_wall = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        south_wall = WallFloorOrCeiling(
            material_id=sample_materials[1].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        floor = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=30.0,
            air_or_ground_contact=AirOrGround.GROUND,
            doors_and_windows=[],
        )

        room = Room(
            name="Multi Surface Room",
            volume=60.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[north_wall, south_wall, floor],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t_air = 22.0
        delta_t_ground = 9.0
        expected_north_wall = delta_t_air * 2.0 * 20.0
        expected_south_wall = delta_t_air * 0.3 * 20.0
        expected_floor = delta_t_ground * 2.0 * 30.0
        expected_conduction = expected_north_wall + expected_south_wall + expected_floor

        assert conduction_heat_loss == pytest.approx(expected_conduction)

    def test_zero_air_changes_per_hour(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Sealed Room",
            volume=50.0,
            air_changes_per_hour=0.0,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            total_heat_loss,
            _heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert air_change_heat_loss == 0.0
        assert conduction_heat_loss > 0.0
        assert total_heat_loss == conduction_heat_loss

    def test_high_air_changes_per_hour(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Drafty Room",
            volume=50.0,
            air_changes_per_hour=5.0,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t = 22.0
        expected_air_change = 0.33 * 50.0 * 5.0 * delta_t

        assert air_change_heat_loss == pytest.approx(expected_air_change)
        assert air_change_heat_loss > conduction_heat_loss

    def test_zero_volume_room(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Zero Volume Room",
            volume=0.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert air_change_heat_loss == 0.0
        assert conduction_heat_loss > 0.0

    def test_surface_with_zero_area(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=0.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert conduction_heat_loss == 0.0
        assert air_change_heat_loss > 0.0

    def test_door_window_area_equals_surface_area(
        self, mock_streamlit, sample_materials
    ):
        mock_streamlit.materials = sample_materials

        window = DoorOrWindow(material_id=sample_materials[2].id, area=20.0)

        wall = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[window],
        )

        room = Room(
            name="All Window Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[wall],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t = 22.0
        expected_window_loss = delta_t * 1.5 * 20.0

        assert conduction_heat_loss == pytest.approx(expected_window_loss)

    def test_door_window_area_exceeds_surface_area(
        self, mock_streamlit, sample_materials
    ):
        mock_streamlit.materials = sample_materials

        window = DoorOrWindow(material_id=sample_materials[2].id, area=25.0)

        wall = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[window],
        )

        room = Room(
            name="Oversized Window Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[wall],
        )

        mock_streamlit.rooms = [room]

        (
            _total_heat_loss,
            _heat_loss_by_room,
            _air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        delta_t = 22.0
        wall_area = 20.0 - 25.0
        expected_wall_loss = delta_t * 2.0 * wall_area
        expected_window_loss = delta_t * 1.5 * 25.0
        expected_conduction = expected_wall_loss + expected_window_loss

        assert conduction_heat_loss == pytest.approx(expected_conduction)

    def test_extreme_temperature_differences(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        surface = WallFloorOrCeiling(
            material_id=sample_materials[0].id,
            area=20.0,
            air_or_ground_contact=AirOrGround.AIR,
            doors_and_windows=[],
        )

        room = Room(
            name="Extreme Room",
            volume=50.0,
            air_changes_per_hour=0.5,
            walls_floors_and_ceilings=[surface],
        )

        mock_streamlit.rooms = [room]

        (
            total_heat_loss,
            _heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-40.0,
            design_indoor_temperature=25.0,
            design_ground_temperature=5.0,
        )

        delta_t_air = 65.0
        expected_air_change = 0.33 * 50.0 * 0.5 * delta_t_air
        expected_conduction = delta_t_air * 2.0 * 20.0

        assert air_change_heat_loss == pytest.approx(expected_air_change)
        assert conduction_heat_loss == pytest.approx(expected_conduction)
        assert total_heat_loss > 0.0

    def test_three_or_more_rooms_aggregation(self, mock_streamlit, sample_materials):
        mock_streamlit.materials = sample_materials

        rooms = []
        for room_number in range(5):
            surface = WallFloorOrCeiling(
                material_id=sample_materials[0].id,
                area=15.0,
                air_or_ground_contact=AirOrGround.AIR,
                doors_and_windows=[],
            )

            room = Room(
                name=f"Room {room_number}",
                volume=40.0,
                air_changes_per_hour=0.5,
                walls_floors_and_ceilings=[surface],
            )
            rooms.append(room)

        mock_streamlit.rooms = rooms

        (
            total_heat_loss,
            heat_loss_by_room,
            air_change_heat_loss,
            conduction_heat_loss,
        ) = calculate_heat_loss(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert len(heat_loss_by_room) == 5
        assert all(loss > 0.0 for loss in heat_loss_by_room)
        assert total_heat_loss == sum(heat_loss_by_room)
        assert total_heat_loss == air_change_heat_loss + conduction_heat_loss


class TestCalculateHeatLossByMaterialType:
    def test_aggregates_surface_and_opening_losses_by_type(
        self, mock_streamlit, sample_materials
    ):
        wall, _, window, door = sample_materials
        wall.type = MaterialType.WALL
        window.type = MaterialType.WINDOW
        door.type = MaterialType.DOOR
        mock_streamlit.materials = sample_materials
        mock_streamlit.rooms = [
            Room(
                walls_floors_and_ceilings=[
                    WallFloorOrCeiling(
                        material_id=wall.id,
                        area=10.0,
                        air_or_ground_contact=AirOrGround.GROUND,
                        doors_and_windows=[
                            DoorOrWindow(material_id=window.id, area=2.0),
                            DoorOrWindow(material_id=door.id, area=1.0),
                        ],
                    )
                ]
            )
        ]

        result = calculate_heat_loss_by_material_type(
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        )

        assert result == {
            MaterialType.WALL: pytest.approx(7.0 * 9.0 * wall.u_value),
            MaterialType.WINDOW: pytest.approx(9.0 * 1.5 * 2.0),
            MaterialType.DOOR: pytest.approx(9.0 * 2.5 * 1.0),
        }
