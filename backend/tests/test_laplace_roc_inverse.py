"""laplace_roc x(t) vs scipy.signal.impulse (state-space, independent of
residue). Anti-causal ROC: x(−t) ↔ X(−s), a causal problem.

BUG-243: repeated poles were inverted as simple ones: 1/(s + 1)² plotted
e^(−t)u(t) instead of t·e^(−t)u(t).
"""
import numpy as np
import pytest
from scipy.signal import impulse

from simulations.laplace_roc import LaplaceROCSimulator


def shown(num, den, roc):
    s = LaplaceROCSimulator("laplace_roc")
    s.initialize({"signal_family": "custom_rational", "custom_num_coeffs": num,
                  "custom_den_coeffs": den, "roc_selection": roc,
                  "time_range": 4.0, "num_points": 801})
    return s._t, s._x_t


def mirror(c):
    c = np.asarray(c, float)
    n = len(c) - 1
    return c * np.array([(-1) ** (n - k) for k in range(n + 1)])


def oracle(num, den, roc, t):
    b = np.array([float(v) for v in num.split(",")])
    a = np.array([float(v) for v in den.split(",")])
    out = np.zeros_like(t)
    if roc == "auto_causal":
        tp = t[t >= 0]
        _, h = impulse((b, a), T=tp)
        out[t >= 0] = h
    else:
        tn = -t[t < 0]
        _, g = impulse((mirror(b), mirror(a)), T=tn)
        out[t < 0] = g
    return out


@pytest.mark.parametrize("den,roc", [
    ("1, 2, 1", "auto_causal"),          # double pole −1
    ("1, 2, 1", "auto_anticausal"),
    ("1, 3, 3, 1", "auto_causal"),       # triple pole −1
    ("1, 3, 2", "auto_causal"),          # simple poles −1, −2 (control)
    ("1, -3, 2", "auto_anticausal"),     # simple poles 1, 2 (control)
])
def test_time_signal_matches_impulse_oracle(den, roc):
    t, x = shown("1", den, roc)
    want = oracle("1", den, roc, t)
    # u(t) jump at t = 0; the sim clips |x| at MAX_SIGNAL_CLIP for display
    keep = (np.abs(t) > 1e-9) & (np.abs(want) < LaplaceROCSimulator.MAX_SIGNAL_CLIP)
    assert np.allclose(x[keep], want[keep], atol=1e-6), (den, roc)
