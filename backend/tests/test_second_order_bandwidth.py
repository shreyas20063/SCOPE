"""BUG-194: the card labelled "3dB Bandwidth" showed omega_0 / Q, the
half-power width of a resonant peak. For this low-pass
H(s) = w0^2 / (s^2 + (w0/Q) s + w0^2) the -3 dB bandwidth is where
|H(jw)| = 1/sqrt(2) of the DC gain: 12.7 rad/s at Q = 1 (shown 10) and
2.07 rad/s at Q = 0.2 (shown 50, 24x off).

Oracle: root-find |H(jw)| = 1/sqrt(2) directly on the transfer function.
"""
import numpy as np
import pytest
from scipy.optimize import brentq

from simulations.second_order_system import SecondOrderSystemSimulator


def half_power_frequency(w0, q):
    mag = lambda w: abs(w0**2 / ((1j * w) ** 2 + (w0 / q) * 1j * w + w0**2))
    return brentq(lambda w: mag(w) - 1 / np.sqrt(2), 1e-6 * w0, 100 * w0)


@pytest.mark.parametrize("w0,q_slider", [(10, 50), (10, 15), (10, 75), (10, 0), (10, 100), (1, 35), (100, 95)])
def test_minus_3db_bandwidth_is_the_half_power_frequency(w0, q_slider):
    sim = SecondOrderSystemSimulator("second_order_system")
    sim.initialize({"omega_0": w0, "Q_slider": q_slider})
    q = sim._slider_to_Q(q_slider)
    info = sim.get_state()["metadata"]["system_info"]
    expected = half_power_frequency(w0, q)
    assert sim._bandwidth_3db == pytest.approx(expected, rel=1e-9)
    assert info["bandwidth_3db"] == pytest.approx(expected, abs=0.006)
    # the benchmarked quantity is unchanged: omega_0 / Q
    assert info["bandwidth"] == pytest.approx(round(w0 / q, 2))
    assert info["resonance_width"] == info["bandwidth"]


def test_bode_marks_the_minus_3db_point_on_the_curve():
    sim = SecondOrderSystemSimulator("second_order_system")
    sim.initialize({})
    mag = {p["id"]: p for p in sim.get_plots()}["bode_magnitude"]
    marker = next(t for t in mag["data"] if t["name"].startswith("−3 dB bandwidth"))
    curve = mag["data"][0]
    assert "Magnitude" in curve["name"]           # benchmark extraction target stays first
    y_on_curve = np.interp(np.log10(marker["x"][0]), np.log10(curve["x"]), curve["y"])
    assert y_on_curve == pytest.approx(-3.0103, abs=0.01)
