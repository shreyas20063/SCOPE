"""BUG-205: passive base excitation used a sigmoid step and a Gaussian impulse
centred at t = 0 while the simulation starts at t = 0, so half of each was
cut off: the step lost half its b*x' velocity kick (29 % error at b = 5) and
the impulse half its area (127-283 % error; the base also spiked to ~20 m).

Oracles (independent): scipy.signal step/impulse of Y/X = (b s + k)/(m s^2 +
b s + k), and energy conservation (KE + PE + dissipated is constant once the
base no longer moves).
"""
import numpy as np
import pytest
from scipy import signal

from simulations.mass_spring_system import MassSpringSimulator


def run(**p):
    sim = MassSpringSimulator("mass_spring_system")
    sim.initialize({"simulation_time": 10, "input_amplitude": 1.0, **p})
    return sim


@pytest.mark.parametrize("m,k,b", [(1, 10, 0.5), (1, 10, 5), (2, 50, 2), (0.5, 80, 0)])
@pytest.mark.parametrize("inp", ["step", "impulse"])
def test_passive_response_matches_the_transfer_function(m, k, b, inp):
    sim = run(mass=m, spring_constant=k, damping=b, input_type=inp)
    sys_ = signal.lti([b, k], [m, b, k])
    resp = signal.step if inp == "step" else signal.impulse
    _, y = resp(sys_, T=sim._time)
    assert np.max(np.abs(sim._y - y)) < 1e-3 * max(1.0, np.max(np.abs(y)))


@pytest.mark.parametrize("inp", ["step", "impulse"])
def test_energy_is_conserved_after_the_input(inp):
    sim = run(mass=1, spring_constant=10, damping=2, input_type=inp)
    total = sim._total_e[5:]
    assert np.ptp(total) < 2e-3 * np.max(total)


def test_impulse_does_not_rescale_the_response_plot():
    sim = run(input_type="impulse")
    resp = {p["id"]: p for p in sim.get_plots()}["response"]
    lo, hi = resp["layout"]["yaxis"]["range"]
    assert hi - lo < 5 * (np.max(np.abs(sim._y)) + 0.2)
