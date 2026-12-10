"""BUG-198: Parse TF accepted what it did not understand and drew the wrong system.

- products were wrong: 1/((s+1)(s+2)) became 1/(2s);
- 'abc' and '2*x+1' parsed as 1, a trailing '+' turned 1/(s+2) into 1/s,
  '(s+1' was accepted;
- improper / non-causal input (s^2/(s+1), z^2/(z-0.5)) was drawn as a
  different, proper system (s^2/(s^2+s+1)) with no warning.

Oracle: numpy polynomial algebra on the factors; the built diagram's own
transfer function (to_hub_data, high-power-first) must equal it.
"""
import numpy as np
import pytest

from simulations.block_diagram_builder import BlockDiagramSimulator


def built(expr):
    sim = BlockDiagramSimulator("block_diagram_builder")
    sim.initialize({})
    sim.handle_action("parse_tf", {"tf_string": expr})
    return sim


def same_tf(tf, num, den):
    """Compare rational functions at sample points (scale-free)."""
    pts = [0.3 + 0.7j, -1.7 + 0.2j, 2.1 - 1.3j]
    got = [np.polyval(tf["num"], p) / np.polyval(tf["den"], p) for p in pts]
    want = [np.polyval(num, p) / np.polyval(den, p) for p in pts]
    return np.allclose(got, want, rtol=1e-9)


@pytest.mark.parametrize("expr,num,den,var", [
    ("1/((s+1)(s+2))", [1], np.polymul([1, 1], [1, 2]), "s"),
    ("1/((s+1)*(s+2))", [1], np.polymul([1, 1], [1, 2]), "s"),
    ("(s+3)/((s+1)^2 (s+4))", [1, 3], np.polymul(np.polymul([1, 1], [1, 1]), [1, 4]), "s"),
    ("10/(s(s+5))", [10], [1, 5, 0], "s"),
    ("2/(s^2+3s+2)", [2], [1, 3, 2], "s"),
    ("A/(1+2A)", [1], [1, 2], "s"),
    ("(z+1)/((z-0.5)(z+0.25))", [1, 1], np.polymul([1, -0.5], [1, 0.25]), "z"),
    ("1/(1 - 0.5 z^-1)", [1, 0], [1, -0.5], "z"),
    ("(1-R)/(1-0.5R)", [1, -1], [1, -0.5], "z"),
])
def test_valid_expressions_build_the_stated_system(expr, num, den, var):
    sim = built(expr)
    assert sim._error is None
    tf = sim.to_hub_data()["tf"]
    assert tf["variable"] == var
    assert same_tf(tf, num, den)


@pytest.mark.parametrize("expr,fragment", [
    ("abc", "Unexpected symbol"),
    ("2*x+1", "Unexpected symbol"),
    ("1/(s+2)+", "Could not parse"),
    ("(s+1", "Unbalanced"),
    ("s + z", "Unexpected symbol"),
    ("2^10^10", "Chained"),
    ("(s+1)^0.5", "integers"),
    ("1/0", "zero"),
    ("__import__('os').getcwd()", "Unexpected symbol"),
    ("s^2/(s+1)", "Improper"),
    ("z^2/(z-0.5)", "Non-causal"),
])
def test_invalid_expressions_are_rejected_and_the_diagram_is_kept(expr, fragment):
    sim = built("1/(s+2)")
    before = sim.to_hub_data()["tf"]
    sim.handle_action("parse_tf", {"tf_string": expr})
    assert sim._error is not None and fragment in sim._error
    assert sim.to_hub_data()["tf"] == before


def test_parse_ratio_returns_positive_powers_of_z_for_either_notation():
    """Custom-TF blocks share the parser; z^-1 and z forms must agree."""
    sim = BlockDiagramSimulator("block_diagram_builder")
    sim.initialize({})
    a = sim._parse_ratio("1/(1 - 0.5 z^-1)", "z")
    b = sim._parse_ratio("z/(z-0.5)", "z")
    ev = lambda nd, p: np.polyval(nd[0][::-1], p) / np.polyval(nd[1][::-1], p)
    assert ev(a, 2.0) == pytest.approx(ev(b, 2.0)) == pytest.approx(2.0 / 1.5)
    with pytest.raises(ValueError):
        sim._parse_ratio("abc", "z")
