"""Gain/phase margins of nyquist_bode_comparison against closed-form values.

BUG-273: the Bode phase began on np.angle's (-180°, 180°] branch, so a Type-2
plant started at +179.4° instead of -180.6° and its PM came out 360° too big.
"""
import os
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.nyquist_bode_comparison import NyquistBodeComparisonSimulator


def _info(**params):
    s = NyquistBodeComparisonSimulator("nyquist_bode_comparison")
    s.initialize(params)
    return s, s.get_state()["metadata"]["stability_info"]


def test_type2_plant_phase_starts_near_minus_180_and_pm_is_negative():
    # G = 1/(s²(s+1)): |G| = 1 where ω²√(ω²+1) = 1; ∠G = −180° − atan ω
    s, si = _info(preset="custom", gain_K=1, custom_num="1", custom_den="1, 1, 0, 0")
    wgc = brentq(lambda w: w**2 * np.sqrt(w**2 + 1) - 1, 0.1, 2)
    pm = 180.0 + (-180.0 - np.degrees(np.arctan(wgc)))
    assert abs(s._phase_deg[0] - (-180.0 - np.degrees(np.arctan(s._omega[0])))) < 1e-6
    assert abs(si["gain_crossover_freq"] - wgc) < 1e-3
    assert abs(si["phase_margin_deg"] - pm) < 0.05          # −40.99°, was +319.01°


def test_open_loop_unstable_plant_margins():
    # G = 0.5(s+1)/(s(s−1)): ∠G(jω) = 2·atan ω − 270°, |G(j0.5)| = 1, |G(j1)| = 0.5
    _, si = _info(preset="custom", gain_K=0.5, custom_num="1, 1", custom_den="1, -1, 0")
    assert abs(si["gain_crossover_freq"] - 0.5) < 1e-3
    assert abs(si["phase_margin_deg"] - (2 * np.degrees(np.arctan(0.5)) - 90.0)) < 0.05   # −36.87°
    assert abs(si["phase_crossover_freq"] - 1.0) < 1e-3
    assert abs(si["gain_margin_db"] - 20 * np.log10(2.0)) < 0.05                          # +6.02 dB


def test_type1_and_type0_unchanged():
    _, si = _info(preset="marginally_stable", gain_K=3)          # 3/(s(s+1)(s+2))
    assert abs(si["phase_crossover_freq"] - np.sqrt(2)) < 1e-3
    assert abs(si["gain_margin_db"] - 20 * np.log10(2.0)) < 0.05
    _, si = _info(preset="second_order", gain_K=1, omega_0=5, zeta=0.5)
    assert abs(si["phase_margin_deg"] - 90.0) < 0.05


def test_resonant_loop_reports_the_smaller_phase_margin():
    # BUG-274: G = K·ω0²/(s²+2ζω0 s+ω0²), K=0.5, ζ=0.05: |G| crosses 0 dB on the
    # way up (PM ≈ 172°) and again on the way down (PM ≈ 14°); the margin is 14°.
    K, w0, z = 0.5, 5.0, 0.05
    _, si = _info(preset="second_order", gain_K=K, omega_0=w0, zeta=z)
    mag = lambda w: K * w0**2 / np.hypot(w0**2 - w**2, 2 * z * w0 * w)
    w_hi = brentq(lambda w: mag(w) - 1, w0, 10 * w0)
    pm_hi = 180.0 - np.degrees(np.arctan2(2 * z * w0 * w_hi, w0**2 - w_hi**2))
    assert abs(si["gain_crossover_freq"] - w_hi) < 1e-3
    assert abs(si["phase_margin_deg"] - pm_hi) < 0.05


def test_gain_margin_is_the_crossing_nearest_0_db():
    # Ogata's conditionally stable loop, K = 40: the Nyquist curve crosses the
    # negative real axis three times; GM is the crossing closest to −1.
    N, D = [1, 2, 4], [1, 11.4, 39, 43.6, 24, 0]
    s, si = _info(preset="custom", gain_K=40, custom_num="1, 2, 4", custom_den="1, 11.4, 39, 43.6, 24, 0")
    gms = []
    for w in (1.213, 2.151, 3.755):   # where Im G(jω) = 0 (as in the root-locus test)
        w = brentq(lambda x: np.imag(40 * np.polyval(N, 1j * x) / np.polyval(D, 1j * x)), w - 0.05, w + 0.05)
        gms.append((w, -20 * np.log10(abs(40 * np.polyval(N, 1j * w) / np.polyval(D, 1j * w)))))
    w_ref, gm_ref = min(gms, key=lambda g: abs(g[1]))
    assert abs(si["phase_crossover_freq"] - w_ref) < 1e-3
    assert abs(si["gain_margin_db"] - gm_ref) < 0.05


