"""BUG-180: audio option labels state the frequency the generator uses."""
import re

import numpy as np
import pytest

from simulations.catalog import SIMULATION_CATALOG
from simulations.fourier_phase_vs_magnitude import FourierPhaseMagnitudeSimulator as Sim

ENTRY = next(e for e in SIMULATION_CATALOG if e["id"] == "fourier_phase_vs_magnitude")
CONTROLS = {c["name"]: c for c in ENTRY["controls"]}


@pytest.mark.parametrize("option", CONTROLS["audio1_type"]["options"], ids=lambda o: o["value"])
def test_audio_label_frequency_matches_signal(option):
    sim = Sim("fourier_phase_vs_magnitude")
    sim.initialize({})
    x = sim._generate_audio(option["value"])
    spectrum = np.abs(np.fft.rfft(x))
    freqs = np.fft.rfftfreq(len(x), 1 / sim.AUDIO_SAMPLE_RATE)
    f0 = freqs[np.argmax(spectrum[1:]) + 1]
    labelled = float(re.search(r"(\d+)\s*Hz", option["label"]).group(1))
    assert f0 == pytest.approx(labelled, abs=2.0)
