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


def _pole_texts(sim):
    plot = next(p for p in sim.get_plots() if "Pole" in str(p.get("title", "")) or p["id"].startswith("s_plane"))
    return [d["text"][0] for d in plot["data"] if d.get("name") in ("Pole s₁", "Pole s₂")]


def test_pole_annotations_have_no_negative_zero_or_zero_imaginary():
    """BUG-221: b = 0 annotated "s₁ = -0.00+3.16j"; real poles "+0.00j"."""
    sim = ComplexPolesModesSimulator("complex_poles_modes")
    sim.initialize({"K": 10, "M": 1, "b": 0})
    assert _pole_texts(sim) == ["s₁ = 0.00+3.16j", "s₂ = 0.00-3.16j"]
    sim.update_parameter("b", 10)          # overdamped: −5 ± √15
    assert _pole_texts(sim) == ["s₁ = -1.13", "s₂ = -8.87"]