def _status(**params):
    return _info(**params)[1]["stability_status"]


def test_stability_verdict_is_the_closed_loop_one():
    # BUG-275: the verdict was inferred from the margins.
    # 2(s+1)/(s(s−1)): GM −6 dB, yet CL s² + s + 2 is stable.
    assert _status(preset="custom", gain_K=2, custom_num="1, 1", custom_den="1, -1, 0") == "Stable"
    # 0.5(s+1)/(s(s−1)): CL s² − 0.5s + 0.5, unstable.
    assert _status(preset="custom", gain_K=0.5, custom_num="1, 1", custom_den="1, -1, 0") == "Unstable"
    # K/(s(s+1)(s+2)): s³+3s²+2s+K is stable for K < 6, marginal at 6.
    assert _status(preset="marginally_stable", gain_K=5.5) == "Stable"
    assert _status(preset="marginally_stable", gain_K=6.0) == "Marginally Stable"
    assert _status(preset="marginally_stable", gain_K=6.5) == "Unstable"
    # 1/s²: CL s² + 1, poles ±j.
    assert _status(preset="custom", gain_K=1, custom_num="1", custom_den="1, 0, 0") == "Marginally Stable"


def test_margins_do_not_depend_on_the_plot_window():
    # BUG-278: ζ=0.1, K=10 crosses 0 dB at 16.6 rad/s; with Max Freq 10 rad/s
    # the window cut it off and the banner said PM ∞.
    base = dict(preset="second_order", gain_K=10, omega_0=5, zeta=0.1)
    _, ref = _info(**base, freq_min_exp=-2, freq_max_exp=3)
    for win in (dict(freq_max_exp=1), dict(freq_min_exp=0, freq_max_exp=1)):
        _, si = _info(**base, **win)
        assert abs(si["phase_margin_deg"] - ref["phase_margin_deg"]) < 0.05
        assert abs(si["gain_crossover_freq"] - ref["gain_crossover_freq"]) < 1e-3
        assert abs(si["cl_bandwidth"] - ref["cl_bandwidth"]) < 1e-2
        assert abs(si["cl_resonance_peak_db"] - ref["cl_resonance_peak_db"]) < 0.1
    # K/(s(s+1)(s+2)), K=3: ω_gc = 0.97 is below a 1 rad/s window
    _, si = _info(preset="marginally_stable", gain_K=3, freq_min_exp=0)
    assert abs(si["phase_margin_deg"] - 20.04) < 0.05


def test_phase_branch_when_the_window_starts_above_the_corners():
    # five poles below 1 rad/s: at ω = 1 the phase is ≈ −421°, not −61°
    den = np.poly([-0.5, -0.2, -0.1, -0.05, -0.02])
    s, _ = _info(preset="custom", gain_K=1, custom_num="1",
                 custom_den=", ".join(f"{c:.12g}" for c in den), freq_min_exp=0)
    expect = -sum(np.degrees(np.arctan(1.0 / a)) for a in (0.5, 0.2, 0.1, 0.05, 0.02))
    assert abs(s._phase_deg[0] - expect) < 1e-6


def test_pm_wrapped_and_dc_phase_crossover():
    # BUG-284 (shared core/freq_margins): PM in (−180°, 180°] like python-control
    # and MATLAB; L(0) < 0 puts a phase crossover at ω = 0.
    _, si = _info(preset="lead_lag", gain_K=5, zero_z=1, pole_p=10)   # 5(s+1)/(s+10)
    w = si["gain_crossover_freq"]
    raw = 180.0 + np.degrees(np.arctan(w) - np.arctan(w / 10))
    assert abs(si["phase_margin_deg"] - (raw - 360.0)) < 0.05            # −129.5°, not 230.5°
    _, si = _info(preset="custom", gain_K=2, custom_num="1", custom_den="1, -1")   # 2/(s−1)
    assert si["phase_crossover_freq"] == 0.0
    assert abs(si["gain_margin_db"] - (-20 * np.log10(2.0))) < 0.01
