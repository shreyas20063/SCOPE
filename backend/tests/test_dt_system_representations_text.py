"""dt_system_representations: the displayed H(R)/H(z) must evaluate to the
system defined by b/a (and the h[n] shown must be its impulse response)."""
import re

import numpy as np
import pytest
from scipy.signal import lfilter

from simulations.dt_system_representations import SystemRepresentationSimulator

PRESETS = ["first_difference", "accumulator", "moving_average_3",
           "leaky_integrator", "second_order", "two_tap_fir"]
W0 = 0.55 - 0.35j          # test value for R = z⁻¹
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


def to_python(expr, var):
    """Displayed polynomial → Python. Implicit products ("3R", "0.64R²") bind
    tighter than "/", as in ordinary notation, so "1/3R" means 1/(3R)."""
    e = expr.replace("−", "-").replace("·", "*")
    tok = "R" if var == "R" else "z⁻"
    e = re.sub(tok + r"([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: f"R**{m.group(1).translate(SUP)}", e)
    if var == "z":
        e = e.replace("z⁻¹", "R")
    return re.sub(r"(\d+(?:\.\d+)?)(R(?:\*\*\d+)?)", r"(\1*\2)", e)


def value(display, var):
    num, den = display.split("=", 1)[1], "1"
    if ") / (" in num:
        num, den = num.strip()[1:-1].split(") / (")
    return eval(to_python(num, var), {"R": W0}) / eval(to_python(den, var), {"R": W0})


@pytest.mark.parametrize("preset", PRESETS)
def test_displayed_system_functions_equal_the_system(preset):
    """BUG-239: "H(R) = 1/3 + 1/3R + 1/3R²" reads (by precedence) as
    1/3 + 1/(3R) + 1/(3R²) — not the moving average."""
    s = SystemRepresentationSimulator("dt_system_representations")
    s.initialize({"preset": preset})
    m = s.get_state()["metadata"]
    b, a = np.array(m["b_coeffs"]), np.array(m["a_coeffs"])
    true = np.polyval(b[::-1], W0) / np.polyval(a[::-1], W0)
    for key, var in (("h_r", "R"), ("h_z", "z")):
        got = value(m[key]["display"], var)
        assert abs(got - true) < 1e-9 * max(1, abs(true)), (preset, m[key]["display"])
    imp = np.zeros(len(m["impulse_response"]["h"])); imp[0] = 1.0
    assert np.allclose(m["impulse_response"]["h"], lfilter(b, a, imp))
