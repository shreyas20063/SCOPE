"""BUG-210: every preset's h[n] and operator label must describe the diagram
that is drawn. Quiz System A drew X → (+₁) → R → (+₂) → Y with an R loop on
(+₁), i.e. Y = R·X/(1−R), h = {0, 1, 1, …}; its label said (1+R)/(1−R)
(h = {1, 2, 2, …}) and its coefficients plotted 1/(1−R) (h = {1, 1, 1, …}).

The oracle solves the drawn graph for H(R) (adder = sum of inputs,
delay = R·input, gain = k·input) independently of the preset's coeffs/label.
"""
import numpy as np
import pytest
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor, implicit_multiplication_application, parse_expr,
    standard_transformations)

from simulations.cyclic_path_detector import CyclicPathDetectorSimulator

R = sp.Symbol("R")
N_TERMS = 12
PRESETS = CyclicPathDetectorSimulator._build_presets()


def graph_transfer(preset):
    v = {n["id"]: sp.Symbol(f"v_{n['id']}") for n in preset["nodes"]}
    inputs = {n["id"]: [] for n in preset["nodes"]}
    for e in preset["edges"]:
        inputs[e["to"]].append(v[e["from"]])
    eqs, out = [], None
    for n in preset["nodes"]:
        s = sp.Add(*inputs[n["id"]])
        kind = n["type"]
        if kind == "input":
            eqs.append(sp.Eq(v[n["id"]], 1))
        elif kind == "adder":
            eqs.append(sp.Eq(v[n["id"]], s))
        elif kind == "delay":
            eqs.append(sp.Eq(v[n["id"]], R * s))
        elif kind == "gain":
            k = sp.nsimplify(n["label"].replace("−", "-"))
            eqs.append(sp.Eq(v[n["id"]], k * s))
        elif kind == "output":
            eqs.append(sp.Eq(v[n["id"]], s))
            out = n["id"]
    sol = sp.solve(eqs, list(v.values()), dict=True)[0]
    return sp.simplify(sol[v[out]])


def label_transfer(label):
    rhs = label.split("=", 1)[1]
    rhs = (rhs.replace("−", "-").replace("·", "*").replace("²", "^2")
           .replace("X", "(1)"))
    tr = standard_transformations + (implicit_multiplication_application, convert_xor)
    return parse_expr(rhs, local_dict={"R": R}, transformations=tr)


def series(expr):
    poly = sp.series(expr, R, 0, N_TERMS).removeO()
    return np.array([float(poly.coeff(R, k)) for k in range(N_TERMS)])


@pytest.mark.parametrize("key", sorted(PRESETS))
def test_plotted_impulse_response_matches_drawn_diagram(key):
    h = CyclicPathDetectorSimulator._compute_impulse_response(PRESETS[key]["coeffs"], N_TERMS)
    assert np.allclose(h, series(graph_transfer(PRESETS[key]))), key


@pytest.mark.parametrize("key", sorted(PRESETS))
def test_operator_label_matches_drawn_diagram(key):
    g = graph_transfer(PRESETS[key])
    assert sp.simplify(label_transfer(PRESETS[key]["operator_form"]) - g) == 0, key


def test_quiz_hides_fir_iir_verdict_until_answered():
    """BUG-211: the plot said "FIR (Finite)" / "IIR (Infinite)" before the
    answer, which gives away 0 cycles for every FIR question."""
    sim = CyclicPathDetectorSimulator("cyclic_path_detector")
    sim.initialize({"mode": "quiz"})
    for _ in range(10):
        sim.handle_action("new_quiz", {})
        plot = sim.get_plots()[0]
        text = plot["title"] + " ".join(a.get("text", "") for a in plot["layout"].get("annotations", []))
        assert "FIR" not in text and "IIR" not in text
        sim.handle_action("check_answer", {"answer_index": 0})
        plot = sim.get_plots()[0]
        assert "FIR" in plot["title"] or "IIR" in plot["title"]
    sim.update_parameter("mode", "explore")
    assert "FIR" in sim.get_plots()[0]["title"]
