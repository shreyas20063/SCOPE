"""controller_tuning_lab margins against an independent reference (BUG-289).

scipy.signal.bode unwraps from the first sample's branch, so Type-2 loops
(double integrator + PI/PID) and open-loop-unstable plants with integral
action read PM 341°–472°; open-loop-unstable plants never had a GM.
"""
import os
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.controller_tuning_lab import ControllerTuningLabSimulator


def _ref(num, den):
    """|L| = 1 and Im L = 0 by root-finding; PM = wrap(180° + ∠L); GM nearest
    0 dB with the ω = 0 crossing when L(0) is finite and negative."""
    L = lambda w: np.polyval(num, 1j * w) / np.polyval(den, 1j * w)
    w = np.logspace(-4, 4, 200001)
    pms, gms = [], []
    m = np.abs(L(w)) - 1.0
    for i in np.where(np.diff(np.sign(m)))[0]:
        wg = brentq(lambda x: abs(L(x)) - 1.0, w[i], w[i + 1])
        pms.append(((180.0 + np.degrees(np.angle(L(wg)))) % 360.0 + 180.0) % 360.0 - 180.0)
    if np.polyval(den, 0) != 0 and np.real(L(0.0)) < 0:
        gms.append(-20 * np.log10(abs(L(0.0))))
    im = np.imag(L(w))
    for i in np.where(np.diff(np.sign(im)))[0]:
        wp = brentq(lambda x: np.imag(L(x)), w[i], w[i + 1])
        if np.real(L(wp)) < 0:
            gms.append(-20 * np.log10(abs(L(wp))))
    return (min(gms, key=abs) if gms else None), (min(pms, key=abs) if pms else None)


def test_margins_match_reference_for_type2_and_unstable_plants():
    cases = [
        dict(plant_preset="double_integrator", controller_type="PI", Kp=2, Ki=1),
        dict(plant_preset="double_integrator", controller_type="PID", Kp=10, Ki=5, Kd=1),
        dict(plant_preset="unstable", controller_type="P", Kp=2),
        dict(plant_preset="unstable", controller_type="PI", Kp=2, Ki=1),
        dict(plant_preset="second_order", controller_type="PID", Kp=2, Ki=1, Kd=0.5),
    ]
    for c in cases:
        s = ControllerTuningLabSimulator("controller_tuning_lab")
        s.initialize(c)
        perf = s.get_state()["metadata"]["performance"]
        gm, pm = _ref(s._ol_num, s._ol_den)
        assert (perf["gain_margin_db"] is None) == (gm is None), c
        assert (perf["phase_margin_deg"] is None) == (pm is None), c
        if gm is not None:
            assert abs(perf["gain_margin_db"] - gm) < 0.1, c
        if pm is not None:
            assert abs(perf["phase_margin_deg"] - pm) < 0.2, c


def test_gain_strings_have_no_negative_zero():
    # BUG-290: pole placement on the 2nd-order plant read "K = [-0, -19]".
    s = ControllerTuningLabSimulator("controller_tuning_lab")
    s.initialize(dict(plant_preset="second_order", controller_type="pole_placement"))
    assert s.get_state()["metadata"]["state_feedback_K_str"] == "K = [0, -19]"
