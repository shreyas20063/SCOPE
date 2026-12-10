"""complex_poles_modes label regressions found in browser QA."""
import math

import numpy as np

from simulations.complex_poles_modes import ComplexPolesModesSimulator


def _taylor(sim):
    return next(p for p in sim.get_plots() if p["id"] == "taylor_convergence")


def test_taylor_legend_counts_terms_not_degree():
    """BUG-220: Taylor Terms = 5 labelled its last partial sum "N=9 terms"
    (the degree); 15 terms showed "N=29 terms"."""
    sim = ComplexPolesModesSimulator("complex_poles_modes")
    sim.initialize({"K": 10, "M": 1, "b": 0, "num_taylor_terms": 5})
    plot = _taylor(sim)
    last = plot["data"][-1]
    assert last["name"] == "5 terms (degree 9)"
    # the curve really is the 5-term Maclaurin sum of sin(ω₀t)
    w0 = math.sqrt(10.0)
    t = np.asarray(last["x"])
    x = w0 * t
    s5 = sum((-1) ** k * x ** (2 * k + 1) / math.factorial(2 * k + 1) for k in range(5))
    lim = plot["layout"]["yaxis"]["range"][1]
    assert np.allclose(np.asarray(last["y"]), np.clip(s5, -lim, lim))
    assert plot["data"][1]["name"] == "1 term (degree 1)"
