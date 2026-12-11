"""BUG-213/214: the step-by-step equations are what the student reads, so
each displayed expression is parsed and evaluated, not pattern-matched.

BUG-213: complex/negative poles printed as "1 - 0.5000 + 0.5000j z⁻¹" and
"1 - -0.6000 z⁻¹", and complex residues as "0.5000 - 0.5000j/(…)", which
by precedence are different expressions.
BUG-214: for a repeated pole step 3 said H(z) = z/(z - p)²; the system is
1/(1 - p z⁻¹)² = z²/(z - p)².
"""
import re

import numpy as np
import pytest
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor, implicit_multiplication_application, parse_expr,
    standard_transformations)

from simulations.cascade_parallel import CascadeParallelSimulator

Z, N = sp.symbols("z n")
Z0 = 1.7 + 0.45j
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
CASES = [(1.6, -0.63), (1.0, -0.5), (1.0, -0.25), (-1.2, -0.36),
         (-0.5, 0.3), (0.5, 0.0), (-1.0, -0.8)]


def parse(text):
    t = (text.replace("z⁻¹", "(1/z)").replace("·", "*").replace("²", "^2")
         .replace("ⁿ", "^n"))
    t = re.sub(r"(\d+\.\d+)j", r"(\1*I)", t)
    return parse_expr(t, local_dict={"z": Z, "n": N, "I": sp.I}, transformations=TR)


def value(expr, **subs):
    return complex(expr.subs({Z: subs.get("z", Z0), N: subs.get("n", 0)}).evalf())


def steps_for(a1, a2):
    sim = CascadeParallelSimulator("cascade_parallel")
    sim.initialize({"a1": a1, "a2": a2})
    return {s["step"]: s["equation"] for s in sim.get_state()["metadata"]["factoring_steps"]}


def h_true(a1, a2, count):
    h = np.zeros(count)
    for i in range(count):
        h[i] = (1.0 if i == 0 else 0.0) + (a1 * h[i - 1] if i >= 1 else 0.0) + (a2 * h[i - 2] if i >= 2 else 0.0)
    return h


@pytest.mark.parametrize("a1,a2", CASES)
def test_factored_polynomial_equals_characteristic_polynomial(a1, a2):
    rhs = steps_for(a1, a2)[1].split("=", 1)[1]
    target = Z0 ** 2 - a1 * Z0 - a2
    assert abs(value(parse(rhs)) - target) < 2e-3 * abs(target)


@pytest.mark.parametrize("a1,a2", CASES)
@pytest.mark.parametrize("step", [2, 3])
def test_every_displayed_transfer_function_equals_the_system(a1, a2, step):
    target = 1.0 / (1 - a1 / Z0 - a2 / Z0 ** 2)
    sides = steps_for(a1, a2)[step].split("=")[1:]   # "H(z) = A = B" → [A, B]
    for side in sides:
        assert abs(value(parse(side)) - target) < 2e-3 * abs(target), side


@pytest.mark.parametrize("a1,a2", CASES)
def test_displayed_modes_sum_to_impulse_response(a1, a2):
    text = steps_for(a1, a2)[4].split("=")[-1]
    expr = parse(text)
    h = h_true(a1, a2, 7)
    got = np.array([value(expr, n=k).real for k in range(7)])
    assert np.allclose(got, h, atol=2e-3 * max(1.0, np.max(np.abs(h))))
