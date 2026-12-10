"""inverse_z_transform: Method A (partial fractions) vs an independent oracle
and vs the sim's own Methods B/C.

BUG-232: on the "Repeated Pole" preset z²/(z − 0.5)² Method A plotted
1, 0.5, 0.25, … while Long Division and Power Series showed
1, 1, 0.75, 0.5, … = (n + 1)(0.5)ⁿ: residuez's R/(1 − p z⁻¹)² term was
inverted as a simple pole.
"""
import numpy as np
import pytest
from scipy.signal import lfilter

from simulations.inverse_z_transform import InverseZTransformSimulator

PRESETS = ["example_1", "example_2", "example_3", "example_4", "example_5"]


def sim_for(preset, roc, **extra):
    s = InverseZTransformSimulator("inverse_z_transform")
    s.initialize({"preset": preset, "roc_type": roc, "num_samples": 40, **extra})
    return s


def oracle(num_z, den_z, roc, n):
    """Polynomial division in w = z⁻¹ + lfilter (time-reversed when anti-causal)."""
    M, Nd = len(num_z) - 1, len(den_z) - 1
    b = np.concatenate([np.zeros(max(Nd - M, 0)), np.asarray(num_z, float)])
    a = np.asarray(den_z, float)
    if M > Nd:                                     # improper in z: not used by presets
        raise NotImplementedError
    q_desc, r_desc = np.polydiv(b[::-1], a[::-1])
    q, r = q_desc[::-1], r_desc[::-1]
    L = int(max(abs(n.min()), n.max())) + 1
    imp = np.zeros(L); imp[0] = 1.0
    out = {k: 0.0 for k in n.tolist()}
    for i, qi in enumerate(q):
        if i in out:
            out[i] += qi
    if roc == "causal":
        g = lfilter(r, a, imp)
        for k in range(L):
            if k in out:
                out[k] += g[k]
    else:
        La = len(a) - 1
        rr = np.pad(r, (0, La + 1 - len(r)))[::-1]
        g = lfilter(rr, a[::-1], imp)
        for k in range(1, L):
            if -k in out:
                out[-k] += g[k]
    return np.array([out[k] for k in n.tolist()])


@pytest.mark.parametrize("preset", PRESETS)
@pytest.mark.parametrize("roc", ["causal", "anticausal"])
def test_partial_fraction_method_matches_oracle(preset, roc):
    s = sim_for(preset, roc)
    want = oracle(s._num_z, s._den_z, roc, s._n)
    keep = np.abs(want) < s.CLAMP_VALUE
    assert np.allclose(s._h_n[keep], want[keep], atol=1e-9), (preset, roc)


@pytest.mark.parametrize("preset", PRESETS)
def test_three_methods_agree_for_causal_roc(preset):
    s = sim_for(preset, "causal")
    a = s._h_n[s._n >= 0][:12]
    b = np.array([st["coefficient"] for st in s._method_b_steps][:12])
    c = np.array(s._method_c_terms[:12])
    k = min(len(a), len(b), len(c))
    keep = np.abs(c[:k]) < s.CLAMP_VALUE          # Method A's plot is clipped for display
    assert np.allclose(a[:k][keep], b[:k][keep], atol=1e-9), preset
    assert np.allclose(a[:k][keep], c[:k][keep], atol=1e-9), preset


def test_repeated_pole_steps_name_the_squared_term():
    steps = {st["step"]: st for st in sim_for("example_3", "causal")._solution_steps}
    assert "(1 − 0.5·z⁻¹)²" in steps[2]["equation"]
    assert "(n+1)·(0.5)ⁿ·u[n]" in steps[4]["equation"]
