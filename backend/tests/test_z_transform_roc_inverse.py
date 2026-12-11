"""Inverse z-transform shown by z_transform_roc vs an lfilter oracle.

Oracle (independent of residuez): polynomial division in w = z⁻¹ splits off
the FIR part; the proper remainder is the impulse response of r(w)/a(w) for a
causal ROC, or — since x[−n] ↔ X(1/z) — the time-reversed impulse response of
the coefficient-reversed remainder for an anti-causal ROC.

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
    """Independent of residuez: divide b(w)/a(w) in w = z⁻¹ into an FIR
    quotient (k_i·δ[n − i] for any ROC) plus a proper remainder, inverted
    with lfilter (time-reversed for an anti-causal ROC)."""
    b = np.array([float(v) for v in num.split(",")])
    a = np.array([float(v) for v in den.split(",")])
    imp = np.zeros(N); imp[0] = 1.0
    q_desc, r_desc = np.polydiv(b[::-1], a[::-1])
    q, r = q_desc[::-1], r_desc[::-1]            # ascending powers of w
    out = {n: 0.0 for n in (range(N) if roc == "auto_causal" else range(-N + 1, N))}
    for i, qi in enumerate(q):
        out[i] = out.get(i, 0.0) + qi
    if len(a) > 1 and np.any(np.abs(r) > 1e-14):
        if roc == "auto_causal":
            for n_, v in enumerate(lfilter(r, a, imp)):
                out[n_] = out.get(n_, 0.0) + v
        else:
            La = len(a) - 1
            rr = np.pad(r, (0, La + 1 - len(r)))[::-1]
            g = lfilter(rr, a[::-1], imp)            # g[0] = 0: strictly left-sided
            for k_ in range(1, N):
                out[-k_] = out.get(-k_, 0.0) + g[k_]
    return out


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


@pytest.mark.parametrize("num,den,roc", [
    ("1, 2, 3", "1, -0.5", "auto_causal"),       # improper: k = [−16, −6]
    ("1, 2, 3", "1, -2", "auto_anticausal"),     # improper, left-sided pole
    ("2, 1", "1, 0.5", "auto_causal"),           # equal degree: k₀ term
    ("1, 2, 1", "1", "auto_causal"),             # no poles: pure FIR
])
def test_direct_term_of_improper_transforms_is_kept(num, den, roc):
    """BUG-227: residuez's direct term k was discarded: (1 + 2z⁻¹ + 3z⁻²)/
    (1 − 0.5z⁻¹) plotted 17, 8.5, 4.25, … instead of 1, 2.5, 4.25, …"""
    compare(num, den, roc)
