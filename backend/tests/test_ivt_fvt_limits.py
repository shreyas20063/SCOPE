"""BUG-248: the cards show "lim sX(s), s→∞" next to x(0⁺) and
"lim sX(s), s→0" next to x(∞); for every signal where the theorem holds
they must be equal (they were sX(100) = 0.9901 and sX(0.01) = 0.0099)."""
import pytest

from simulations.ivt_fvt_visualizer import IVTFVTSimulator as Sim


@pytest.mark.parametrize("signal", ["decaying_exp", "step_response", "oscillatory_decay"])
@pytest.mark.parametrize("failure", [False, True])
def test_displayed_limits_equal_the_time_domain_values(signal, failure):
    sim = Sim("ivt_fvt_visualizer")
    sim.initialize({"signal_type": signal, "failure_mode": failure})
    d = sim._compute()
    cfg = d["config"]
    if cfg["ivt_valid"]:
        assert d["ivt_limit"] == pytest.approx(cfg["x_0_plus"], abs=5e-5)
    if cfg["fvt_valid"]:
        assert d["fvt_limit"] == pytest.approx(cfg["x_inf"], abs=5e-5)
    else:
        assert d["fvt_limit"] is None


def test_outside_the_roc_the_integral_is_reported_as_divergent():
    """BUG-249: e^t at s = 0.01 (ROC Re(s) > 1) printed a 300-digit "sX(s)"
    beside s/(s−1) = −0.0101 evaluated where X(s) does not exist."""
    sim = Sim("ivt_fvt_visualizer")
    sim.initialize({"signal_type": "decaying_exp", "failure_mode": True, "log_s": -2})
    st = sim.get_state()
    m = st["metadata"]
    assert m["active_signal_id"] == "unstable_exp"
    assert m["in_roc"] is False and m["sXs_numerical"] is None and m["sXs_analytical"] is None
    assert m["roc_text"] == "Re(s) > 1"
    prod = next(p for p in st["plots"] if p["id"] == "product_integral")
    assert "diverges" in prod["title"] and len(prod["title"]) < 120
    sim.update_parameter("log_s", 1.0)               # s = 10, inside the ROC
    m = sim.get_state()["metadata"]
    assert m["in_roc"] is True and abs(m["sXs_numerical"] - 10 / 9) < 1e-3


@pytest.mark.parametrize("signal", ["decaying_exp", "step_response", "oscillatory_decay"])
@pytest.mark.parametrize("failure", [False, True])
def test_numerical_area_matches_analytic_sXs_to_display_precision(signal, failure):
    """BUG-250: cos(3t) at s = 0.01 showed sX(s) = 0.0045 vs analytic
    0.0000 (1.1e-5); e^t at s = 1.585 gave 2.7080 vs 2.7097."""
    import numpy as np
    for log_s in np.arange(-2.0, 2.01, 0.25):
        sim = Sim("ivt_fvt_visualizer")
        sim.initialize({"signal_type": signal, "failure_mode": failure, "log_s": float(log_s)})
        d = sim._compute()
        if not d["in_roc"]:
            continue
        assert abs(d["sXs_numerical"] - d["sXs_analytical"]) < 5e-5, (signal, failure, log_s, d["sXs_numerical"], d["sXs_analytical"])
