"""BUG-268: wrapped phase hid the phase crossover, so the gain margin showed
"— dB" for G = 1/(s(s+1)(s+4)) (true GM = 20 → 26.02 dB at ω = 2)."""
import math

import pytest

from simulations.root_locus import RootLocusSimulator


def _margins(num, den, K):
    sim = RootLocusSimulator("root_locus")
    sim.initialize({"preset": "custom", "num_coeffs": num, "den_coeffs": den, "gain_K": K})
    return sim._compute_margins(K)


@pytest.mark.parametrize("K,gm_db,pm", [
    (1.0, 20 * math.log10(20), 72.9),     # stable: GM 26.02 dB, PM 72.9°
    (20.0, 0.0, 0.0),                     # on the jω axis
    (40.0, -20 * math.log10(2), None),    # unstable: GM −6.02 dB, PM < 0
])
def test_third_order_type1_margins(K, gm_db, pm):
    m = _margins("1", "1, 5, 4, 0", K)
    assert m["gain_margin_db"] == pytest.approx(gm_db, abs=0.05)
    assert m["gain_margin_freq"] == pytest.approx(2.0, abs=0.01)
    if pm is None:
        assert m["phase_margin_deg"] < 0
    else:
        assert m["phase_margin_deg"] == pytest.approx(pm, abs=0.3)


def test_double_integrator_with_lead_has_positive_pm():
    # G = (s+1)/(s²(s+10)), K = 10: phase starts at −180°, lead lifts it
    m = _margins("1, 1", "1, 10, 0, 0", 10.0)
    w = m["phase_margin_freq"]
    ph = -180 + math.degrees(math.atan(w)) - math.degrees(math.atan(w / 10))
    assert m["phase_margin_deg"] == pytest.approx(180 + ph, abs=0.5)
    assert 0 < m["phase_margin_deg"] < 90
