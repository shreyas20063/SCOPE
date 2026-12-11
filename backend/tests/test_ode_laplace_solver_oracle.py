"""ode_laplace_solver y(t) vs an independent oracle: Y(s) = [B·X + IC terms]/A
with the IC terms built from the derivative property, inverted by
scipy.signal.impulse (state space). 7 presets × 4 inputs × zero/non-zero ICs.
QA 2026-12: no bug found — kept as a regression guard."""
import numpy as np
import pytest
from scipy.signal import impulse

from simulations.ode_laplace_solver import ODELaplaceSolverSimulator as S


def oracle(a, b, sig, alpha, omega, ics, t):
    a = np.array(a, float); b = np.array(b, float); n = len(a) - 1
    xn, xd = {"delta": ([1.], [1.]), "step": ([1.], [1., 0.]),
              "exp": ([1.], [1., alpha]), "cosine": ([1., 0.], [1., 0., omega**2])}[sig]
    # derivative property: L{y^(k)} = s^k Y − Σ_{j<k} s^(k−1−j) y^(j)(0⁻)
    ic_poly = np.zeros(1)
    for idx, ak in enumerate(a):
        k = n - idx                                   # a is descending
        for j in range(k):
            term = np.zeros(k - j); term[0] = 1.0     # s^(k-1-j)
            ic_poly = np.polyadd(ic_poly, ak * ics[j] * term)
    num = np.polyadd(np.polymul(b, xn), np.polymul(ic_poly, xd))
    den = np.polymul(a, xd)
    num = np.trim_zeros(num, 'f') if np.any(num) else np.array([0.0])
    if len(num) >= len(den):
        return None                                   # improper: δ content
    tp = t[t > 0]
    _, y = impulse((num, den), T=np.concatenate([[0.0], tp]))
    out = np.full_like(t, np.nan); out[t > 0] = y[1:]
    return out


PRESETS = ["first_order_impulse", "second_order_impulse", "second_order_step", "underdamped",
           "repeated_poles", "third_order", "exponential_input"]


@pytest.mark.parametrize("preset", PRESETS)
@pytest.mark.parametrize("sig", ["delta", "step", "exp", "cosine"])
@pytest.mark.parametrize("ics", [[0.0, 0.0, 0.0], [1.0, -0.5, 0.3]])
def test_solution_matches_independent_oracle(preset, sig, ics):
    s = S("o"); s.initialize({"preset": preset})
    s.update_parameter("input_signal", sig)
    for name, v in zip(("ic_y0", "ic_y1", "ic_y2"), ics):
        s.update_parameter(name, v)
    s.get_state()
    t, y = s._t, s._y_raw
    want = oracle(s._output_poly, s._input_poly, sig, float(s.parameters.get("alpha", 1)),
                  float(s.parameters.get("omega", 2)), ics + [0.0, 0.0], t)
    assert want is not None
    m = (t > 1e-6) & np.isfinite(want)
    assert np.allclose(y[m], want[m], atol=1e-9)
