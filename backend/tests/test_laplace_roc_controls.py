"""BUG-244: every laplace_roc control must be offered exactly for the
families in which changing it changes the system (poles/ROC/H(s))."""
from simulations.catalog import get_simulation_by_id
from simulations.laplace_roc import LaplaceROCSimulator

FAMILIES = ["right_exponential", "left_exponential", "two_sided",
            "sum_exponentials", "second_order", "custom_rational"]
PROBES = {"pole1_real": (-1.0, -2.3), "pole1_imag": (1.0, 2.2),
          "pole2_real": (2.0, 1.4), "pole2_imag": (0.0, 1.7),
          "roc_selection": ("auto_causal", "auto_anticausal")}


def visible(name, family):
    ctrl = next((c for c in get_simulation_by_id("laplace_roc")["controls"] if c.get("name") == name), None)
    if ctrl is None:
        return False
    rule = ctrl.get("visible_when", {}).get("signal_family")
    return rule is None or family == rule or (isinstance(rule, list) and family in rule)


def fingerprint(family, **params):
    s = LaplaceROCSimulator("laplace_roc")
    s.initialize({"signal_family": family, "pole1_imag": 1.0, "custom_den_coeffs": "1, 3, 2", **params})
    return (tuple(round(complex(p).real, 6) for p in s._poles), tuple(round(complex(p).imag, 6) for p in s._poles),
            tuple(round(float(c), 6) for c in s._num_coeffs), s._roc_left, s._roc_right)


def test_controls_visible_exactly_where_they_matter():
    for name, (v0, v1) in PROBES.items():
        for fam in FAMILIES:
            matters = fingerprint(fam, **{name: v0}) != fingerprint(fam, **{name: v1})
            assert visible(name, fam) == matters, (name, fam, visible(name, fam), matters)


def test_strip_roc_never_contains_a_pole():
    """BUG-247: poles −3, −1, 2 gave the strip −3 < Re(s) < 2 containing −1."""
    import numpy as np
    for den, strip in [("1, 2, -5, -6", (-1.0, 2.0)),       # poles −3, −1, 2 → holds jω axis
                       ("1, 9, 26, 24", (-4.0, -3.0)),      # poles −4, −3, −2 → leftmost
                       ("1, -1, -2", (-1.0, 2.0))]:         # two poles: unchanged
        s = LaplaceROCSimulator("laplace_roc")
        s.initialize({"signal_family": "custom_rational", "custom_num_coeffs": "1",
                      "custom_den_coeffs": den, "roc_selection": "strip"})
        assert (round(s._roc_left, 6), round(s._roc_right, 6)) == strip, den
        reals = np.roots([float(v) for v in den.split(",")]).real
        assert not any(s._roc_left + 1e-6 < r < s._roc_right - 1e-6 for r in reals), den
