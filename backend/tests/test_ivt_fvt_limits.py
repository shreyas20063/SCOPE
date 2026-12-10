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

