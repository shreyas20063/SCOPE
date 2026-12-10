"""BUG-208: a fractional exponent was truncated by int(): R^1.5 was accepted
as R (h[n] = {0, 1}) with no error, while R^-1 was correctly rejected."""
import numpy as np
import pytest

from simulations.operator_algebra import parse_expression


@pytest.mark.parametrize("expr", ["R^1.5", "(1-R)^0.5", "R^2.25", "R^-1"])
def test_non_integer_or_negative_exponents_are_rejected(expr):
    with pytest.raises(ValueError, match="non-negative integer"):
        parse_expression(expr)


@pytest.mark.parametrize("expr,coeffs", [("R^2.0", [0, 0, 1]), ("(1-R)^3", [1, -3, 3, -1]), ("(1+R)^0", [1])])
def test_integer_exponents_still_work(expr, coeffs):
    assert np.allclose(parse_expression(expr), coeffs)
