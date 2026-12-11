"""mimo_design_studio: presets size the design weights for their plant (BUG-304)."""
import os
import sys

import numpy as np
from scipy.linalg import solve_continuous_are

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.mimo_design_studio import MIMODesignStudioSimulator


def test_every_design_works_after_switching_presets():
    s = MIMODesignStudioSimulator("mimo_design_studio")
    s.initialize({"preset": "aircraft_lateral"})
    for preset in ("dc_motor_flex", "coupled_spring_mass", "dc_motor_flex", "aircraft_lateral"):
        s.update_parameter("preset", preset)
        p = MIMODesignStudioSimulator._PRESETS[preset]
        A, B = np.array(p["A"], float), np.array(p["B"], float)
        for mode in ("pole_placement", "lqr", "lqg"):
            s.update_parameter("design_mode", mode)
            c = s.handle_action("compute_controller", {})["metadata"]["controller"]
            assert "error" not in c, (preset, mode, c.get("error"))
            if mode == "lqr":
                n, m = A.shape[0], B.shape[1]
                K = np.linalg.solve(np.eye(m), B.T @ solve_continuous_are(A, B, np.eye(n), np.eye(m)))
                assert np.allclose(np.array(c["K"]), K, atol=1e-8), preset


def test_no_inert_step_channel_control():
    # BUG-305: "Step Input Channel" was never read; the response grid already
    # shows the step from every input to every output.
    from simulations.catalog import SIMULATION_CATALOG
    cat = next(x for x in SIMULATION_CATALOG if x["id"] == "mimo_design_studio")
    assert "step_input_channel" not in [c["name"] for c in cat["controls"]]
