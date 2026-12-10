"""BUG-224: every library signal's plotted poles/zeros must be the roots of
its own X(z). [1, 2, 1] showed the double zero at −1 but not the double pole
at 0 that X(z) = (z + 1)²/z² has (and that makes its ROC z ≠ 0).

The rational forms below are written independently of the simulator."""
import numpy as np
import pytest

from simulations.z_transform_properties import ZTransformPropertiesSimulator

A, W = 0.3, 0.8


def rational(key):
    c = np.cos(W)
    return {
        "impulse": ([1.0], [1.0]),
        "unit_step": ([1.0, 0.0], [1.0, -1.0]),
        "geometric": ([1.0, 0.0], [1.0, -A]),
        "ramp_geometric": ([A, 0.0], [1.0, -2 * A, A * A]),
        "cosine": ([1.0, -c, 0.0], [1.0, -2 * c, 1.0]),
        "finite_121": ([1.0, 2.0, 1.0], [1.0, 0.0, 0.0]),
    }[key]


def as_sorted(points):
    return sorted((round(r, 6), round(i, 6)) for r, i in points)


def roots(coeffs):
    return as_sorted((z.real, z.imag) for z in np.roots(coeffs)) if len(coeffs) > 1 else []


@pytest.mark.parametrize("key", ["impulse", "unit_step", "geometric", "ramp_geometric", "cosine", "finite_121"])
def test_plotted_poles_and_zeros_are_roots_of_the_transform(key):
    sim = ZTransformPropertiesSimulator("z_transform_properties")
    sim.initialize({"signal_1": key, "signal_1_a": A, "signal_1_omega0": W})
    pz = sim._get_poles_zeros(key, 1)
    num, den = rational(key)
    assert as_sorted(pz["zeros"]) == roots(num), key
    assert as_sorted(pz["poles"]) == roots(den), key
