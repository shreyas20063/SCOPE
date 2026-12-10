"""BUG-185: with atmospheric seeing on, "Strehl ratio" was the peak of a
unit-sum PSF (0.038 at 1.5", and 0.0095 / 0.157 at 0.5 / 2 um pixels for the
same optics), and the verdict said "Diffraction-limited" at Strehl 0.37.
A peak taken from the pixel-sampled PSF also lost sub-pixel seeing (0.998
instead of 0.849 at 0.5" seeing, 2 um pixels).

Oracle (independent of the simulator): the long-exposure Strehl ratio is the
energy-weighted mean of the total OTF,
    S = int MTF_d(r) exp(-2 pi^2 sigma^2 r^2) r dr / int MTF_d(r) r dr,
with the analytic circular-aperture MTF_d and the Gaussian seeing OTF.
"""
import numpy as np
import pytest
from scipy.integrate import quad

from simulations.lens_optics import LensOpticsSimulator


def strehl_oracle(d_mm, f_mm, lam_nm, seeing_arcsec):
    lam_n = lam_nm * 1e-6 * (f_mm / d_mm)          # lambda * N in mm
    fc = 1.0 / lam_n                                # cutoff, cycles/mm
    fwhm_mm = seeing_arcsec * np.pi / 180 / 3600 * f_mm
    sigma = fwhm_mm / (2 * np.sqrt(2 * np.log(2)))

    def mtf(r):
        v = r / fc
        return (2 / np.pi) * (np.arccos(v) - v * np.sqrt(1 - v * v))

    num = quad(lambda r: mtf(r) * np.exp(-2 * np.pi**2 * sigma**2 * r**2) * r, 0, fc)[0]
    den = quad(lambda r: mtf(r) * r, 0, fc)[0]
    return num / den


def run(**params):
    sim = LensOpticsSimulator("lens_optics")
    sim.initialize(params)
    return sim


def test_perfect_lens_has_strehl_one_and_is_diffraction_limited():
    sim = run()
    meta = sim.get_state()["metadata"]
    assert meta["psf_metrics"]["strehl_ratio"] == pytest.approx(1.0, abs=1e-6)
    assert "Diffraction-limited" in meta["quality_assessment"]


@pytest.mark.parametrize("seeing", [0.5, 1.5, 5.0])
def test_strehl_with_seeing_matches_otf_oracle(seeing):
    sim = run(enable_atmosphere=True, atmospheric_seeing=seeing)
    expected = strehl_oracle(100, 500, 550, seeing)
    assert sim._psf_metrics["strehl_ratio"] == pytest.approx(expected, abs=0.005)


@pytest.mark.parametrize("seeing", [0.5, 1.5])
def test_strehl_does_not_depend_on_pixel_size(seeing):
    expected = strehl_oracle(100, 500, 550, seeing)
    for px in (0.5, 1.0, 2.0, 10.0):
        sim = run(enable_atmosphere=True, atmospheric_seeing=seeing, pixel_size=px)
        assert sim._psf_metrics["strehl_ratio"] == pytest.approx(expected, abs=0.01)


def test_strehl_agrees_with_a_well_sampled_simulation():
    """Physics cross-check without the OTF formula: at 0.5 um pixels the
    seeing kernel is well sampled, so the ratio of the simulated PSF peaks
    (both at the diffraction-limited energy) is the Strehl ratio."""
    sim = run(enable_atmosphere=True, atmospheric_seeing=1.5, pixel_size=0.5)
    assert sim._psf.max() == pytest.approx(sim._psf_metrics["strehl_ratio"], abs=0.02)


def test_verdict_uses_marechal_criterion():
    good = run(enable_atmosphere=True, atmospheric_seeing=0.5)
    poor = run(enable_atmosphere=True, atmospheric_seeing=1.5)
    assert good._psf_metrics["strehl_ratio"] >= 0.8
    assert "Diffraction-limited" in good._get_quality_assessment()
    assert poor._psf_metrics["strehl_ratio"] < 0.8
    assert "Seeing-limited" in poor._get_quality_assessment()
