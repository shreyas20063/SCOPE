"""LQG 'noise' sliders are Kalman design weights, labelled as such (BUG-309).

No sim injects noise: the two sliders only set Q_kf / R_kf of the observer.
They must not read as "noise in the simulation", and they must still act
(the observer starts at the equilibrium, so its gain L shapes the response)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.catalog import SIMULATION_CATALOG
from simulations.furuta_pendulum import FurutaPendulumSimulator

LQG_SIMS = [s for s in SIMULATION_CATALOG
            if any(c.get("name") == "lqg_process_noise" for c in s.get("controls", []))]


def _control(sim, name):
    return next(c for c in sim["controls"] if c.get("name") == name)


def test_every_lqg_sim_found():
    ids = {s["id"] for s in LQG_SIMS}
    assert {"furuta_pendulum", "mass_spring_system", "inverted_pendulum_3d",
            "ball_beam_3d", "coupled_tanks_3d"} <= ids, ids


def test_labels_name_the_kalman_weights_and_say_no_noise_is_simulated():
    for sim in LQG_SIMS:
        q = _control(sim, "lqg_process_noise")
        r = _control(sim, "lqg_sensor_noise")
        assert q["label"].startswith("Kalman Q"), (sim["id"], q["label"])
        assert r["label"].startswith("Kalman R"), (sim["id"], r["label"])
        for c in (q, r):
            assert "No noise is added" in c.get("description", ""), (sim["id"], c["name"])


def test_furuta_kalman_weight_changes_the_response():
    def theta(q):
        sim = FurutaPendulumSimulator("furuta_pendulum")
        sim.initialize({"controller": "lqg", "lqg_process_noise": q, "lqg_sensor_noise": 0.01})
        return np.asarray(sim._theta)

    a, b = theta(0.001), theta(1.0)
    assert a.shape == b.shape
    assert np.max(np.abs(a - b)) > 1e-4
