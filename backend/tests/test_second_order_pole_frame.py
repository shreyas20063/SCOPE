"""BUG-196: the pole-zero map used a fixed [-600, 50] x [-120, 120] frame, so
at the default omega_0 = 10 both poles (|p| = 10) merged into one blob against
the j-omega axis and the omega_0 circle was invisible. The frame now scales
with omega_0: the circle and every pole are inside, with the poles' spread a
sizeable fraction of the frame."""
import numpy as np
import pytest

from simulations.second_order_system import SecondOrderSystemSimulator


def frame(w0, q_slider):
    sim = SecondOrderSystemSimulator("second_order_system")
    sim.initialize({"omega_0": w0, "Q_slider": q_slider})
    pz = {p["id"]: p for p in sim.get_plots()}["pole_zero"]
    return sim, pz["layout"]["xaxis"]["range"], pz["layout"]["yaxis"]["range"]


@pytest.mark.parametrize("w0", [1, 10, 100])
@pytest.mark.parametrize("q_slider", [0, 35, 50, 100])
def test_poles_and_circle_fit_and_are_legible(w0, q_slider):
    sim, (x0, x1), (y0, y1) = frame(w0, q_slider)
    poles = np.asarray(sim._poles, dtype=complex)
    assert x0 < poles.real.min() and poles.real.max() < 0 < x1
    assert y0 < -abs(poles.imag).max() and abs(poles.imag).max() < y1
    assert y1 >= w0 and -y0 >= w0                     # the omega_0 circle fits vertically
    if sim._zeta < 0.8:
        # a clearly underdamped pair spans a visible part of the frame (was
        # 17 / 240 at the defaults). Near critical damping the pair genuinely
        # meets on the real axis.
        assert 2 * abs(poles[0].imag) / (y1 - y0) > 0.3


def test_frame_is_steady_while_q_changes_underdamped():
    ranges = {tuple(frame(10, s)[2]) for s in (50, 75, 100)}
    assert len(ranges) == 1
