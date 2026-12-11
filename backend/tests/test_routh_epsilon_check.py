"""routh_hurwitz: the ε method is cross-checked against the roots (BUG-314).

When a zero first-column pivot comes from roots on the jω axis, replacing it
by ε can miscount: 1, 0, 7, −2, −21, −20, −27, −18 gives 3 sign changes, but
p(s) = (s − 2)(s + 1)²(s² + 1)(s² + 9) has 1 RHP root and 4 on the jω axis.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.routh_hurwitz import RouthHurwitzSimulator

MISCOUNT = "1, 0, 7, -2, -21, -20, -27, -18"


def _meta(coeffs):
    sim = RouthHurwitzSimulator("routh_hurwitz")
    sim.initialize({"preset": "custom", "poly_coeffs": coeffs})
    return sim.get_state()["metadata"]


def test_example_factorisation():
    p = np.polymul(np.polymul([1, -2], np.polymul([1, 1], [1, 1])),
                   np.polymul([1, 0, 1], [1, 0, 9]))
    assert np.allclose(p, [1, 0, 7, -2, -21, -20, -27, -18])


def test_epsilon_miscount_is_flagged_with_the_true_counts():
    rt = _meta(MISCOUNT)["routh_table"]
    assert any(f["type"] == "epsilon" for f in rt["flags"])
    assert rt["rhp_poles"] == 3                      # what the array says
    chk = rt["epsilon_check"]
    assert chk == {"array_rhp": 3, "rhp": 1, "jw": 4, "lhp": 2}


def test_epsilon_case_that_counts_correctly_is_not_flagged():
    # s^3 + 0 s^2 + 2 s + 1 (the sim's epsilon preset): 2 RHP roots, no jω roots
    rt = _meta("1, 0, 2, 1")["routh_table"]
    assert any(f["type"] == "epsilon" for f in rt["flags"])
    assert rt["rhp_poles"] == 2
    assert int(np.sum(np.roots([1, 0, 2, 1]).real > 0)) == 2
    assert rt["epsilon_check"] is None


def test_no_epsilon_no_check():
    rt = _meta("1, 6, 11, 6")["routh_table"]
    assert rt["epsilon_check"] is None
