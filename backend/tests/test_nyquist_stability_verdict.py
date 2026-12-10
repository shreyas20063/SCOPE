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


def _ref_margins(num, den):
    """Independent margins: |L| = 1 and Im L = 0 located by root-finding;
    PM = wrap(180° + ∠L) needs no unwrapping; GM nearest 0 dB, ω = 0 included."""
    from scipy.optimize import brentq
    L = lambda w: np.polyval(num, 1j * w) / np.polyval(den, 1j * w)
    w = np.logspace(-4, 4, 200001)
    m = np.abs(L(w)) - 1.0
    pms = []
    for i in np.where(np.diff(np.sign(m)))[0]:
        wg = brentq(lambda x: abs(L(x)) - 1.0, w[i], w[i + 1])
        pms.append(((180.0 + np.degrees(np.angle(L(wg)))) % 360.0 + 180.0) % 360.0 - 180.0)
    im = np.imag(L(w))
    gms = [-20 * np.log10(abs(L(0.0)))] if np.real(L(0.0)) < 0 and np.isfinite(L(0.0)) else []
    for i in np.where(np.diff(np.sign(im)))[0]:
        wp = brentq(lambda x: np.imag(L(x)), w[i], w[i + 1])
        if np.real(L(wp)) < 0:
            gms.append(-20 * np.log10(abs(L(wp))))
    pm = min(pms, key=abs) if pms else None
    gm = min(gms, key=abs) if gms else None
    return gm, pm


def test_margins_match_an_independent_reference():
    # BUG-284: the time-delay preset at K = 20 read GM −14.4 dB, PM −307.6°
    # (truth GM +3.9 dB, PM 52.4°); the RHP-pole preset had no GM at all.
    for params in (dict(preset="time_delay", gain_K=20), dict(preset="time_delay", gain_K=70),
                   dict(preset="rhp_pole_stable", gain_K=1), dict(preset="unstable_third_order", gain_K=3),
                   dict(preset="stable_second_order", gain_K=10, zeta=0.1)):
        s = _sim(**params)
        gm, pm = _ref_margins(s._num_coeffs, s._den_coeffs)
        si = s._stability_info
        assert (si["gain_margin_db"] is None) == (gm is None), params
        assert (si["phase_margin_deg"] is None) == (pm is None), params
        if gm is not None:
            assert abs(si["gain_margin_db"] - gm) < 0.05, params
        if pm is not None:
            assert abs(si["phase_margin_deg"] - pm) < 0.1, params


def test_conditionally_stable_preset_has_a_stable_island():
    # BUG-285: the old K(s+z)/(s(s+1)(s+3)(s+4)) was stable only for small K.
    # Ogata's example: stable K < 15.6, unstable 15.6–67.5, stable 67.5–163.6.
    verdicts = [_status(preset="conditionally_stable", gain_K=K) for K in (10, 40, 80)]
    assert verdicts == ["Stable", "Unstable", "Stable"]
    s = _sim(preset="conditionally_stable", gain_K=40)
    c = s._stability_criterion
    assert (c["P"], c["Z"], c["N"]) == (0, 2, 2)
    from simulations.catalog import SIMULATION_CATALOG
    cat = next(x for x in SIMULATION_CATALOG if x["id"] == "nyquist_stability")
    zero = next(c for c in cat["controls"] if c["name"] == "zero_z")
    assert zero["visible_when"] == {"preset": "rhp_pole_stable"}   # no inert slider


def test_nmp_preset_is_offered_and_limited_by_b_over_2():
    # BUG-287: defined in the simulator but missing from the catalog dropdown.
    from simulations.catalog import SIMULATION_CATALOG
    cat = next(x for x in SIMULATION_CATALOG if x["id"] == "nyquist_stability")
    preset = next(c for c in cat["controls"] if c["name"] == "preset")
    assert "non_minimum_phase" in [o["value"] for o in preset["options"]]
    pole_b = next(c for c in cat["controls"] if c["name"] == "pole_b")
    assert "non_minimum_phase" in pole_b["visible_when"]["preset"]
    # CL: s² + (3 + K)s + 2 − 2K  →  stable K < 1, marginal at 1 (b = 2)
    base = dict(preset="non_minimum_phase", pole_b=2)
    assert [_status(**base, gain_K=K) for K in (0.5, 1.0, 1.5)] == ["Stable", "Marginally Stable", "Unstable"]
