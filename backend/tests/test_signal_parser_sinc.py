"""BUG-173: sinc in user expressions is the normalized sinc sin(pi t)/(pi t)
(O&W §4.2), and shifted arguments keep their parentheses."""
import numpy as np
import pytest
from scipy.special import sici

from simulations.signal_parser import SignalParser
from simulations.convolution_simulator import ConvolutionSimulator


@pytest.fixture
def parser():
    return SignalParser()


def evaluate(parser, expr, t):
    return parser.create_function(expr, "t")(np.asarray(t, dtype=float))


def test_sinc_is_normalized(parser):
    t = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    expected = np.array([1.0, 2 / np.pi, 0.0, -2 / (3 * np.pi), 0.0])
    assert np.allclose(evaluate(parser, "sinc(t)", t), expected, atol=1e-12)


def test_shifted_sinc_keeps_its_parentheses(parser):
    # sinc(t-1) peaks at t = 1 and is zero at t = 0 and t = 2
    vals = evaluate(parser, "sinc(t-1)", [0.0, 1.0, 2.0])
    assert np.allclose(vals, [0.0, 1.0, 0.0], atol=1e-12)


def test_sinc_rect_preset_value_matches_si_integral():
    sim = ConvolutionSimulator("convolution_simulator")
    sim.initialize({"demo_preset_ct": "sinc_rect", "time_shift": 1.0})
    y1 = sim.get_state()["metadata"]["current_value"]
    # y(1) = integral_0^2 sinc(tau) dtau = Si(2 pi) / pi
    assert y1 == pytest.approx(sici(2 * np.pi)[0] / np.pi, abs=5e-3)
