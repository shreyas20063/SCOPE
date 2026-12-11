"""phase_portrait: the time-response plot shows the forward response (BUG-300)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.phase_portrait import PhasePortraitSimulator


def test_time_series_starts_at_the_initial_condition():
    s = PhasePortraitSimulator("phase_portrait")
    s.initialize({"preset": "simple_pendulum"})
    s.handle_action("add_trajectory", {"x1": 2.0, "x2": 1.0})
    ts = next(p for p in s.get_plots() if p["id"] == "time_series")
    t, x1, x2 = ts["data"][0]["x"], ts["data"][0]["y"], ts["data"][1]["y"]
    assert min(t) >= 0.0 and abs(t[0]) < 1e-12
    assert abs(x1[0] - 2.0) < 1e-9 and abs(x2[0] - 1.0) < 1e-9
    # damped pendulum below the separatrix energy: bounded, decays to 0
    assert max(map(abs, x1)) < 3 and abs(x1[-1]) < 0.05
    # the portrait still carries the backward branch
    traj = s._trajectories[-1]
    assert min(traj["t"]) < 0
