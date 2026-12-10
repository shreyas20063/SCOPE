"""BUG-181: the uniform-value sliders only show in image mode."""
import pytest

from simulations.catalog import SIMULATION_CATALOG

ENTRY = next(e for e in SIMULATION_CATALOG if e["id"] == "fourier_phase_vs_magnitude")
CONTROLS = {c["name"]: c for c in ENTRY["controls"]}


@pytest.mark.parametrize("name", ["uniform_magnitude", "uniform_phase"])
def test_uniform_sliders_are_image_only(name):
    assert CONTROLS[name].get("visible_when") == {"analysis_mode": "image"}
