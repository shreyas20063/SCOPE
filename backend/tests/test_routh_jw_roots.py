"""Routh verdicts with roots on the jω axis (BUG-280).

A zero constant term (root at s = 0) left the last row 0 and uninspected,
so s³ + 2s² + s read "all poles in LHP → Stable"; repeated jω pairs such as
(s²+1)² — which grow like t·sin t — read "marginally stable".
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from core.routh_hurwitz import compute_routh_array


def _verdict(p):
    r = compute_routh_array(np.array(p, float))
    return "unstable" if not r["stable"] else ("marginal" if r["marginal"] else "stable")


def _truth(p):
    """Verdict from the roots: any Re > 0 or a repeated jω root → unstable."""
    roots = np.roots(p)
    if np.any(roots.real > 1e-6):
        return "unstable"
    jw = roots[np.abs(roots.real) <= 1e-6]
    for i, a in enumerate(jw):
        if np.any(np.abs(np.delete(jw, i) - a) < 1e-4):
            return "unstable"
    return "marginal" if len(jw) else "stable"


CASES = {
    "s³+2s²+s":        [1, 2, 1, 0],      # s(s+1)²: simple root at 0
    "s(s²+1)":         [1, 0, 1, 0],
    "s²(s+1)":         [1, 1, 0, 0],      # double root at 0
    "s(s−1)(s+2)":     [1, 1, -2, 0],
    "(s²+1)²":         [1, 0, 2, 0, 1],
    "(s+2)(s²+1)²":    [1, 2, 2, 4, 1, 2],
    "s³+s²+s+1":       [1, 1, 1, 1],      # (s+1)(s²+1): simple pair
    "s³+6s²+11s+6":    [1, 6, 11, 6],
    "s⁴−1":            [1, 0, 0, 0, -1],
}


def test_verdicts_match_the_roots():
    for name, p in CASES.items():
        assert _verdict(p) == _truth(p), name


def test_origin_root_is_factored_out():
    r = compute_routh_array(np.array([1, 2, 1, 0], float))
    assert r["origin_roots"] == 1
    assert r["rows"] == [[1.0, 1.0], [2.0, 0.0], [1.0, 0.0]]     # array of s² + 2s + 1
    assert any(f["type"] == "origin" for f in r["flags"])
    r = compute_routh_array(np.array([1, 1, -2, 0], float))      # s(s−1)(s+2)
    assert r["rhp_poles"] == 1


def test_integer_polynomials_with_repeated_jw_pairs():
    rng = np.random.default_rng(7)
    for _ in range(300):
        w = int(rng.choice([1, 2, 3]))
        roots = [1j * w, -1j * w] * 2 + [float(rng.choice([-1, -2, -3, -4]))]
        p = np.round(np.real(np.poly(roots)))
        assert _verdict(p) == "unstable", p.tolist()
