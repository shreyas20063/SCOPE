"""BUG-187: FWHM and encircled-energy radii counted whole pixels, so they
were quantised to the pixel pitch: FWHM read 3 um from 400 to 700 nm and was
larger than the Airy radius at 400 nm (impossible: FWHM = 0.84 x Airy radius).
They are optical quantities and must not depend on the sensor.

Oracles (independent of the simulator's Hankel integrals):
- perfect lens: FWHM = 1.029 lambda N; EE(v) = 1 - J0(v)^2 - J1(v)^2 with
  v = pi r / (lambda N) (closed form);
- with seeing: a brute-force, well-sampled 2-D simulation on an odd grid
  (Airy * Gaussian, energy summed pixel by pixel).
"""
import numpy as np
import pytest
from scipy.optimize import brentq
from scipy.signal import fftconvolve
from scipy.special import j0, j1

from simulations.lens_optics import LensOpticsSimulator


def run(**params):
    sim = LensOpticsSimulator("lens_optics")
    sim.initialize(params)
    return sim


def airy_oracle(lam_nm, n_f):
    lam_n = lam_nm * 1e-3 * n_f                          # um
    ee = lambda v: 1 - j0(v) ** 2 - j1(v) ** 2
    v50 = brentq(lambda v: ee(v) - 0.5, 0.1, 3.0)
    v80 = brentq(lambda v: ee(v) - 0.8, 0.1, 3.8)
    return 1.029 * lam_n, v50 * lam_n / np.pi, v80 * lam_n / np.pi


def brute_oracle(d_mm, f_mm, lam_nm, seeing, px=0.1, n=1025):
    lam_n = lam_nm * 1e-3 * f_mm / d_mm
    x = (np.arange(n) - n // 2) * px
    xx, yy = np.meshgrid(x, x)
    r = np.hypot(xx, yy)
    b = np.pi * r / lam_n
    with np.errstate(divide="ignore", invalid="ignore"):
        psf = np.where(b == 0, 1.0, (2 * j1(b) / b) ** 2)
    sigma = seeing * np.pi / 180 / 3600 * f_mm * 1e3 / (2 * np.sqrt(2 * np.log(2)))
    g = np.exp(-r ** 2 / (2 * sigma ** 2))
    psf = fftconvolve(psf, g / g.sum(), mode="same")      # odd kernel: no shift
    c = n // 2
    assert np.unravel_index(np.argmax(psf), psf.shape) == (c, c)
    prof = psf[c, c:] / psf[c, c]
    k = np.argmax(prof < 0.5)
    half = (k - 1 + (prof[k - 1] - 0.5) / (prof[k - 1] - prof[k])) * px
    order = np.argsort(r.ravel())
    cum = np.cumsum(psf.ravel()[order]) / psf.sum()
    rs = r.ravel()[order]
    return 2 * half, rs[np.argmax(cum >= 0.5)], rs[np.argmax(cum >= 0.8)]


@pytest.mark.parametrize("lam,d,f", [(550, 100, 500), (400, 100, 500), (700, 100, 200),
                                     (550, 50, 1000), (400, 200, 200)])
def test_perfect_lens_matches_airy_closed_form(lam, d, f):
    m = run(wavelength=lam, diameter=d, focal_length=f)._psf_metrics
    fwhm, ee50, ee80 = airy_oracle(lam, f / d)
    assert m["fwhm_um"] == pytest.approx(fwhm, rel=2e-3)
    assert m["ee50_radius_um"] == pytest.approx(ee50, rel=1e-3)
    assert m["ee80_radius_um"] == pytest.approx(ee80, rel=1e-3)


@pytest.mark.parametrize("atmo", [{}, {"enable_atmosphere": True, "atmospheric_seeing": 1.5}])
def test_size_metrics_do_not_depend_on_pixel_size(atmo):
    ref = run(pixel_size=1.0, **atmo)._psf_metrics
    for px in (0.5, 2.0, 10.0):
        m = run(pixel_size=px, **atmo)._psf_metrics
        for key in ("fwhm_um", "ee50_radius_um", "ee80_radius_um"):
            assert m[key] == pytest.approx(ref[key], rel=1e-9)


def test_fwhm_is_smaller_than_airy_radius_at_400nm():
    meta = run(wavelength=400).get_state()["metadata"]
    assert meta["psf_metrics"]["fwhm_um"] < meta["lens_info"]["airy_radius_um"]
    assert meta["psf_metrics"]["fwhm_um"] == pytest.approx(2.06, abs=0.01)


@pytest.mark.parametrize("seeing", [1.5, 5.0])
def test_seeing_metrics_match_brute_force_simulation(seeing):
    m = run(enable_atmosphere=True, atmospheric_seeing=seeing)._psf_metrics
    fwhm, ee50, ee80 = brute_oracle(100, 500, 550, seeing)
    assert m["fwhm_um"] == pytest.approx(fwhm, rel=0.01)
    assert m["ee50_radius_um"] == pytest.approx(ee50, rel=0.05)
    assert m["ee80_radius_um"] == pytest.approx(ee80, rel=0.05)


def test_encircled_energy_curve_is_consistent_with_the_radii():
    sim = run()
    plot = {p["id"]: p for p in sim.get_plots()}["encircled_energy"]
    r = np.array(plot["data"][0]["x"])
    e = np.array(plot["data"][0]["y"])
    assert np.all(np.diff(e) >= -1e-9) and e[0] == pytest.approx(0, abs=1e-9)
    assert np.interp(0.5, e, r) == pytest.approx(sim._psf_metrics["ee50_radius_um"], rel=0.02)
    assert np.interp(0.8, e, r) == pytest.approx(sim._psf_metrics["ee80_radius_um"], rel=0.02)
