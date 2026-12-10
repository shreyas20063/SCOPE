"""BUG-193: controls that do nothing in the current mode were shown (Carrier
DC Offset in DSB-SC; FM deviation in PM; PM sensitivity in FM), and with
fewer FDM channels than "Demodulate Channel" the plots silently demodulated
the last channel while the slider kept the larger number."""
from simulations.catalog import SIMULATION_CATALOG
from simulations.modulation_techniques import ModulationTechniquesSimulator


def controls():
    entry = next(s for s in SIMULATION_CATALOG if s["id"] == "modulation_techniques")
    return {c["name"]: c for c in entry["controls"]}


def visible(control, params):
    for key, expected in control.get("visible_when", {}).items():
        allowed = expected if isinstance(expected, list) else [expected]
        if params.get(key) not in allowed:
            return False
    return True


def test_inert_controls_are_hidden():
    c = controls()
    assert not visible(c["am_carrier_dc"], {"demo_mode": "am", "am_mode": "dsb_sc"})
    assert visible(c["am_carrier_dc"], {"demo_mode": "am", "am_mode": "am_carrier"})
    assert visible(c["am_carrier_dc"], {"demo_mode": "am", "am_mode": "envelope"})
    assert visible(c["fm_deviation"], {"demo_mode": "fm_pm", "fm_pm_mode": "fm"})
    assert not visible(c["fm_deviation"], {"demo_mode": "fm_pm", "fm_pm_mode": "pm"})
    assert visible(c["pm_sensitivity"], {"demo_mode": "fm_pm", "fm_pm_mode": "pm"})
    assert not visible(c["pm_sensitivity"], {"demo_mode": "fm_pm", "fm_pm_mode": "fm"})


def test_demodulated_channel_is_clamped_and_reported():
    sim = ModulationTechniquesSimulator("modulation_techniques")
    sim.initialize({"demo_mode": "fdm", "fdm_channels": 5, "fdm_demod_channel": 5})
    state = sim.update_parameter("fdm_channels", 3)
    assert state["parameters"]["fdm_demod_channel"] == 3
    titles = [p["title"] for p in state["plots"]]
    assert "Demodulated Channel 3" in titles
    state = sim.update_parameter("fdm_channels", 1)
    assert state["parameters"]["fdm_demod_channel"] == 1
    assert "Multiplexed Signal (1 channel)" in [p["title"] for p in state["plots"]]
