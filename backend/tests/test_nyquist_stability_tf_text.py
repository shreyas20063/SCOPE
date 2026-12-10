"""The L(s) caption of nyquist_stability shows the parameters as set (BUG-286)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.nyquist_stability import NyquistStabilitySimulator


def _expr(**params):
    s = NyquistStabilitySimulator("nyquist_stability")
    s.initialize(params)
    return s._tf_expression


def test_parameters_are_not_rounded_and_no_literal_braces():
    assert _expr(preset="time_delay", gain_K=12.5, pole_a=1, delay_T=0.25) == \
        "L(s) = 12.5 · e^(−0.25s) / (s + 1)  [Padé order 3]"
    assert _expr(preset="stable_second_order", gain_K=1, omega_0=12.5, zeta=0.07) == \
        "L(s) = 156.25 / (s² + 1.75s + 156.25)"
    assert _expr(preset="conditionally_stable", gain_K=100).startswith("L(s) = 100(")


def test_custom_polynomial_signs():
    assert _expr(preset="custom", gain_K=1, custom_num="-1, 1", custom_den="1, -1, 0") == \
        "L(s) = (−s + 1) / (s² − s)"
