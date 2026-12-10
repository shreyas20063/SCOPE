"""z_transform_roc convergence panel: partial sums Σ x[n]·z₀⁻ⁿ at
z₀ = e^{jπ/4} and the closed form H(z₀) they should approach."""
import numpy as np
import pytest

from simulations.z_transform_roc import ZTransformROCSimulator

Z0 = np.exp(1j * np.pi / 4)


def conv(params):
    sim = ZTransformROCSimulator("z_transform_roc")
    sim.initialize({"show_convergence": True, "convergence_terms": 50, **params})
    return sim._convergence_data


@pytest.mark.parametrize("params,h_true", [
    ({"signal_family": "right_exponential", "pole_real": 0.7}, 1 / (1 - 0.7 / Z0)),
    ({"signal_family": "left_exponential", "pole_real": 1.5}, 1 / (1 - 1.5 / Z0)),
    ({"signal_family": "custom_rational", "custom_num_coeffs": "1, 2, 3",
      "custom_den_coeffs": "1, -0.5", "roc_selection": "auto_causal"},
     (1 + 2 / Z0 + 3 / Z0 ** 2) / (1 - 0.5 / Z0)),
])
def test_closed_form_is_h_at_z0(params, h_true):
    """BUG-228: H(z₀) was polyval(b, z₀)/polyval(a, z₀) on z⁻¹ coefficients:
    1/(z₀ − 0.7) instead of 1/(1 − 0.7z₀⁻¹)."""
    d = conv(params)
    assert abs(complex(d["closed_form_real"], d["closed_form_imag"]) - h_true) < 1e-9
