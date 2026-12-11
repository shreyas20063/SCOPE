"""BUG-195: the critically damped branch (Q = 0.5, zeta = 1) placed the double
pole at -omega_0 / 2; (s + omega_0)^2 puts it at -omega_0. Unreachable from
the integer slider (slider 35 gives Q = 0.5012), so it is exercised directly.

Oracle for every branch: numpy roots of s^2 + (omega_0/Q) s + omega_0^2.
"""
import numpy as np
import pytest

from simulations.second_order_system import SecondOrderSystemSimulator


def analysed(w0, q):
    sim = SecondOrderSystemSimulator("second_order_system")
    sim.initialize({})
    sim._analyze_system(w0, q)
    return sim


@pytest.mark.parametrize("w0,q", [(10, 0.5), (1, 0.5), (100, 0.5), (10, 0.1), (10, 0.3),
                                  (10, 0.5012), (10, 1 / np.sqrt(2)), (10, 1.0), (37, 9.5)])
def test_poles_are_the_roots_of_the_denominator(w0, q):
    expected = np.sort_complex(np.roots([1.0, w0 / q, w0 ** 2]).astype(complex))
    got = np.sort_complex(np.asarray(analysed(w0, q)._poles, dtype=complex))
    assert np.allclose(got, expected, rtol=1e-6, atol=1e-3)


def test_critical_damping_is_classified_and_has_no_resonance():
    sim = analysed(10, 0.5)
    assert sim._damping_type.startswith("Critically")
    assert sim._resonant_freq is None and sim._peak_db is None


def test_no_resonance_just_below_one_over_root_two():
    sim = analysed(10, 0.70710)
    assert sim._resonant_freq is None
    sim = analysed(10, 0.70712)
    assert sim._resonant_freq is not None and np.isfinite(sim._resonant_freq)
