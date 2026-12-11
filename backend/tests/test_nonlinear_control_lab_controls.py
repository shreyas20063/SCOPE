"""nonlinear_control_lab: controls shown only where they act (BUG-301), and the
linearisation / LQR gain against independent references."""
import os
import sys

import numpy as np
from scipy.linalg import solve_continuous_are

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.catalog import SIMULATION_CATALOG
from simulations.nonlinear_control_lab import NonlinearControlLabSimulator, _get_preset_plants

PLANT_PRESETS = _get_preset_plants()

CAT = next(x for x in SIMULATION_CATALOG if x["id"] == "nonlinear_control_lab")
CTRL = {c["name"]: c for c in CAT["controls"]}


def _shown(name, **values):
    vw = CTRL[name].get("visible_when") or {}
    return all((values.get(k) in v) if isinstance(v, list) else values.get(k) == v for k, v in vw.items())


def test_state_and_input_controls_follow_the_plant():
    for preset, pdef in PLANT_PRESETS.items():
        n, m = pdef["n_states"], pdef["n_inputs"]
        vals = dict(plant_preset=preset, controller_method="lqr")
        assert _shown("lqr_q3", **vals) == (n >= 3), preset
        assert _shown("lqr_q4", **vals) == (n >= 4), preset
        assert _shown("lqr_r2", **vals) == (m >= 2), preset
        assert _shown("ic_offset_4", plant_preset=preset) == (n >= 4), preset
        assert _shown("pole_real_4", plant_preset=preset, controller_method="pole_placement") == (n >= 4), preset
        # one option per real equilibrium, shown only when there is a choice
        assert _shown("equilibrium_idx", plant_preset=preset) == (len(pdef["equilibria"]) > 1), preset
    eq_labels = [o["label"] for o in CTRL["equilibrium_idx"]["options"]]
    assert len(eq_labels) == len(PLANT_PRESETS["inverted_pendulum"]["equilibria"])


def test_linearisation_and_lqr_against_references():
    for preset in PLANT_PRESETS:
        s = NonlinearControlLabSimulator("nonlinear_control_lab")
        s.initialize({"plant_preset": preset})
        s.get_state()
        A, B = np.array(s._A, float), np.array(s._B, float)
        xe, ue, f = np.array(s._x_eq, float), np.array(s._u_eq, float), s._f_numeric
        n, m, h = len(xe), B.shape[1], 1e-6
        Afd = np.column_stack([(f(xe + h * e, ue) - f(xe - h * e, ue)) / (2 * h) for e in np.eye(n)])
        Bfd = np.column_stack([(f(xe, ue + h * e) - f(xe, ue - h * e)) / (2 * h) for e in np.eye(m)])
        assert np.allclose(A, Afd, atol=1e-6) and np.allclose(B, Bfd, atol=1e-6), preset
        Q = np.diag([float(s.parameters[f"lqr_q{i + 1}"]) for i in range(n)])
        R = np.diag([float(s.parameters[f"lqr_r{i + 1}"]) for i in range(m)])
        K = np.linalg.solve(R, B.T @ solve_continuous_are(A, B, Q, R))
        assert np.allclose(np.array(s._K, float), K, atol=1e-8), preset


def test_phase_plane_frame_kept_when_vector_field_hidden():
    # BUG-302: with "Show Vector Field" off, vector_field (the canvas's
    # coordinate frame) was None, so the canvas never redrew.
    s = NonlinearControlLabSimulator("nonlinear_control_lab")
    s.initialize({"plant_preset": "van_der_pol", "show_vector_field": False})
    m = s.get_state()["metadata"]
    assert m["vector_field"] is not None and len(m["vector_field"]["x_grid"]) > 1
    assert m["show_vector_field"] is False


# ---- BUG-312: default phase plane is a position-velocity pair per plant ----

def _field_max(state):
    vf = state["metadata"]["vector_field"]
    return float(np.max(np.asarray(vf["magnitudes"])))


def test_default_phase_plane_has_a_nonzero_vector_field():
    sim = NonlinearControlLabSimulator("nonlinear_control_lab")
    sim.initialize({})
    st = sim.get_state()
    assert (st["metadata"]["projection_x"], st["metadata"]["projection_y"]) == (2, 3)
    assert _field_max(st) > 1e-3

    st = sim.update_parameter("plant_preset", "ball_and_beam")
    assert (st["metadata"]["projection_x"], st["metadata"]["projection_y"]) == (0, 1)
    assert _field_max(st) > 1e-3

    st = sim.update_parameter("plant_preset", "van_der_pol")
    assert (st["metadata"]["projection_x"], st["metadata"]["projection_y"]) == (0, 1)


def test_catalog_defaults_match_the_simulator():
    assert CTRL["projection_x"]["default"] == "2"
    assert CTRL["projection_y"]["default"] == "3"
    assert CAT["default_params"]["projection_x"] == "2"
    assert CAT["default_params"]["projection_y"] == "3"


def test_user_projection_survives_other_changes_and_explicit_init():
    sim = NonlinearControlLabSimulator("nonlinear_control_lab")
    sim.initialize({"projection_x": "0", "projection_y": "1"})
    assert (sim.parameters["projection_x"], sim.parameters["projection_y"]) == ("0", "1")
    sim.update_parameter("lqr_q1", 5.0)
    sim.update_parameter("plant_preset", "inverted_pendulum")   # unchanged preset
    assert (sim.parameters["projection_x"], sim.parameters["projection_y"]) == ("0", "1")
