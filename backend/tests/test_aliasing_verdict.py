"""BUG-169: the aliasing verdict uses the bandwidth of the clip actually loaded
and accounts for the anti-aliasing filter."""
import numpy as np
import pytest

from simulations.aliasing_quantization import AliasingQuantizationSimulator as S


@pytest.fixture(scope="module")
def sim():
    s = S("aliasing_quantization")
    s.initialize({})
    return s

def test_bandwidth_of_synthetic_partials():
    sr = 48_000
    t = np.arange(int(1.5 * sr)) / sr
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in
            [(220, 0.4), (440, 0.3), (880, 0.15), (1760, 0.1), (3520, 0.05)])
    bw = S._measure_bandwidth(x, sr)
    assert 3520 <= bw <= 3600  # top partial (+ a few bins of window leakage)


def test_loaded_clip_bandwidth_is_measured_not_assumed(sim):
    # The real clip has content well above 3520 Hz, the old hard-coded value
    assert sim._signal_bw_hz > 3600


@pytest.mark.parametrize("factor", [1, 2, 3, 4, 6, 10, 20])
@pytest.mark.parametrize("aa", [False, True])
def test_verdict_follows_nyquist_and_filter(sim, factor, aa):
    sim.update_parameter("demo_mode", "aliasing")
    sim.update_parameter("anti_aliasing", aa)
    meta = sim.update_parameter("downsample_factor", factor)["metadata"]
    exceeds = sim._signal_bw_hz > meta["nyquist_new"]
    assert meta["aliasing_risk"] == (exceeds and not aa)
    assert meta["aliasing_prevented"] == (exceeds and aa)
    if factor == 1:
        assert not meta["aliasing_risk"] and not meta["aliasing_prevented"]
