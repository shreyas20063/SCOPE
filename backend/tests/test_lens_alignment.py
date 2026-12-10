"""BUG-188: fftconvolve(mode='same') with the even-sized PSF grids (r = 0 at
index k // 2) shifted the blurred image and the seeing PSF one pixel down and
right: each point source blurred to (y+1, x+1), and the combined PSF peaked
at (129, 129) on a 256 grid, so the cross-section through the grid centre
missed the peak and the image metrics compared misaligned images.

Oracle: a PSF that is symmetric about its centre blurs a point source in
place.
"""
import numpy as np
import pytest

from simulations.lens_optics import LensOpticsSimulator

SOURCES = [(64, 64), (128, 128), (192, 64), (64, 192), (128, 32)]


def run(**params):
    sim = LensOpticsSimulator("lens_optics")
    sim.initialize(params)
    return sim


@pytest.mark.parametrize("atmo", [{}, {"enable_atmosphere": True, "atmospheric_seeing": 1.5}])
def test_point_sources_blur_in_place(atmo):
    sim = run(test_pattern="point_sources", **atmo)
    blurred = sim._blurred_image
    for y, x in SOURCES:
        assert sim._original_image[y, x] == 1.0
        window = blurred[y - 3:y + 4, x - 3:x + 4]
        dy, dx = np.unravel_index(np.argmax(window), window.shape)
        assert (dy - 3, dx - 3) == (0, 0)
        # symmetric PSF: equal spill to opposite neighbours
        assert blurred[y, x - 1] == pytest.approx(blurred[y, x + 1], rel=1e-3)
        assert blurred[y - 1, x] == pytest.approx(blurred[y + 1, x], rel=1e-3)


def test_seeing_psf_peaks_at_the_grid_centre():
    psf = run(enable_atmosphere=True, atmospheric_seeing=1.5)._psf
    c = psf.shape[0] // 2
    assert np.unravel_index(np.argmax(psf), psf.shape) == (c, c)
    assert psf[c, c - 1] == pytest.approx(psf[c, c + 1], rel=1e-4)
