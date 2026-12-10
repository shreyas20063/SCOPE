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
