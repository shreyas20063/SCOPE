"""BUG-253: e^{st} is an eigenfunction of a causal LTI system only for s in
the ROC Re(s) > max Re(pole) (and s not a pole). The sim called every
exponential an eigenfunction — e.g. e^{−t} through 1/(s − 1) with
"λ = −0.5", although ∫e^{τ}e^{−(t−τ)}dτ diverges — and the quiz key agreed."""
import pytest

from simulations.eigenfunction_tester import EigenfunctionTesterSimulator as E

CASES = [  # (system, signal, expected verdict)
    ("first_order", "exp_neg", True),          # pole −2, s = −1 in ROC
    ("first_order", "exp_jt", True),
    ("unstable", "exp_neg", False),            # ROC Re(s) > 1
    ("unstable", "exp_jt", False),
    ("unstable", "exp_pos", False),            # s = 1 is the pole
    ("integrator", "exp_neg", False),          # ROC Re(s) > 0
    ("integrator", "exp_jt", False),           # on the boundary
    ("integrator", "exp_pos", True),
    ("second_order_real", "exp_neg", False),   # s = −1 is a pole
    ("allpass", "exp_jt", True),
    ("second_order_complex", "cos_t", False),
]


@pytest.mark.parametrize("system,signal,expected", CASES)
def test_eigenfunction_verdict_respects_the_roc(system, signal, expected):
    sim = E("eigenfunction_tester")
    sim.initialize({"system_preset": system, "test_signal": signal})
    m = sim.get_state()["metadata"]
    assert m["is_eigenfunction"] is expected, (system, signal, m.get("outside_roc"), m.get("at_pole"))
    if not expected:
        assert m["eigenvalue"] is None


def test_quiz_answer_key_uses_the_same_condition():
    sim = E("eigenfunction_tester")
    sim.initialize({"mode": "quiz"})
    for _ in range(60):
        sim.handle_action("new_quiz", {})
        want = sim._is_eigenfunction(sim._quiz_signal)
        sim.parameters["test_signal"] = sim._quiz_signal
        assert sim._quiz_answer is want
        assert sim.get_state()["metadata"]["is_eigenfunction"] is want
