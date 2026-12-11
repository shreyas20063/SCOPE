"""Regression tests for nyquist_bode_comparison fixed presets (BUG-099).

The marginally_stable and high_gm_low_pm presets show no pole/zero sliders in
the catalog (fixed textbook systems, only gain K is live), but the backend read
the INVISIBLE sliders' defaults: marginally_stable built K/(s(s+2)(s+5))
(marginal at K=70) instead of the labeled K/(s(s+1)(s+2)) (marginal at K=6),
and high_gm_low_pm's zero read zero_z=1.0, cancelling the pole at s=-1 and
collapsing the system order. Both now hardcode the labeled constants.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.nyquist_bode_comparison import NyquistBodeComparisonSimulator


def _sim(preset, K):
    s = NyquistBodeComparisonSimulator("nyquist_bode_comparison")
    s.initialize({"preset": preset, "gain_K": K})
    return s


def test_marginally_stable_matches_label():
    s = _sim("marginally_stable", 1.0)
    assert np.allclose(s._den_coeffs, [1.0, 3.0, 2.0, 0.0])   # s(s+1)(s+2)
    assert "s(s + 1)(s + 2)" in s._format_tf_expression()


def test_marginally_stable_is_marginal_at_K6():
    # CL char poly s^3+3s^2+2s+K: stable K<6, jw-axis poles at K=6, unstable K>6
    for K, expect in ((5.9, "stable"), (6.0, "marginal"), (6.5, "unstable")):
        cl = np.roots([1.0, 3.0, 2.0, K])
        mx = max(cl.real)
        got = "unstable" if mx > 1e-9 else ("marginal" if mx > -1e-9 else "stable")
        assert got == expect
    # and the sim builds exactly this char poly (den + K folded into num)
    s = _sim("marginally_stable", 6.0)
    char = np.polyadd(s._den_coeffs, s._num_coeffs)
    assert np.allclose(char, [1.0, 3.0, 2.0, 6.0])


def test_high_gm_low_pm_matches_label():
    s = _sim("high_gm_low_pm", 1.0)
    assert np.allclose(s._num_coeffs, [1.0])
    assert np.allclose(s._den_coeffs, [0.25, 5.05, 1.0, 0.0])   # s(5s+1)(0.05s+1)
    assert "s(5s + 1)(0.05s + 1)" in s._format_tf_expression()


def test_high_gm_low_pm_shows_a_high_gm_with_a_low_pm():
    # BUG-313: the old K(s+0.5)/((s+1)(s+5)(s+10)) never reached 0 dB on the
    # K slider (PM infinite). By hand for K/(s(T1 s+1)(T2 s+1)), T1 = 5,
    # T2 = 0.05: w_pc = 1/sqrt(T1 T2) = 2, K_crit = (T1+T2)/(T1 T2) = 20.2,
    # GM = 20 log10(20.2/K); w_gc solves w^2 (25 w^2 + 1)(0.0025 w^2 + 1) = K^2.
    for K in (1.0, 2.0, 5.0):
        info = _sim("high_gm_low_pm", K)._stability_info
        x = np.roots([0.0625, 25.0025, 1.0, -K * K])            # cubic in x = w^2
        w = float(np.sqrt(max(r.real for r in x if abs(r.imag) < 1e-12 and r.real > 0)))
        pm = 90.0 - np.degrees(np.arctan(5 * w) + np.arctan(0.05 * w))
        assert info["is_stable"]
        assert abs(info["gain_margin_db"] - 20 * np.log10(20.2 / K)) < 0.02
        assert abs(info["phase_margin_deg"] - pm) < 0.02
        assert abs(info["phase_crossover_freq"] - 2.0) < 1e-3
    info = _sim("high_gm_low_pm", 1.0)._stability_info
    assert info["gain_margin_db"] > 20 and info["phase_margin_deg"] < 30


def test_high_gm_low_pm_is_offered_in_the_catalog():
    from simulations.catalog import SIMULATION_CATALOG
    entry = next(e for e in SIMULATION_CATALOG if e["id"] == "nyquist_bode_comparison")
    preset = next(c for c in entry["controls"] if c["name"] == "preset")
    assert "high_gm_low_pm" in [o["value"] for o in preset["options"]]


def test_fixed_presets_ignore_invisible_sliders():
    # The catalog hides pole_a/pole_b/zero_z for these presets; moving them
    # (e.g. via a stale URL param) must not change the system.
    a = _sim("marginally_stable", 2.0)
    b = NyquistBodeComparisonSimulator("nyquist_bode_comparison")
    b.initialize({"preset": "marginally_stable", "gain_K": 2.0,
                  "pole_a": 7.0, "pole_b": 9.0, "zero_z": 3.0})
    assert np.allclose(a._den_coeffs, b._den_coeffs)
    assert np.allclose(a._num_coeffs, b._num_coeffs)
