from io import BytesIO
from types import SimpleNamespace

import save_and_load


def test_serialize_and_load_session_state(monkeypatch):
    original_session_state = SimpleNamespace(rooms=[], value="saved")
    monkeypatch.setattr(save_and_load.st, "session_state", original_session_state)

    serialized_state = save_and_load.serialize_session_state()

    monkeypatch.setattr(
        save_and_load.st,
        "session_state",
        SimpleNamespace(rooms=[], value="changed"),
    )
    save_and_load.load_session_state(BytesIO(serialized_state))

    assert save_and_load.st.session_state.value == "saved"
