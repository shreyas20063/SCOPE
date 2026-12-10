"""BUG-235: the ROC shading ignored the inner radius, so a causal ROC
|z| > 0.8 was painted as a solid disc covering |z| < 0.8 as well."""
import numpy as np
import pytest

from simulations.inverse_z_transform import InverseZTransformSimulator


def covered(shape, x, y):
    if shape["type"] == "circle":
        r = (shape["x1"] - shape["x0"]) / 2
        return x * x + y * y < r * r
    winding = 0
    for sub in shape["path"].split("M ")[1:]:
        pts = [tuple(map(float, p.split(","))) for p in sub.replace(" Z", "").split(" L ")]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if y1 <= y < y2 and (x2 - x1) * (y - y1) - (x - x1) * (y2 - y1) > 0:
                winding += 1
            elif y2 <= y < y1 and (x2 - x1) * (y - y1) - (x - x1) * (y2 - y1) < 0:
                winding -= 1
    return winding != 0


def roc_fills(sim):
    return [sh for sh in sim._build_roc_shapes() if sh.get("fillcolor", "rgba(0,0,0,0)") != "rgba(0,0,0,0)"]


@pytest.mark.parametrize("roc,inside,outside", [
    ("causal", [0.9, 1.5], [0.1, 0.6, 0.75]),       # poles 0.5, 0.8 → |z| > 0.8
    ("anticausal", [0.1, 0.4], [0.6, 0.9, 1.5]),    # → |z| < 0.5
])
def test_roc_shading_covers_exactly_the_roc(roc, inside, outside):
    s = InverseZTransformSimulator("inverse_z_transform")
    s.initialize({"preset": "example_1", "roc_type": roc})
    fills = roc_fills(s)
    for r in inside:
        for th in np.linspace(0.1, 6.2, 7):
            assert any(covered(f, r * np.cos(th), r * np.sin(th)) for f in fills), (roc, r)
    for r in outside:
        for th in np.linspace(0.1, 6.2, 7):
            assert not any(covered(f, r * np.cos(th), r * np.sin(th)) for f in fills), (roc, r)


def test_custom_mixed_roc_is_a_ring():
    s = InverseZTransformSimulator("inverse_z_transform")
    s.initialize({"preset": "example_5", "roc_type": "custom"})     # poles 0.5 causal, 2 anti
    fills = roc_fills(s)
    assert any(covered(f, 1.0, 0.1) for f in fills)
    assert not any(covered(f, 0.2, 0.1) for f in fills)
    assert not any(covered(f, 2.5, 0.1) for f in fills)
