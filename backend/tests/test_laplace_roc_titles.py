"""BUG-245: the time-plot title must describe the plotted x(t). Each title
is evaluated at sample times and compared with the sim's own x(t)."""
import math
import re

import numpy as np
import pytest

from simulations.laplace_roc import LaplaceROCSimulator


def title_fn(title):
    body = title.split("=", 1)[1].rsplit("(", 1)[0]          # drop "(causal)"
    e = body.replace("u(-t)", "(t < 0)").replace("u(t)", "(t >= 0)")   # step functions first
    e = e.replace("·", "*").replace("^", "**")
    e = re.sub(r"\*\*\(([-\d.]+)t\)", r"**(\1*t)", e)          # e^(at) → e**(a*t)
    e = re.sub(r"\b(sin|cos)\(([-\d.]+)t\)", r"\1(\2*t)", e)   # sin(2t) → sin(2*t)
    e = re.sub(r"\)\s*\(", ")*(", e).replace(") e", ")*e").replace(")e", ")*e")
    return lambda t: eval(e, {"e": math.e, "sin": math.sin, "cos": math.cos, "t": t})


@pytest.mark.parametrize("params", [
    {"signal_family": "two_sided", "pole1_real": -1.0, "pole2_real": 1.0},
    {"signal_family": "two_sided", "pole1_real": 2.0, "pole2_real": -0.5},
    {"signal_family": "second_order", "pole1_real": -1.0, "pole1_imag": 2.0},
    {"signal_family": "second_order", "pole1_real": 0.5, "pole1_imag": 1.5, "roc_selection": "auto_anticausal"},
    {"signal_family": "second_order", "pole1_real": -1.0, "pole1_imag": 0.0},
    {"signal_family": "right_exponential", "pole1_real": -0.7},
])
def test_title_formula_equals_plotted_signal(params):
    s = LaplaceROCSimulator("laplace_roc")
    s.initialize({"time_range": 3.0, "num_points": 601, **params})
    f = title_fn(s._get_signal_title())
    for t, x in zip(s._t, s._x_t):
        if abs(t) > 1e-9 and abs(x) < 0.99 * s.MAX_SIGNAL_CLIP:
            assert abs(f(t) - x) < 1e-6 * max(1, abs(x)), (params, s._get_signal_title(), t, x, f(t))
