from datetime import UTC, datetime
from io import BytesIO
from types import SimpleNamespace

from hestia.persistence.session import load_session_state, serialize_session_state
from hestia.improvements.home_improvements import (
    ConfigurationSnapshot,
    HomeImprovement,
)


def test_serialize_and_load_session_state(monkeypatch):
    improvement = HomeImprovement(
        name="Insulate walls",
        recorded_at=datetime.now(UTC),
        changes=["Wall U-value changed"],
        heat_loss_before=1200.0,
        heat_loss_after=900.0,
        cost_gbp=1500.0,
        air_loss_coefficient_before=100.0,
        ground_loss_coefficient_before=20.0,
        air_loss_coefficient_after=70.0,
        ground_loss_coefficient_after=10.0,
    )
    baseline = (
        ConfigurationSnapshot(
            materials=[],
            rooms=[],
            design_outdoor_temperature=-3.0,
            design_indoor_temperature=19.0,
            design_ground_temperature=10.0,
        ),
        1200.0,
    )
    original_session_state = SimpleNamespace(
        rooms=[],
        value="saved",
        home_improvements=[improvement],
        home_improvement_baseline=baseline,
    )
    serialized_state = serialize_session_state(original_session_state)
    loaded_state = load_session_state(BytesIO(serialized_state))

    assert loaded_state.value == "saved"
    assert loaded_state.home_improvements == [improvement]
    assert loaded_state.home_improvement_baseline == baseline
