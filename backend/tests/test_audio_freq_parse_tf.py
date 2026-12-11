"""BUG-259: audio_freq_response's H(s) box used a copied hand parser that
mis-read valid input (3(s+2)/(s+4) → s/(s+4), 1/(s(s+1)) → 1/s,
(s+1)^2 → s) and accepted malformed input. Driven through the parse_tf
action, as the Apply button does."""
import numpy as np
import pytest

from simulations.audio_freq_response import AudioFreqResponseSimulator


def _apply(expr):
    sim = AudioFreqResponseSimulator("audio_freq_response")
    sim.initialize()
    before = (list(sim._poles), list(sim._zeros))
    sim.handle_action("parse_tf", {"tf_string": expr})
    return sim, before


def _sorted(roots):
    return sorted((round(complex(r).real, 6), round(complex(r).imag, 6)) for r in roots)


@pytest.mark.parametrize("expr,zeros,poles,K", [
    ("3(s+2)/(s+4)", [-2], [-4], 3.0),
    ("1/(s(s+1))", [], [0, -1], 1.0),
    ("(s^2+1)/(s+1)^2", [1j, -1j], [-1, -1], 1.0),
    ("100/(s^2+20s+100)", [], [-10, -10], 100.0),
    ("2s/(s^2+2s+5)", [0], [-1 + 2j, -1 - 2j], 2.0),
])
def test_valid_expressions_give_the_right_system(expr, zeros, poles, K):
    sim, _ = _apply(expr)
    assert not getattr(sim, "_error", None), sim._error
    assert _sorted(sim._zeros) == _sorted(zeros)
    assert np.allclose([complex(p) for p in sorted(sim._poles, key=lambda c: (c.real, c.imag))],
                       sorted([complex(p) for p in poles], key=lambda c: (c.real, c.imag)), atol=1e-6)
    assert sim.parameters["gain_K"] == pytest.approx(K)


@pytest.mark.parametrize("bad", ["s^", "(s+1", "s^2.5", "abc", "s/0", "1/(s-)"])
def test_malformed_expressions_are_rejected(bad):
    sim, before = _apply(bad)
    assert sim._error
    assert (list(sim._poles), list(sim._zeros)) == before
