"""BUG-178: the feedback-amplifier step plot shows both loops rising."""
import numpy as np
import pytest

from simulations.feedback_system_analysis import FeedbackAmplifierSimulator as Sim


def step_plot(sim):
    return next(p for p in sim.get_plots() if p["id"] == "step_response")


@pytest.mark.parametrize("beta", [0.0, 0.0041, 0.01])
def test_both_rises_inside_the_time_axis(beta):
    sim = Sim("feedback_system_analysis")
    sim.initialize({"beta": beta})
    K0, alpha = sim.parameters["K0"], sim.parameters["alpha"]
    tau_ol, tau_cl = 1 / alpha, 1 / (alpha * (1 + beta * K0))
    plot = step_plot(sim)
    lo, hi = (10 ** v for v in plot["layout"]["xaxis"]["range"])
    assert plot["layout"]["xaxis"]["type"] == "log"
    for tau in (tau_ol, tau_cl):
        assert lo < 0.1 * tau and 5 * tau < hi
    ol, cl = plot["data"][0], plot["data"][1]
    assert cl["yaxis"] == "y2"
    # Each loop fills its own axis: the final value sits near the top
    assert max(ol["y"]) == pytest.approx(K0, rel=1e-3)
    assert max(cl["y"]) == pytest.approx(K0 / (1 + beta * K0), rel=1e-3)
    assert plot["layout"]["yaxis"]["range"][1] == pytest.approx(1.1 * max(ol["y"]))
    assert plot["layout"]["yaxis2"]["range"][1] == pytest.approx(1.1 * max(cl["y"]))


def test_closed_loop_samples_match_first_order_closed_form():
    sim = Sim("feedback_system_analysis")
    sim.initialize({})
    t = np.array(sim._time)
    K0, a, b = sim.parameters["K0"], sim.parameters["alpha"], sim.parameters["beta"]
    expected = K0 / (1 + b * K0) * (1 - np.exp(-a * (1 + b * K0) * t))
    assert np.allclose(sim._cl_step_response, expected, rtol=1e-12, atol=1e-9)
