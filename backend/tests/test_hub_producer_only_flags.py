"""BUG-176: every sim whose from_hub_data never accepts must declare
HUB_PRODUCER_ONLY, otherwise the frontend shows "Hub data not compatible"
whenever the Hub holds a system, even the sim's own export."""
import pytest

from simulations import SIMULATOR_REGISTRY

SISO_TF = {
    "source": "tf", "domain": "ct", "dimensions": {"n": 1, "m": 1, "p": 1},
    "tf": {"num": [1.0], "den": [1.0, 1.0], "variable": "s"},
}


@pytest.mark.parametrize("sim_id", sorted(SIMULATOR_REGISTRY))
def test_sims_that_never_import_are_flagged_producer_only(sim_id):
    cls = SIMULATOR_REGISTRY[sim_id]
    if not getattr(cls, "HUB_SLOTS", None):
        pytest.skip("not on the hub")
    sim = cls(sim_id)
    sim.initialize({})
    doc = (cls.from_hub_data.__doc__ or "").lower()
    if "producer-only" in doc or "producer only" in doc:
        assert cls.HUB_PRODUCER_ONLY is True, f"{sim_id}: documented producer-only but not flagged"
        assert sim.from_hub_data(SISO_TF) is False
