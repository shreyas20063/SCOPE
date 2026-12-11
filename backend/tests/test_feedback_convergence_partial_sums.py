"""BUG-203: S[n] was the cumulative sum of the display-clipped terms
(|y| <= 50). For alternating divergent gains the plotted partial sums were
wrong while still inside the plot range: p0 = -2, n = 6 showed 29 instead of
43; p0 = -1.3 was off by up to 55.

Oracle: the geometric-series closed form S[n] = (1 - p0^(n+1)) / (1 - p0)
(S[n] = n + 1 for p0 = 1), clipped only for display.
"""
import numpy as np
import pytest

from simulations.feedback_convergence import FeedbackConvergenceSimulator


@pytest.mark.parametrize("p0", [-2.0, -1.3, -1.0, -0.7, 0.0, 0.5, 0.95, 1.0, 1.2, 2.0])
def test_partial_sums_follow_the_geometric_series(p0):
    sim = FeedbackConvergenceSimulator("feedback_convergence")
    sim.initialize({"p0": p0, "num_samples": 30})
    r = sim._compute()
    n = np.arange(30)
    exact = n + 1.0 if p0 == 1.0 else (1 - p0 ** (n + 1)) / (1 - p0)
    limit = 2 * sim.MAX_DISPLAY_VALUE
    assert np.allclose(r["partial_sums"], np.clip(exact, -limit, limit), rtol=1e-12, atol=1e-9)
