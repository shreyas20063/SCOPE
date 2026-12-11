"""fourier_phase_vs_magnitude controls.

BUG-181: the uniform-value sliders only showed in image mode.
BUG-310: they were inert anyway (a uniform magnitude is a pure scale under the
display normalisation; a uniform phase φ₀ only multiplies the real IFFT of |F|
by cos φ₀), so they are gone and the modes are named for what they keep.
"""
import numpy as np

from simulations.catalog import SIMULATION_CATALOG
from simulations.fourier_phase_vs_magnitude import FourierPhaseMagnitudeSimulator

ENTRY = next(e for e in SIMULATION_CATALOG if e["id"] == "fourier_phase_vs_magnitude")
CONTROLS = {c["name"]: c for c in ENTRY["controls"]}


def test_inert_uniform_value_sliders_are_gone():
    assert "uniform_magnitude" not in CONTROLS
    assert "uniform_phase" not in CONTROLS
    assert "uniform_magnitude" not in ENTRY["default_params"]
    assert "uniform_phase" not in ENTRY["default_params"]


def test_modes_are_named_for_what_they_keep():
    for name in ("image1_mode", "image2_mode"):
        labels = {o["value"]: o["label"] for o in CONTROLS[name]["options"]}
        assert labels["uniform_magnitude"].startswith("Phase only"), labels
        assert labels["uniform_phase"].startswith("Magnitude only"), labels


def test_any_uniform_magnitude_gives_the_same_phase_only_image():
    sim = FourierPhaseMagnitudeSimulator("fourier_phase_vs_magnitude")
    sim.initialize({"analysis_mode": "image", "image1_mode": "uniform_magnitude"})
    phase = sim._phase1_processed
    a = sim._reconstruct_image(np.full_like(phase, 0.1), phase)
    b = sim._reconstruct_image(np.full_like(phase, 100.0), phase)
    assert np.allclose(a, b, atol=1e-12)
    assert np.allclose(sim._recon1, a, atol=1e-12)
