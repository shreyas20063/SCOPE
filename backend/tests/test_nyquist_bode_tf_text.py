"""The H(s) caption of nyquist_bode_comparison shows the parameters as set (BUG-276)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.nyquist_bode_comparison import NyquistBodeComparisonSimulator


def _expr(**params):
    s = NyquistBodeComparisonSimulator("nyquist_bode_comparison")
    s.initialize(params)
    return s._format_tf_expression()


def test_parameters_are_not_rounded_to_two_figures():
    assert _expr(preset="lead_lag", gain_K=2.5, zero_z=1, pole_p=12.5) == "H(s) = 2.5(s + 1) / (s + 12.5)"
    assert _expr(preset="second_order", gain_K=1, omega_0=12.5, zeta=0.07) == "H(s) = 156.25 / (s² + 1.75s + 156.25)"
    assert _expr(preset="two_real_poles", gain_K=37.5, pole_a=0.1, pole_b=12.5) == "H(s) = 37.5 / ((s + 0.1)(s + 12.5))"


def test_custom_polynomial_signs():
    assert _expr(preset="custom", gain_K=2, custom_num="-1, 1", custom_den="1, -1, 0") == "H(s) = (−2s + 2) / (s² − s)"
    assert _expr(preset="custom", gain_K=1, custom_num="0.5", custom_den="1, 0.2, 0, -3") == "H(s) = (0.5) / (s³ + 0.2s² − 3)"
    assert "+ -" not in _expr(preset="custom", gain_K=1, custom_num="1", custom_den="-1, 2, -1")
