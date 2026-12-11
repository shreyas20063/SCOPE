"""BUG-175: the DC motor step response window covers the slowest pole's settling."""
import numpy as np
import pytest

from simulations.dc_motor import DCMotorSimulator


def make(**params):
    sim = DCMotorSimulator("dc_motor")
    sim.initialize(params)
    return sim


@pytest.mark.parametrize("model", ["first_order", "second_order"])
def test_default_window_is_unchanged(model):
    sim = make(model_type=model)
    assert sim._time[-1] == pytest.approx(5.0)


@pytest.mark.parametrize("params", [
    dict(model_type="first_order", alpha=0.5, beta=0.2, gamma=0.5),           # pole -0.05
    dict(model_type="first_order", alpha=0.1, beta=0.01, gamma=0.1),          # pole -1e-4
    dict(model_type="second_order", alpha=0.1, beta=1.0, gamma=0.1, p=30.0),  # poles -0.01, -29.99
])
def test_slow_loops_are_shown_settling(params):
    sim = make(**params)
    final = 1.0 / sim.parameters["beta"]
    y = sim._step_response
    # Within 1 % of the steady state 1/beta at the end of the window
    assert abs(y[-1] - final) <= 0.01 * final
    sigma = np.min(np.abs(np.real(sim._poles)))
    assert sim._time[-1] == pytest.approx(6.0 / sigma, rel=1e-9)
    plot = next(p for p in sim.get_plots() if p["id"] == "step_response")
    assert plot["layout"]["xaxis"]["range"][1] == pytest.approx(sim._time[-1])


def test_first_order_matches_closed_form():
    sim = make(model_type="first_order", alpha=0.5, beta=0.2, gamma=0.5)
    a = 0.5 * 0.2 * 0.5
    exact = (1 / 0.2) * (1 - np.exp(-a * sim._time))
    assert np.max(np.abs(sim._step_response - exact)) < 1e-6
