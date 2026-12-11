"""BUG-266: MIMO TF → SS left 3 numerically-redundant states (HSV ≈ 1.5e-8 vs
an absolute 1e-8 threshold); the 7-state model showed eigenvalues −0.165 ±
1.30j and −0.087 that are not poles of G(s), and "Apply Minimal Realization"
could not remove them."""
import warnings

import numpy as np

from core.ss_utils import mimo_tf2ss, minreal

warnings.filterwarnings("ignore")

NUM = [[[1.0], [0.5]], [[0.5], [1.0]]]
DEN = [[[1, 0.3, 2.5], [1, 0.3, 2.5]], [[1, 0.3, 1.5], [1, 0.3, 1.5]]]


def _G(s0):
    return np.array([[np.polyval(NUM[i][j], s0) / np.polyval(DEN[i][j], s0) for j in range(2)] for i in range(2)])


def test_mimo_realization_is_minimal_with_the_true_poles():
    A, B, C, D = mimo_tf2ss(NUM, DEN)
    assert A.shape == (4, 4)
    ev = np.sort_complex(np.round(np.linalg.eigvals(A), 5))
    true = np.sort_complex(np.round(np.concatenate([np.roots([1, 0.3, 2.5]), np.roots([1, 0.3, 1.5])]), 5))
    assert np.allclose(ev, true, atol=1e-5)
    for s0 in (0.4 + 1.1j, -0.2 + 3j, 2.0):
        H = C @ np.linalg.solve(s0 * np.eye(4) - A, B) + D
        assert np.allclose(H, _G(s0), atol=1e-6)


def test_siso_pole_zero_cancellation_is_removed():
    # (s+1)/((s+1)(s+2)) in controllable form → 1/(s+2)
    A = np.array([[-3.0, -2.0], [1.0, 0.0]]); B = np.array([[1.0], [0.0]])
    C = np.array([[1.0, 1.0]]); D = np.array([[0.0]])
    Am, Bm, Cm, Dm, info = minreal(A, B, C, D)
    assert Am.shape == (1, 1) and np.isclose(Am[0, 0], -2.0, atol=1e-6)
