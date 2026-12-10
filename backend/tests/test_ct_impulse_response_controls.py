"""ct_impulse_response control/label regressions found in browser QA."""
from simulations.ct_impulse_response import CTImpulseResponseSimulator


def test_lowering_max_terms_clamps_built_terms():
    """BUG-217: 10 terms built, Max Terms → 5 showed "10 / 5 terms"."""
    sim = CTImpulseResponseSimulator("ct_impulse_response")
    sim.initialize({"num_terms": 10})
    for _ in range(10):
        sim.handle_action("add_term", {})
    assert sim._current_terms == 10
    sim.update_parameter("num_terms", 5)
    assert sim._current_terms == 5
    buildup = sim.get_plots()[0]
    assert not any(d.get("name", "").startswith("S_6") for d in buildup["data"])


def test_individual_term_labels_carry_their_index():
    """BUG-218: every term from k = 2 was named "Tₖ = (pt)^k/k!" with a
    literal subscript-k instead of T₂, T₃, …"""
    sim = CTImpulseResponseSimulator("ct_impulse_response")
    sim.initialize({"num_terms": 12, "show_individual_terms": True})
    for _ in range(12):
        sim.handle_action("add_term", {})
    terms = next(p for p in sim.get_plots() if p["id"] == "individual_terms")
    names = [d["name"] for d in terms["data"]]
    assert names[2] == "T₂ = (pt)²/2!"
    assert names[3] == "T₃ = (pt)³/3!"
    assert names[11] == "T₁₁ = (pt)¹¹/11!"
    assert all("ₖ" not in n for n in names)
