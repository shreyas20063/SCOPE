"""BUG-192: recovered signals did not reproduce the message.

1. AM+Carrier with synchronous detection returned m(t) + A: the carrier's DC
   stayed in the "recovered" trace (offset ~0.45).
2. The zero-phase receiver low-pass used filtfilt's default 18-sample odd
   padding, leaving an edge transient as large as A. Recovered signals are
   peak-normalised, so the transient set the scale: AM+Carrier was drawn at
   65 % and FDM at 72-80 % of its true amplitude.

Oracle: the message itself, through the same 5 kHz receiver filter. Carriers
of 12 / 15 kHz keep both sidebands clear of 0 Hz and of Nyquist (22.05 kHz),
so coherent detection must return it exactly, edges included.
"""
import numpy as np
import pytest
from scipy import signal

from simulations.modulation_techniques import ModulationTechniquesSimulator


def run(**params):
    sim = ModulationTechniquesSimulator("modulation_techniques")
    sim.initialize(params)
    return sim


def through_receiver(sim, message):
    nyq = sim._original_sr / 2
    sos = signal.butter(6, min(5000, 0.9 * nyq) / nyq, output="sos")
    ref = signal.sosfiltfilt(sos, message, padtype="even", padlen=1000)
    return ref / np.max(np.abs(ref))


@pytest.mark.parametrize("dc", [0.5, 1.2, 2.0])
def test_am_carrier_synchronous_detection_recovers_the_message(dc):
    sim = run(demo_mode="am", am_mode="am_carrier", am_carrier_dc=dc, am_carrier_freq=12)
    ref = through_receiver(sim, sim._audio_norm)
    assert np.max(np.abs(sim._am_recovered - ref)) < 0.02


def test_fdm_channel_recovers_its_message_at_full_scale():
    """Channels at 5 and 15 kHz overlap slightly (message W ~ 6 kHz), so the
    shape carries a little genuine crosstalk; the scale must still be 1."""
    sim = run(demo_mode="fdm", fdm_channels=2, fdm_spacing=10, fdm_demod_channel=2)
    a = sim._audio_norm
    msg = np.roll(a, int(len(a) / 4))
    ref = through_receiver(sim, msg / np.max(np.abs(msg)))
    rec = sim._fdm_demodulated
    assert np.corrcoef(rec, ref)[0, 1] > 0.999
    assert rec @ ref / (ref @ ref) == pytest.approx(1.0, abs=0.02)


@pytest.mark.parametrize("params", [
    {"demo_mode": "am", "am_mode": "am_carrier"},
    {"demo_mode": "fdm"},
    {"demo_mode": "fdm", "fdm_demod_channel": 2},
])
def test_peak_normalisation_is_not_set_by_an_edge_transient(params):
    sim = run(**params)
    rec = sim._am_recovered if params["demo_mode"] == "am" else sim._fdm_demodulated
    assert np.max(np.abs(rec[500:-500])) > 0.97
