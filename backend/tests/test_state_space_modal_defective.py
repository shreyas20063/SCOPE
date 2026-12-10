"""BUG-264: "Modal (Diagonal)" form of 1/(s+1)² (repeated eigenvalue, defective
A) diagonalised anyway: A = diag(−0.99999999, −1.00000001), B ≈ ±1.06e8, and
scipy's Bode of that realization was off by up to 7.4 dB at every frequency.
A defective A has no diagonal modal form → real Schur fallback + a note."""
import warnings

import numpy as np

from simulations.state_space_analyzer import StateSpaceAnalyzerSimulator as S

warnings.filterwarnings("ignore")


def _state(preset, form="modal", **extra):
    s = S("state_space_analyzer")
    s.initialize({"system_type": "linear_tf", "preset": preset, "canonical_form": form, **extra})
    return s.get_state()


def _bode_error_db(st, num, den):
    bm = next(p for p in st["plots"] if p["id"] == "bode_magnitude")
    d = next(t for t in bm["data"] if len(t.get("x", [])) > 20)
    w, mag = np.array(d["x"]), np.array(d["y"])
    true = 20 * np.log10(np.abs(np.polyval(num, 1j * w) / np.polyval(den, 1j * w)))
    return float(np.max(np.abs(mag - true)))


def test_defective_system_falls_back_and_stays_accurate():
    st = _state("mass_spring")
    m = st["metadata"]
    B = np.array(m["matrices"]["B"], float)
    assert np.max(np.abs(B)) < 1e3
    assert _bode_error_db(st, [1], [1, 2, 1]) < 0.01
    text = " ".join(step.get("explanation", "") for step in m["latex_steps"])
    assert "repeated eigenvalue" in text


def test_diagonalisable_system_keeps_true_modal_form():
    st = _state("custom", tf_numerator="1", tf_denominator="1, 3, 2")       # poles −1, −2
    m = st["metadata"]
    A = np.array(m["matrices"]["A"], float)
    assert np.allclose(A, np.diag(np.diag(A)))
    assert sorted(np.round(np.diag(A), 6)) == [-2.0, -1.0]
    text = " ".join(step.get("explanation", "") for step in m["latex_steps"])
    assert "repeated eigenvalue" not in text
    assert _bode_error_db(st, [1], [1, 3, 2]) < 0.01
