"""BUG-191: everything ran at the 44.1 kHz audio rate, so carriers and FDM
bands above 22.05 kHz aliased and the UI showed the artefacts as modulation
behaviour: default FDM channels 2-3 recovered at 0.84 correlation, AM at
20 kHz at 0.85, a 25 kHz PM carrier at 0.10, and 5 channels x 30 kHz at
0.63-0.82. The signals are now simulated at K x the audio rate.

Oracle: the message through the 5 kHz receiver filter. Each case keeps its
band clear of 0 Hz (fc > deviation + W) and channels clear of each other
(spacing >= 2W), so a correct simulation recovers it exactly.
"""
import base64
import io

import numpy as np
import pytest
from scipy import signal
from scipy.io import wavfile

from simulations.modulation_techniques import ModulationTechniquesSimulator


def run(**params):
    sim = ModulationTechniquesSimulator("modulation_techniques")
    sim.initialize(params)
    return sim


def through_receiver(sim, message):
    nyq = sim._original_sr / 2
    sos = signal.butter(6, 5000 / nyq, output="sos")
    ref = signal.sosfiltfilt(sos, message, padtype="even", padlen=1000)
    return ref / np.max(np.abs(ref))


def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])


@pytest.mark.parametrize("params", [
    {"demo_mode": "am", "am_carrier_freq": 20},
    {"demo_mode": "am", "am_carrier_freq": 20, "am_mode": "am_carrier"},
    {"demo_mode": "am", "am_carrier_freq": 20, "am_mode": "envelope"},
    {"demo_mode": "fm_pm", "fm_carrier_freq": 25, "fm_deviation": 5000},
    {"demo_mode": "fm_pm", "fm_carrier_freq": 25, "fm_pm_mode": "pm", "pm_sensitivity": 4},
])
def test_high_carriers_recover_the_message(params):
    sim = run(**params)
    rec = sim._am_recovered if params["demo_mode"] == "am" else sim._fm_recovered
    assert corr(rec, through_receiver(sim, sim._audio_norm)) > 0.995


@pytest.mark.parametrize("n,spacing", [(3, 10), (5, 30)])
def test_every_fdm_channel_recovers_its_message(n, spacing):
    for ch in range(1, n + 1):
        sim = run(demo_mode="fdm", fdm_channels=n, fdm_spacing=spacing, fdm_demod_channel=ch)
        a = sim._audio_norm
        msg = np.roll(a, int((ch - 1) * len(a) / (2 * n)))
        ref = through_receiver(sim, msg / np.max(np.abs(msg)))
        rec = sim._fdm_demodulated
        assert corr(rec, ref) > 0.999
        assert rec @ ref / (ref @ ref) == pytest.approx(1.0, abs=0.03)


@pytest.mark.parametrize("params,f_top", [
    ({"demo_mode": "am"}, 5000 + 6000),
    ({"demo_mode": "am", "am_carrier_freq": 20}, 20000 + 6000),
    ({"demo_mode": "fm_pm", "fm_carrier_freq": 25, "fm_deviation": 5000}, 25000 + 5000 + 6000),
    ({"demo_mode": "fdm", "fdm_channels": 5, "fdm_spacing": 30}, 125000 + 6000),
])
def test_internal_rate_clears_the_transmitted_band(params, f_top):
    sim = run(**params)
    assert sim._fs_sim / 2 >= 1.2 * f_top
    assert sim._fs_sim % sim._original_sr == 0
    assert len(sim._audio_norm) * sim._k == len(sim._t_sim)


def test_defaults_that_fit_the_audio_rate_are_not_oversampled():
    assert run(demo_mode="am")._k == 1
    assert run(demo_mode="fm_pm")._k == 1


def test_spectrum_shows_ultrasonic_fdm_channels_where_they_are():
    sim = run(demo_mode="fdm", fdm_channels=5, fdm_spacing=30)
    plot = {p["id"]: p for p in sim.get_plots()}["fdm_spectrum"]
    f = np.array(plot["data"][0]["x"])
    p = np.array(plot["data"][0]["y"])
    assert plot["layout"]["xaxis"]["range"][1] >= 135
    near = lambda fc: p[np.abs(f - fc) < 2].max()
    for fc_khz in (35, 65, 95, 125):
        assert near(fc_khz) > near(5) - 15
    # nothing folded back into the gaps between channels
    assert p[np.abs(f - 50) < 3].max() < near(65) - 30


def test_modulated_playback_keeps_only_what_44k_can_carry():
    """A 25 kHz carrier with small deviation is almost entirely ultrasonic:
    its decimated playback must be quiet, not normalised up to full scale."""
    def rms(url):
        _, a = wavfile.read(io.BytesIO(base64.b64decode(url.split(",", 1)[1])))
        return float(np.sqrt(np.mean((a / 32767.0) ** 2)))
    audible = run(demo_mode="fm_pm").get_state()["metadata"]["audio_data"]["modulated"]
    ultrasonic = run(demo_mode="fm_pm", fm_carrier_freq=25, fm_deviation=50) \
        .get_state()["metadata"]["audio_data"]["modulated"]
    assert rms(audible) > 0.5
    assert rms(ultrasonic) < 0.05
