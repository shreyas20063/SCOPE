"""nyquist_stability: verdict from the closed-loop poles, margins vs closed form.

BUG-283: any curve within 0.02 of (−1, 0) was called "Marginally Stable",
so K/(s(s+1)(s+2)) at K = 5.9 (stable) and 6.1 (unstable) both read marginal.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.nyquist_stability import NyquistStabilitySimulator


def _sim(**params):
    s = NyquistStabilitySimulator("nyquist_stability")
    s.initialize(params)
    return s


def _status(**params):
    return _sim(**params)._stability_criterion["stability_status"]


def test_near_critical_gains_follow_the_closed_loop_poles():
    # s³ + 3s² + 2s + K: stable K < 6, ±j√2 at K = 6, unstable K > 6
    base = dict(preset="unstable_third_order", pole_a=1, pole_b=2)
    assert _status(**base, gain_K=5.9) == "Stable"
    assert _status(**base, gain_K=6.0) == "Marginally Stable"
    assert _status(**base, gain_K=6.1) == "Unstable"


def test_every_preset_and_gain_agrees_with_the_roots():
    presets = ["stable_simple", "stable_second_order", "unstable_third_order",
               "conditionally_stable", "rhp_pole_stable", "double_integrator", "time_delay"]
    for p in presets:
        for K in (0.1, 1, 5.9, 6, 6.1, 20, 70, 100):
            s = _sim(preset=p, gain_K=K)
            mx = float(np.max(s._cl_poles.real))
            truth = "Unstable" if mx > 1e-7 else ("Marginally Stable" if mx > -1e-7 else "Stable")
            assert s._stability_criterion["stability_status"] == truth, (p, K)
