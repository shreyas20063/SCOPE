"""Inverse z-transform shown by z_transform_roc vs an lfilter oracle.

Causal ROC:      x[n] = impulse response of b(z⁻¹)/a(z⁻¹).
Anti-causal ROC: x[−n] ↔ X(1/z), so reversing both coefficient arrays gives a
                 causal problem whose impulse response is x[0], x[−1], x[−2], …

BUG-226: repeated poles were inverted as simple poles: 1/(1 − 0.5z⁻¹)² gave
0.5ⁿ instead of (n + 1)·0.5ⁿ.
"""
import numpy as np
import pytest
from scipy.signal import lfilter

from simulations.z_transform_roc import ZTransformROCSimulator

N = 30


def shown(num, den, roc):
    sim = ZTransformROCSimulator("z_transform_roc")
    sim.initialize({"signal_family": "custom_rational", "custom_num_coeffs": num,
                    "custom_den_coeffs": den, "roc_selection": roc, "num_samples": N})
    return dict(zip(sim._n_full.astype(int).tolist(), sim._x_full.tolist()))


def oracle(num, den, roc):
    b = np.array([float(v) for v in num.split(",")])
    a = np.array([float(v) for v in den.split(",")])
    imp = np.zeros(N); imp[0] = 1.0
    if roc == "auto_causal":
        return dict(enumerate(lfilter(b, a, imp)))
    L = max(len(a), len(b))
    br = np.pad(b, (0, L - len(b)))[::-1]
    ar = np.pad(a, (0, L - len(a)))[::-1]
    g = lfilter(br, ar, imp)
    return {-k: g[k] for k in range(N)}


def compare(num, den, roc):
    got, want = shown(num, den, roc), oracle(num, den, roc)
    for n, v in want.items():
        if abs(v) >= 100:          # the sim clips |x| at 100 for display
            continue
        assert abs(got.get(n, 0.0) - v) < 1e-6 * max(1.0, abs(v)), (num, den, roc, n, got.get(n), v)


@pytest.mark.parametrize("den,roc", [
    ("1, -1.0, 0.25", "auto_causal"),            # double pole 0.5
    ("1, -2.5, 1.5625", "auto_anticausal"),      # double pole 1.25
    ("1, -1.5, 0.75, -0.125", "auto_causal"),    # triple pole 0.5
    ("1, -0.2, -0.24", "auto_causal"),           # simple poles 0.6, −0.4 (control)
    ("1, -2.5, 1.0", "auto_anticausal"),         # simple poles 2, 0.5 → ROC |z| < 0.5
])
def test_repeated_and_simple_poles_invert_correctly(den, roc):
    compare("1", den, roc)
