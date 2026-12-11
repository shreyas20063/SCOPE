"""BUG-186: the blurred image was convolved with zero padding, so the outside
of the frame counted as black. The Airy rings spread energy over the whole PSF
grid: the border darkened (0.104 instead of 0.30 at the edge, 5 % low 10 px
in) and PSNR / edge preservation measured the artefact. The two image plots
were also auto-scaled independently, hiding the contrast loss.

Oracle: a PSF conserves energy, so blurring a uniform scene must return the
same uniform value everywhere, edges included.
"""
import numpy as np
import pytest

from simulations.lens_optics import LensOpticsSimulator


def sim_with(**params):
    sim = LensOpticsSimulator("lens_optics")
    sim.initialize(params)
    return sim


@pytest.mark.parametrize("params", [
    {}, {"diameter": 50, "focal_length": 1000},
    {"enable_atmosphere": True, "atmospheric_seeing": 5.0},
])
def test_uniform_scene_stays_uniform_up_to_the_edges(params):
    sim = sim_with(**params)
    psf = sim._match_psf_size(sim._psf, sim.IMAGE_SIZE)
    flat = np.full((sim.IMAGE_SIZE, sim.IMAGE_SIZE), 0.5, dtype=np.float32)
    blurred = sim._convolve_with_psf(flat, psf)
    assert np.max(np.abs(blurred - 0.5)) < 1e-3


def test_edge_target_border_is_not_darkened():
    sim = sim_with()
    o, b = sim._original_image, sim._blurred_image
    mid = sim.IMAGE_SIZE // 2
    # Middle row, left band (value 0.3 in the original) at the frame edge.
    assert o[mid + 20, 0] == pytest.approx(0.3, abs=1e-6)
    assert b[mid + 20, 0] == pytest.approx(0.3, abs=0.01)
    # Top band (0.8) one pixel in from the frame edge, away from the diagonal.
    assert b[-2, 40] == pytest.approx(o[-2, 40], abs=0.02)


def test_original_and_blurred_share_one_grey_scale():
    plots = {p["id"]: p for p in sim_with().get_plots()}
    for pid in ("original_image", "blurred_image"):
        trace = plots[pid]["data"][0]
        assert (trace["zmin"], trace["zmax"]) == (0.0, 1.0)
