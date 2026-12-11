"""BUG-258: the square test signal was sign(sin(2π·440t)) sampled at 16 kHz;
its harmonics above 8 kHz aliased into the band, so the spectrum showed lines
at 280, 600, 1160, … Hz between the odd harmonics. The band-limited square
must have energy only at odd multiples of 440 Hz."""
import numpy as np

from simulations.audio_freq_response import AudioFreqResponseSimulator


def test_square_has_only_odd_harmonics():
    sim = AudioFreqResponseSimulator("audio_freq_response")
    sim.initialize({"signal_type": "square"})
    sim._compute()
    x = sim._input_signal
    fs = sim.SAMPLE_RATE
    X = np.abs(np.fft.rfft(x)) * 2 / len(x)          # 0.2 s → 5 Hz bins, 440 on-bin
    f = np.fft.rfftfreq(len(x), 1 / fs)
    odd = np.zeros_like(f, bool)
    for k in range(1, 40, 2):
        odd |= np.isclose(f, 440 * k)
    assert X[odd].max() > 1.2                          # fundamental 4/π
    assert X[~odd].max() < 1e-9                        # nothing between harmonics
    assert np.isclose(X[np.isclose(f, 440)][0], 4 / np.pi, rtol=1e-6)
