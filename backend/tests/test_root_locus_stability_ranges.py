"""BUG-270: stability ranges stopped at the K slider maximum but the last one
was shown as "[k, ∞]": fourth_order (unstable for K > 126) read
"K ∈ [0.0, ∞] — Stable" at K max = 100. Ranges now cover all K > 0
(analytic jω crossings above K max); a range with end None is unbounded."""
import numpy as np
import pytest

from simulations.root_locus import RootLocusSimulator


def _ranges(preset, k_max=100, negative=False):
    sim = RootLocusSimulator("root_locus")
    sim.initialize({"preset": preset, "k_max": k_max, "negative_k": negative})
    return sim, sim.get_state()["metadata"]["stability_ranges"]["ranges"]


def _brute(sim, k, negative=False):
    kk = -k if negative else k
    return bool(np.all(np.roots(np.polyadd(sim._den, kk * np.asarray(sim._num))).real < -1e-9))


@pytest.mark.parametrize("preset,expected", [
    ("fourth_order", [(0.0, 126.0, True), (126.0, None, False)]),
    ("conditionally_stable", [(0.0, 15.6, True), (15.6, 67.5, False), (67.5, 163.6, True), (163.6, None, False)]),
])
def test_ranges_cover_all_gains(preset, expected):
    sim, ranges = _ranges(preset)
    got = [(round(r["start"], 1), None if r["end"] is None else round(r["end"], 1), r["stable"]) for r in ranges]
    assert got == expected
    for r in ranges:   # every range agrees with a brute-force root check inside it
        k = (r["start"] + r["end"]) / 2 if r["end"] is not None else 2 * r["start"] + 5
        assert _brute(sim, k) == r["stable"], (preset, r)


def test_complementary_locus_unbounded_unstable():
    sim, ranges = _ranges("third_order", negative=True)
    assert len(ranges) == 1 and ranges[0]["end"] is None and ranges[0]["stable"] is False
