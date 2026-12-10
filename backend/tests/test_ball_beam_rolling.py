"""ball_beam_3d: rolling-ball dynamics (BUG-307).

A solid ball rolling without slipping obeys (J_b/R² + m) r̈ = m r α̇² − m g sin α
with J_b = 2/5 m R², i.e. r̈ = (5/7)(r α̇² − g sin α). The model was a sliding
point mass (factor 1).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.ball_beam_3d import BallBeam3DSimulator


def _sim(**p):
    s = BallBeam3DSimulator("ball_beam_3d")
    s.initialize(p)
    return s


def test_rolling_ball_acceleration_is_five_sevenths():
    s = _sim(ball_mass=0.1, ball_radius=0.03)
    g = s.G
    alpha, alpha_dot, r = 0.1, 0.5, 0.2
    xd = s._dynamics(np.array([r, 0.0, alpha, alpha_dot]), np.array([0.0]))
    assert abs(xd[1] - (5.0 / 7.0) * (r * alpha_dot**2 - g * np.sin(alpha))) < 1e-12


def test_beam_inertia_includes_the_ball():
    s = _sim(ball_mass=0.2, ball_radius=0.05, beam_length=1.0)
    m, R, g = 0.2, 0.05, s.G
    J = 0.5 * 1.0**2 / 12.0 + 0.4 * m * R**2 + m * 0.1**2
    xd = s._dynamics(np.array([0.1, 0.0, 0.0, 0.0]), np.array([1.0]))
    assert abs(xd[3] - (1.0 - m * g * 0.1) / J) < 1e-12


def test_designed_controllers_still_balance_the_ball():
    for c in ("lqr", "pole_placement", "lqg"):
        s = _sim(controller=c)
        s.get_state()
        assert s._result["metrics"]["is_stable"], c
