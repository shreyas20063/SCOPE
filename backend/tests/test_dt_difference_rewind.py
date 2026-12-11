"""BUG-207: the Playback-group "Reset" button called the full reset, so
rewinding the animation also restored the default equation and input (the
same defect as BUG-174 in convolution_simulator). It now calls "restart"."""
from simulations.catalog import SIMULATION_CATALOG
from simulations.dt_difference_equation import DifferenceEquationSimulator


def playback_buttons():
    entry = next(s for s in SIMULATION_CATALOG if s["id"] == "dt_difference_equation")
    return {c["name"]: c for c in entry["controls"]
            if c.get("type") == "button" and c.get("group") == "Playback"}


def test_playback_rewind_keeps_the_settings():
    buttons = playback_buttons()
    assert "reset" not in buttons and buttons["restart"]["label"] == "Rewind"
    sim = DifferenceEquationSimulator("dt_difference_equation")
    sim.initialize({"equation_preset": "accumulator", "input_signal": "step"})
    for _ in range(3):
        sim.step_forward()
    state = sim.handle_action("restart", {})
    assert state["parameters"]["equation_preset"] == "accumulator"
    assert state["parameters"]["input_signal"] == "step"
    assert sim._at_start()
