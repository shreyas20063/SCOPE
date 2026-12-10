"""BUG-252: undamped (B = 0) the magnitude plot labelled a finite
"Peak = 750.625" (grid sample nearest ω₀; the true peak is infinite) and
the pole readout showed "s = -0.0 ± j5.0"."""
import math

from simulations.resonance_anatomy import ResonanceAnatomySimulator


def _mag_plot(sim):
    return next(p for p in sim.get_plots() if "Magnitude" in p["title"])


def test_finite_peak_marker_uses_exact_value():
    sim = ResonanceAnatomySimulator("resonance_anatomy")
    sim.initialize({"K": 25.0, "M": 1.0, "B": 2.0})
    zeta = 2.0 / (2 * math.sqrt(25.0))
    exact = 1 / (2 * zeta * math.sqrt(1 - zeta ** 2))
    peak = next(d for d in _mag_plot(sim)["data"] if str(d.get("name", "")).startswith("Peak ="))
    assert abs(peak["y"][0] - exact) < 1e-9


def test_undamped_has_no_finite_peak_and_clean_poles():
    sim = ResonanceAnatomySimulator("resonance_anatomy")
    sim.initialize({"K": 25.0, "M": 1.0, "B": 0.0})
    names = [str(d.get("name", "")) for d in _mag_plot(sim)["data"]]
    assert not any(n.startswith("Peak =") for n in names), names
    assert any("∞" in n for n in names)
    assert "-0.0" not in sim.get_state()["metadata"]["equations"]["poles_str"]
