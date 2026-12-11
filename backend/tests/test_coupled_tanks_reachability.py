"""coupled_tanks_3d: an unreachable reference is reported as such (BUG-308)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from simulations.coupled_tanks_3d import CoupledTanks3DSimulator


def _metrics(**p):
    s = CoupledTanks3DSimulator("coupled_tanks_3d")
    s.initialize(p)
    return s.get_state()["metadata"]["metrics"]


def test_reachable_references():
    for p in ({}, {"disturbance": 0.5}, {"controller": "pid"}):
        m = _metrics(**p)
        assert m["is_stable"] and m["reference_reachable"] and m["reference_note"] is None, p


def test_negative_pump_flow_needed():
    # tank 1 drains into tank 2: holding h1 > h2 needs q2 < 0
    m = _metrics(h1_ref=1.5, h2_ref=0.5)
    assert m["reference_reachable"] is False and "q₂" in m["reference_note"]


def test_pump_capacity_exceeded():
    m = _metrics(pump_capacity=0.5, h1_ref=2.0, h2_ref=2.5)
    assert m["reference_reachable"] is False and "pump capacity" in m["reference_note"]
