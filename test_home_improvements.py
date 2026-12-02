from uuid import uuid4

import home_improvements
from materials import Material, MaterialType
from room import Room, WallFloorOrCeiling


class SessionState(dict):
    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError as error:
            raise AttributeError(name) from error

    def __setattr__(self, name, value):
        self[name] = value


def _session_state():
    return SessionState(
        materials=[Material(name="Brick", type=MaterialType.WALL, u_value=2.0)],
        rooms=[Room(name="Living room", volume=100.0, air_changes_per_hour=1.0)],
    )


def test_initializes_baseline_for_legacy_session(monkeypatch):
    state = _session_state()
    monkeypatch.setattr(home_improvements.st, "session_state", state)

    home_improvements.ensure_home_improvements_initialized()

    assert state.home_improvements == []
    assert state.design_outdoor_temperature == -3.0
    assert state.design_indoor_temperature == 19.0
    assert state.design_ground_temperature == 10.0
    assert state.home_improvement_baseline[1] == 726.0


def test_recording_improvements_uses_previous_record_as_baseline(monkeypatch):
    state = _session_state()
    monkeypatch.setattr(home_improvements.st, "session_state", state)
    home_improvements.ensure_home_improvements_initialized()

    state.design_outdoor_temperature = -4.0
    assert home_improvements.record_home_improvement(
        "Colder design day", cost_gbp=1250.0
    )
    (first,) = state.home_improvements
    assert first.cost_gbp == 1250.0
    assert first.heat_loss_before == 726.0
    assert first.heat_loss_after == 759.0
    assert first.heat_loss_change == 33.0
    assert first.air_loss_coefficient_before == first.air_loss_coefficient_after
    assert first.ground_loss_coefficient_before == first.ground_loss_coefficient_after
    assert first.heat_loss_breakdown is not None
    assert first.heat_loss_breakdown.heat_loss_by_room == [("Living room", 759.0)]
    assert first.heat_loss_breakdown.air_change_heat_loss == 759.0
    assert first.heat_loss_breakdown.conduction_heat_loss == 0.0
    assert any("Design outdoor temperature" in change for change in first.changes)

    state.rooms[0].volume = 200.0
    assert home_improvements.record_home_improvement("Larger room")
    second = state.home_improvements[1]
    assert second.heat_loss_before == first.heat_loss_after
    assert second.heat_loss_after == 1518.0
    assert second.air_loss_coefficient_before is not None
    assert second.air_loss_coefficient_after == (second.air_loss_coefficient_before * 2)
    assert any("volume changed" in change for change in second.changes)

    assert not home_improvements.record_home_improvement("No changes")
    assert len(state.home_improvements) == 2


def test_configuration_diff_summarizes_surface_and_material_changes():
    brick = Material(id=uuid4(), name="Brick", type=MaterialType.WALL, u_value=2.0)
    insulated_before = Material(
        id=uuid4(), name="Insulated brick", type=MaterialType.WALL, u_value=0.8
    )
    insulated_after = Material(
        id=insulated_before.id,
        name="Insulated brick",
        type=MaterialType.WALL,
        u_value=0.5,
    )
    surface_before = WallFloorOrCeiling(
        id=uuid4(),
        material_id=brick.id,
        name="External wall",
        area=20.0,
    )
    surface_after = WallFloorOrCeiling(
        id=surface_before.id,
        material_id=insulated_after.id,
        name="External wall",
        area=25.0,
    )
    room_before = Room(
        id=uuid4(),
        name="Living room",
        walls_floors_and_ceilings=[surface_before],
    )
    room_after = Room(
        id=room_before.id,
        name="Living room",
        walls_floors_and_ceilings=[surface_after],
    )
    before = home_improvements.ConfigurationSnapshot(
        materials=[brick, insulated_before],
        rooms=[room_before],
        design_outdoor_temperature=-3.0,
        design_indoor_temperature=19.0,
        design_ground_temperature=10.0,
    )
    after = home_improvements.ConfigurationSnapshot(
        materials=[brick, insulated_after],
        rooms=[room_after],
        design_outdoor_temperature=-3.0,
        design_indoor_temperature=19.0,
        design_ground_temperature=10.0,
    )

    changes = home_improvements.describe_configuration_changes(before, after)

    assert any("U-value changed from 0.80 W/m²K to 0.50 W/m²K" in c for c in changes)
    assert any("area changed from 20.00 m² to 25.00 m²" in c for c in changes)
    assert any("material changed from Brick to Insulated brick" in c for c in changes)
