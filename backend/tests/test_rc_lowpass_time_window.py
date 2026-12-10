"""Oracle tests for the RC lowpass time-domain response (BUG-168).

The time plot spans 5 input periods, and the output is the exact sampled
solution of dv/dt = (u - v)/RC for input linear between samples.
"""
import numpy as np
import pytest

from simulations.rc_lowpass_filter import RCLowpassSimulator


def make(**params):
    sim = RCLowpassSimulator("rc_lowpass_filter")
    sim.initialize(params)
    return sim


@pytest.mark.parametrize("f_hz", [1, 10, 19, 100, 300])
def test_window_spans_five_periods(f_hz):
    sim = make(frequency=f_hz)
    t = sim._time
    assert t[0] == 0.0
    assert t[-1] == pytest.approx(5.0 / f_hz, rel=1e-12)
    plot = next(p for p in sim.get_plots() if p["data"][0]["name"].startswith("Input"))
    assert plot["layout"]["xaxis"]["range"] == pytest.approx([0.0, 5000.0 / f_hz])


def test_default_window_unchanged_50_ms():
    sim = make()
    assert sim._time[-1] == pytest.approx(0.05, rel=1e-12)


def test_step_input_matches_closed_form():
    tau = 1e-3
    t = np.linspace(0, 5e-3, 1000)
    u = np.full_like(t, 5.0)
    v = RCLowpassSimulator._simulate_rc_output(t, u, tau)
    # v(0)=0 is the initial condition; afterwards u is constant -> exact charge curve
    # from v(0)=0: v(t) = 5 (1 - e^{-t/tau})
    assert np.max(np.abs(v - 5.0 * (1.0 - np.exp(-t / tau)))) < 1e-12


def test_ramp_input_matches_closed_form():
    tau = 2e-3
    t = np.linspace(0, 10e-3, 400)
    u = 3.0 * t / t[-1]  # linear ramp: the scheme is exact for piecewise-linear input
    v = RCLowpassSimulator._simulate_rc_output(t, u, tau)
    s = 3.0 / t[-1]
    exact = s * (t - tau + tau * np.exp(-t / tau))
    assert np.max(np.abs(v - exact)) < 1e-12


def test_stable_when_step_is_much_longer_than_rc():
    # 1 Hz input, RC = 0.1 ms -> h/RC = 50 (RK4 diverged here)
    sim = make(frequency=1, rc_ms=0.1, amplitude=10)
    v = sim._output_signal
    assert np.all(np.isfinite(v))
    assert np.max(np.abs(v)) <= 10.0 + 1e-9
    # Fast filter: the output sits on the input except within a step of each edge
    u = sim._input_signal
    assert np.mean(np.abs(v - u) < 1e-6) > 0.95


def test_default_output_agrees_with_rk4_reference():
    """Same picture as before the fix at the default settings."""
    sim = make()
    t, u = sim._time, sim._input_signal
    tau = sim.parameters["rc_ms"] / 1000.0
    ref = np.zeros_like(u)
    h = t[1] - t[0]
    for i in range(len(t) - 1):
        v, a, b = ref[i], u[i], u[i + 1]
        m = (a + b) / 2
        k1 = (a - v) / tau
        k2 = (m - (v + k1 * h / 2)) / tau
        k3 = (m - (v + k2 * h / 2)) / tau
        k4 = (b - (v + k3 * h)) / tau
        ref[i + 1] = v + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    assert np.max(np.abs(sim._output_signal - ref)) < 1e-5


def test_heavy_filtering_ripple_tends_to_tanh_formula():
    # Square wave +/-A through RC: steady-state ripple peak A*tanh(T/(4 tau)).
    # 5 periods at 30 Hz with tau = 1 ms is long past the transient.
    A, f, tau = 4.0, 30.0, 1e-3
    sim = make(frequency=f, rc_ms=tau * 1000, amplitude=A)
    last = sim._output_signal[-200:]  # last full period (1000 samples / 5 periods)
    expected = A * np.tanh(1.0 / f / (4 * tau))
    assert np.max(last) == pytest.approx(expected, rel=1e-3)
