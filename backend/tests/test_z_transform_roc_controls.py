"""BUG-230: right_exponential / left_exponential force their own ROC
(_compute_roc overrides roc_selection), so the ROC Region selector must not
be offered there; it must be offered wherever the choice changes the ROC."""
from simulations.catalog import get_simulation_by_id
from simulations.z_transform_roc import ZTransformROCSimulator


def visible(family):
    sim = get_simulation_by_id("z_transform_roc")
    ctrl = next(c for c in sim["controls"] if c.get("name") == "roc_selection")
    rule = ctrl.get("visible_when", {}).get("signal_family")
    return rule is None or family == rule or (isinstance(rule, list) and family in rule)


def roc_changes(family):
    rocs = set()
    for sel in ("auto_causal", "auto_anticausal", "annular"):
        s = ZTransformROCSimulator("z_transform_roc")
        s.initialize({"signal_family": family, "roc_selection": sel,
                      "custom_den_coeffs": "1, -1.1, 0.24"})      # poles 0.8, 0.3
        rocs.add((s._roc_inner, s._roc_outer))
    return len(rocs) > 1


def test_selector_shown_exactly_where_it_has_an_effect():
    for fam in ("right_exponential", "left_exponential", "two_sided",
                "second_order", "damped_sinusoid", "custom_rational"):
        assert visible(fam) == roc_changes(fam), fam


def _annular(den):
    s = ZTransformROCSimulator("z_transform_roc")
    s.initialize({"signal_family": "custom_rational", "custom_num_coeffs": "1",
                  "custom_den_coeffs": den, "roc_selection": "annular", "num_samples": 40})
    return s


def test_annular_roc_never_contains_a_pole():
    """BUG-231: with poles 0.2, 0.3, 1.0 the annulus was 0.2 < |z| < 1,
    containing the pole at 0.3."""
    import numpy as np
    for den, ring in [("1, -1.5, 0.56, -0.06", (0.2, 0.3)),       # poles 1.0, 0.3, 0.2
                      ("1, -2.7, 1.5, -0.2", (0.5, 2.0)),          # poles 2.0, 0.5, 0.2
                      ("1, -1.1, 0.24", (0.3, 0.8))]:              # two radii: unchanged
        s = _annular(den)
        inner, outer = s._roc_inner, s._roc_outer
        assert (round(inner, 6), round(outer, 6)) == ring, den
        assert not any(inner + 1e-6 < abs(p) < outer - 1e-6 for p in np.roots([float(v) for v in den.split(",")])), den
