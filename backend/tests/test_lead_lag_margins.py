"""lead_lag_designer margins and phase branch (BUG-292)."""
import os
import sys

import numpy as np
from scipy.optimize import brentq

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.lead_lag_designer import LeadLagDesignerSimulator


def _state(**params):
    s = LeadLagDesignerSimulator("lead_lag_designer")
    s.initialize(params)
    return s.get_state()


def test_type2_loop_without_lead():
    # 1/(s²(s+1)): |L| = 1 where ω²√(ω²+1) = 1, ∠L = −180° − atan ω → PM < 0
    st = _state(plant_preset="custom", custom_num="1", custom_den="1, 1, 0, 0",
                lead_enable=False, lag_enable=False, gain_Kc=1)
    di = st["metadata"]["design_info"]
    w = brentq(lambda x: x**2 * np.sqrt(x**2 + 1) - 1, 0.1, 2)
    assert abs(di["pm"] - (-np.degrees(np.arctan(w)))) < 0.05          # −40.99°, was 319.01°
    plots = {p["id"]: p for p in st["plots"]}
    nichols = plots["nichols_chart"]["data"][0]["x"]
    assert nichols[0] < -180.0                                       # on the −180° side of the critical point


def test_open_loop_unstable_gain_margin_at_dc():
    # 2/(s−1): L(0) = −2 → the curve starts on the negative real axis; GM = −6.02 dB
    di = _state(plant_preset="custom", custom_num="2", custom_den="1, -1",
                lead_enable=False, lag_enable=False, gain_Kc=1)["metadata"]["design_info"]
    assert di["wpc"] == 0.0
    assert abs(di["gm"] - (-20 * np.log10(2.0))) < 0.01


def test_plant_gain_hidden_for_custom_plant():
    # BUG-293: the custom plant ignores plant_K; the slider was shown anyway.
    from simulations.catalog import SIMULATION_CATALOG
    cat = next(x for x in SIMULATION_CATALOG if x["id"] == "lead_lag_designer")
    k = next(c for c in cat["controls"] if c["name"] == "plant_K")
    assert "custom" not in k["visible_when"]["plant_preset"]
    a = _state(plant_preset="custom", plant_K=1.0)["metadata"]["design_info"]
    b = _state(plant_preset="custom", plant_K=40.0)["metadata"]["design_info"]
    assert a == b                                   # confirms it is inert there
