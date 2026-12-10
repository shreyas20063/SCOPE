"""BUG-182: "Auto-Tune (Fast)" and "Auto-Tune (ITAE)" ran the identical 12 s
Nelder-Mead search. Fast now returns the best of the starting weightings."""
import numpy as np
import pytest

import core.controllers as ctl
from simulations.furuta_pendulum import FurutaPendulumSimulator
from simulations.ball_beam_3d import BallBeam3DSimulator
from simulations.inverted_pendulum_3d import InvertedPendulum3DSimulator

CANDIDATE_Q = {1.0, 10.0, 100.0}


@pytest.mark.parametrize("cls,sim_id", [
    (FurutaPendulumSimulator, "furuta_pendulum"),
    (BallBeam3DSimulator, "ball_beam_3d"),
    (InvertedPendulum3DSimulator, "inverted_pendulum_3d"),
])
def test_fast_and_itae_are_different_controllers(cls, sim_id, monkeypatch):
    calls = {"minimize": 0}
    real_minimize = ctl.optimize.minimize

    def counting_minimize(*a, **k):
        calls["minimize"] += 1
        return real_minimize(*a, **k)

    monkeypatch.setattr(ctl.optimize, "minimize", counting_minimize)

    fast = cls(sim_id)
    fast.initialize({})
    fast.update_parameter("controller", "zn_closed")
    assert calls["minimize"] == 0  # no Nelder-Mead search for the fast option

    itae = cls(sim_id)
    itae.initialize({})
    itae.update_parameter("controller", "itae_optimal")
    assert calls["minimize"] == 1


def test_fast_returns_a_starting_weighting_that_stabilises():
    sim = FurutaPendulumSimulator("furuta_pendulum")
    sim.initialize({})
    sim.update_parameter("controller", "zn_closed")
    q = np.diag(np.array(sim._controller_info["Q"]))
    assert set(np.round(q, 6)) <= CANDIDATE_Q
    eig = np.array(sim._controller_info["cl_eigenvalues"], dtype=complex)
    assert np.max(eig.real) < 0
