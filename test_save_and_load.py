from datetime import UTC, datetime
from io import BytesIO
from types import SimpleNamespace

import save_and_load
from home_improvements import ConfigurationSnapshot, HomeImprovement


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
    monkeypatch.setattr(save_and_load.st, "session_state", original_session_state)

    serialized_state = save_and_load.serialize_session_state()

    monkeypatch.setattr(
        save_and_load.st,
        "session_state",
        SimpleNamespace(rooms=[], value="changed"),
    )
    save_and_load.load_session_state(BytesIO(serialized_state))

    assert save_and_load.st.session_state.value == "saved"
    assert save_and_load.st.session_state.home_improvements == [improvement]
    assert save_and_load.st.session_state.home_improvement_baseline == baseline
