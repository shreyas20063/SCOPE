"""BUG-179: an untouched FFT -> IFFT round trip scores as perfect, and the
hybrid correlations obey Parseval's symmetry."""
import numpy as np
import pytest

from simulations.fourier_phase_vs_magnitude import FourierPhaseMagnitudeSimulator as Sim


@pytest.mark.parametrize("p1,p2", [("building", "face"), ("geometric", "texture")])
def test_original_mode_round_trip_is_perfect(p1, p2):
    sim = Sim("fourier_phase_vs_magnitude")
    sim.initialize({"analysis_mode": "image", "image1_pattern": p1, "image2_pattern": p2,
                    "image1_mode": "original", "image2_mode": "original"})
    for key in ("image1", "image2"):
        m = sim._image_metrics[key]
        assert m["mse"] < 1e-20
        assert m["correlation"] == pytest.approx(1.0, abs=1e-12)
        assert m["ssim"] == pytest.approx(1.0, abs=1e-12)


def test_uniform_magnitude_degrades_quality():
    sim = Sim("fourier_phase_vs_magnitude")
    sim.initialize({"analysis_mode": "image", "image1_mode": "uniform_magnitude"})
    assert sim._image_metrics["image1"]["mse"] > 1e-3
    assert sim._image_metrics["image1"]["ssim"] < 0.99


def test_hybrid_correlations_are_symmetric_by_parseval():
    # corr(x2, |X1|e^{j<X2}) = sum|X1||X2| / (||x1|| ||x2||) = corr(x1, |X2|e^{j<X1})
    sim = Sim("fourier_phase_vs_magnitude")
    sim.initialize({"analysis_mode": "image"})
    a = sim._image_metrics["hybrid1_to_image2"]["correlation"]
    b = sim._image_metrics["hybrid2_to_image1"]["correlation"]
    assert a == pytest.approx(b, abs=1e-9)
