"""BUG-269: the "Conditionally Stable" preset 1/(s(s+1)(s+2)(s+6)) was stable
for K < 24.9 and unstable above — an ordinary gain limit. A conditionally
stable system has a stable range bounded by instability on both sides."""
from simulations.root_locus import RootLocusSimulator


def test_conditionally_stable_preset_has_a_stable_island():
    sim = RootLocusSimulator("root_locus")
    sim.initialize({"preset": "conditionally_stable", "k_max": 200})
    ranges = sim.get_state()["metadata"]["stability_ranges"]["ranges"]
    pattern = [r["stable"] for r in ranges]
    # stable, unstable, stable, unstable  (0–15.6, 15.6–67.5, 67.5–163.6, >163.6)
    assert pattern[:4] == [True, False, True, False], ranges
    bounds = [round(r["end"], 1) for r in ranges[:3]]
    assert bounds == [15.6, 67.5, 163.6], bounds
