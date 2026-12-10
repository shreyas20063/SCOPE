"""BUG-174: convolution "Reset to Defaults" restores defaults; the playback
'rewind' action keeps the chosen signals."""
from simulations.convolution_simulator import ConvolutionSimulator


def test_reset_restores_defaults():
    sim = ConvolutionSimulator("convolution_simulator")
    sim.initialize({})
    for name, value in [("mode", "discrete"), ("input_mode", "custom"),
                        ("custom_x", "[1, 1]"), ("time_shift", 3)]:
        sim.update_parameter(name, value)
    state = sim.reset()
    assert state["parameters"]["mode"] == "continuous"
    assert state["parameters"]["input_mode"] == "preset"
    assert state["parameters"]["demo_preset_ct"] == "rect_tri"
    assert state["parameters"]["time_shift"] == 0


def test_rewind_keeps_signals_and_returns_to_t0():
    sim = ConvolutionSimulator("convolution_simulator")
    sim.initialize({})
    sim.update_parameter("demo_preset_ct", "exp_exp")
    sim.update_parameter("time_shift", 2.5)
    state = sim.handle_action("rewind", {})
    assert state["parameters"]["demo_preset_ct"] == "exp_exp"
    assert state["parameters"]["time_shift"] == 0
