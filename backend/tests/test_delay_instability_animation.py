"""BUG-262: the animation buttons (▶ step, ◀ step, ▶ Play = repeated
step_forward) did nothing — main.py sends step_forward/step_backward to
methods of those names and silently returns get_state() when they are
missing. Exercised through the same /execute route the frontend uses."""
import uuid

from fastapi.testclient import TestClient

from main import app


def test_step_buttons_advance_the_animation_over_http():
    client = TestClient(app)
    headers = {"X-Session-ID": f"test-delay-{uuid.uuid4().hex[:12]}"}
    base = "/api/simulations/delay_instability"

    def act(action):
        r = client.post(f"{base}/execute", headers=headers, json={"action": action, "params": {}})
        assert r.status_code == 200, r.text
        m = r.json()["data"]["metadata"]
        return m["animation_step"], m["animation_active"]

    assert act("step_forward") == (1, True)
    assert act("step_forward") == (2, True)
    assert act("step_backward") == (1, True)
    assert act("reset_animation") == (0, False)
