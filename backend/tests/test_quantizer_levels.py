"""BUG-170: an N-bit quantizer has exactly 2**N levels (O&S 4.8; noise D**2/12,
non-subtractive dither D**2/6, subtractive dither D**2/12)."""
import numpy as np
import pytest

from simulations.aliasing_quantization import AliasingQuantizationSimulator as S


@pytest.fixture(scope="module")
def sim():
    s = S("aliasing_quantization")
    s.initialize({})
    return s

@pytest.mark.parametrize("bits", [1, 2, 3, 4, 6, 8])
def test_quantizer_has_exactly_2_pow_n_symmetric_levels(bits):
    x = np.linspace(-1.0, 1.0, 50001)
    q = S._uniform_quantize(x, bits)
    levels = np.unique(np.round(q.astype(float), 9))
    step = 2.0 / 2 ** bits
    assert len(levels) == 2 ** bits
    assert levels.min() == pytest.approx(-1 + step / 2)
    assert levels.max() == pytest.approx(1 - step / 2)
    assert np.allclose(levels, -levels[::-1])
    # In range, the error never exceeds half a step
    assert np.max(np.abs(x - q)) <= step / 2 + 1e-6


def test_one_bit_quantizer_is_a_sign_quantizer():
    x = np.array([-0.9, -0.2, -1e-3, 1e-3, 0.2, 0.9])
    assert np.allclose(S._uniform_quantize(x, 1), 0.5 * np.sign(x))


def test_dither_noise_powers_match_theory():
    rng = np.random.default_rng(0)
    x = rng.uniform(-0.8, 0.8, 400_000).astype(np.float32)
    bits = 4
    step = 2.0 / 2 ** bits
    np.random.seed(1)
    e_std = x - S._uniform_quantize(x, bits)
    e_dit = x - S._dither_quantize(x, bits)
    e_rob = x - S._roberts_quantize(x, bits)
    assert np.var(e_std) == pytest.approx(step ** 2 / 12, rel=0.02)
    assert np.var(e_dit) == pytest.approx(step ** 2 / 6, rel=0.02)
    assert np.var(e_rob) == pytest.approx(step ** 2 / 12, rel=0.02)


def test_snr_one_bit_is_negative_not_zero(sim):
    sim.update_parameter("demo_mode", "quantization")
    sim.update_parameter("quant_method", "standard")
    st = sim.update_parameter("bit_depth", 1)
    assert st["metadata"]["levels"] == 2
    assert sim._snr_db < -3.0  # was exactly 0.0 dB (everything rounded to 0)


def test_roberts_snr_matches_uniform_noise_model(sim):
    sim.update_parameter("demo_mode", "quantization")
    sim.update_parameter("quant_method", "roberts")
    for bits in (1, 4, 8):
        np.random.seed(3)
        sim.update_parameter("bit_depth", bits)
        step = 2.0 / 2 ** bits
        p_signal = float(np.mean(sim._audio.astype(float) ** 2))
        expected = 10 * np.log10(p_signal / (step ** 2 / 12))
        assert sim._snr_db == pytest.approx(expected, abs=0.25)


