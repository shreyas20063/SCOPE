"""BUG-204: the Nyquist test was fs >= 2 fmax, so fs = 2 fmax was reported
"SAFE". At that rate a sine can be sampled exactly at its zero crossings:
f0 = 10 Hz, fs = 20 Hz gives all-zero samples. The theorem needs fs > 2 fmax."""
import numpy as np
import pytest

from simulations.sampling_reconstruction import SamplingReconstructionSimulator


def run(f0, fs):
    sim = SamplingReconstructionSimulator("sampling_reconstruction")
    sim.initialize({"signal_type": "sine", "signal_frequency": f0, "sampling_frequency": fs})
    return sim


def info(sim):
    meta = sim.get_state()["metadata"]
    return next(v for v in meta.values() if isinstance(v, dict) and "is_above_nyquist" in v)


def test_exactly_twice_fmax_is_critical_not_safe():
    sim = run(10.0, 20.0)
    assert np.max(np.abs(sim._x_samples)) < 1e-9          # the samples see nothing
    i = info(sim)
    assert i["is_above_nyquist"] is False and i["is_critical"] is True
    assert i["status"] == "CRITICAL"


@pytest.mark.parametrize("fs,above", [(20.5, True), (19.5, False), (40.0, True)])
def test_strictly_above_or_below(fs, above):
    i = info(run(10.0, fs))
    assert i["is_above_nyquist"] is above and i["is_critical"] is False
