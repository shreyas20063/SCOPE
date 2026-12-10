"""BUG-254: the H(s) expression box (Apply / Enter / blur) sends the custom
action "parse_expression" to /execute; the simulator named its handler
``execute`` instead of ``handle_action``, so the API answered 400
"Unknown action" and the system never changed. Exercised through the same
HTTP route the frontend uses."""
import uuid

import numpy as np
from fastapi.testclient import TestClient

from main import app


def test_parse_expression_action_updates_the_system():
    client = TestClient(app)
    headers = {"X-Session-ID": f"test-vfr-{uuid.uuid4().hex[:12]}"}
    base = "/api/simulations/vector_freq_response"
    r = client.post(f"{base}/execute", headers=headers,
                    json={"action": "parse_expression", "params": {"expression": "3(s+2)/(s+4)"}})
    assert r.status_code == 200, r.text
    meta = r.json()["data"]["metadata"]
    poles = sorted(complex(p["real"], p["imag"]).real for p in meta["poles"])
    zeros = sorted(complex(z["real"], z["imag"]).real for z in meta["zeros"])
    assert np.allclose(poles, [-4.0]) and np.allclose(zeros, [-2.0])
    assert r.json()["data"]["parameters"]["preset"] == "custom"
