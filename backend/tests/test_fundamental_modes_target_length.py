"""BUG-216: in reconstruct mode the mystery target kept the sample count it
was generated with; raising Samples left it short (25 of 50 points) and the
RMS score ignored the added samples."""
import numpy as np

from simulations.fundamental_modes import FundamentalModesSimulator


def target_trace(sim):
    plot = next(p for p in sim.get_plots() if any("Target" in (d.get("name") or "") for d in p["data"]))
    tr = next(d for d in plot["data"] if "Target" in (d.get("name") or ""))
    return {x for x in tr["x"] if x is not None}


def test_target_follows_sample_count_and_score_covers_it():
    sim = FundamentalModesSimulator("fundamental_modes")
    sim.initialize({"num_samples": 25})
    sim.update_parameter("mode", "reconstruct")
    poles, weights = sim._challenge_poles.copy(), sim._challenge_weights.copy()
    for k, (p, a) in enumerate(zip(poles, weights), start=1):
        sim.update_parameter(f"p{k}", float(p))
        sim.update_parameter(f"A{k}", float(a))
    assert sim._rms_error < 1e-12

    sim.update_parameter("num_samples", 50)
    assert target_trace(sim) == set(range(50))
    n = np.arange(50)
    expected = np.sum(weights[:, None] * np.power(poles[:, None], n[None, :]), axis=0)
    assert np.allclose(sim._challenge_target, expected)

    # A wrong weight that only matters late must now be scored.
    sim.update_parameter("A1", float(weights[0]) + 0.1)
    full = np.sqrt(np.mean((sim._total - expected) ** 2))
    assert abs(sim._rms_error - full) < 1e-12
