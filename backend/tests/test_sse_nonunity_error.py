"""steady_state_error: the plotted error matches the FVT definition (BUG-294).

The panel defines E(s) = R(s) − H(s)Y(s) = R/(1+GH) (actuating error); with
H = 2 on G = 10/(s(s+5)) it reports e_ss(ramp) = 1/Kv = 0.25 and e_ss(step) = 0,
but the plot showed r − y, which tends to 0.5 for a step.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.steady_state_error import SteadyStateErrorSimulator


def _err(input_type, **fb):
    s = SteadyStateErrorSimulator("steady_state_error")
    s.initialize({"plant_preset": "type1_standard", "gain_K": 10, "input_type": input_type, **fb})
    m = s.get_state()["metadata"]
    trace = next(p for p in s.get_plots() if p["id"] == "error_signal")["data"][0]
    return m["steady_state_errors"][input_type], trace


def test_nonunity_error_converges_to_the_reported_ess():
    fb = dict(feedback_type="custom", feedback_num="2", feedback_den="1")
    ess, tr = _err("ramp", **fb)
    assert abs(ess - 0.25) < 1e-9
    assert abs(tr["y"][-1] - 0.25) < 0.005
    ess, tr = _err("step", **fb)
    assert ess == 0.0 and abs(tr["y"][-1]) < 0.02          # r − y would be ≈ 0.5
    assert "Actuating" in tr["name"]


def test_unity_error_unchanged():
    ess, tr = _err("ramp", feedback_type="unity")
    assert abs(ess - 0.5) < 1e-9 and abs(tr["y"][-1] - 0.5) < 0.01
    assert tr["name"] == "Error e(t)"


def _ref_pm(num, den):
    """PM from |L| = 1 by root-finding; wrap(180° + ∠L) needs no unwrapping."""
    import numpy as np
    from scipy.optimize import brentq
    L = lambda w: np.polyval(num, 1j * w) / np.polyval(den, 1j * w)
    w = np.logspace(-4, 4, 100001)
    m = np.abs(L(w)) - 1.0
    pms = []
    for i in np.where(np.diff(np.sign(m)))[0]:
        wg = brentq(lambda x: abs(L(x)) - 1.0, w[i], w[i + 1])
        pms.append(((180.0 + np.degrees(np.angle(L(wg)))) % 360.0 + 180.0) % 360.0 - 180.0)
    return min(pms, key=abs)


def test_type2_and_type3_phase_margins():
    # BUG-295: Type-2/3 presets read PM 232°–359° (360° branch error).
    for preset in ("type2_standard", "type2_complex", "type3"):
        for K in (2, 50):
            s = SteadyStateErrorSimulator("steady_state_error")
            s.initialize({"plant_preset": preset, "gain_K": K})
            pm = s.get_state()["metadata"]["phase_margin"]
            num, den = s._get_plant_tf()
            assert abs(pm - _ref_pm(num, den)) < 0.2, (preset, K, pm)
