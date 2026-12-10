"""
Modulation Techniques Simulator - Web Version

Matches the PyQt5 desktop version exactly with:
- Real audio file support
- Three demo tabs: AM, FM/PM, FDM
- Audio playback (base64 encoded WAV)
- Matching controls and visualization

Based on: modulation_techniques/gui/demos/am.py, fm.py, fdm.py
"""

import numpy as np
import scipy.signal as signal
from scipy.io import wavfile
from typing import Any, Dict, List, Optional
import io
import base64
import os
from .base_simulator import BaseSimulator


class ModulationTechniquesSimulator(BaseSimulator):
    """
    Modulation Techniques simulation matching PyQt5 version.

    Three demo modes:
    - AM: Amplitude Modulation (DSB-SC, AM+Carrier, Envelope)
    - FM/PM: Frequency and Phase Modulation
    - FDM: Frequency Division Multiplexing
    """

    # Configuration matching PyQt5
    SAMPLE_RATE = 44100
    AM_DURATION = 2.5  # seconds
    FM_DURATION = 2.5
    FDM_DURATION = 3.0
    DISPLAY_SAMPLES = 2000  # Samples to show in time domain plots

    # Colors matching PyQt5 COLORS dict
    COLORS = {
        "accent": "#2563EB",      # Blue
        "success": "#16A34A",      # Green
        "warning": "#CA8A04",      # Orange/Amber
        "danger": "#DC2626",       # Red
        "text_secondary": "#475569",
        "purple": "#8b5cf6",
    }

    # Parameter schema - defines all controls
    PARAMETER_SCHEMA = {
        "demo_mode": {
            "type": "select",
            "label": "Demo Mode",
            "options": [
                {"value": "am", "label": "Amplitude Modulation"},
                {"value": "fm_pm", "label": "Frequency & Phase Modulation"},
                {"value": "fdm", "label": "Frequency Division Multiplexing"},
            ],
            "default": "am",
            "group": "Mode",
        },
        # AM Controls
        "am_carrier_freq": {
            "type": "slider",
            "label": "Carrier Frequency",
            "min": 1,
            "max": 20,
            "step": 1,
            "default": 5,
            "unit": "kHz",
            "group": "AM Controls",
        },
        "am_carrier_dc": {
            "type": "slider",
            "label": "Carrier DC Offset",
            "min": 0.0,
            "max": 2.0,
            "step": 0.1,
            "default": 1.2,
            "unit": "",
            "group": "AM Controls",
        },
        "am_mode": {
            "type": "select",
            "label": "AM Mode",
            "options": [
                {"value": "dsb_sc", "label": "DSB-SC"},
                {"value": "am_carrier", "label": "AM+Carrier"},
                {"value": "envelope", "label": "Envelope"},
            ],
            "default": "dsb_sc",
            "group": "AM Controls",
        },
        # FM/PM Controls
        "fm_carrier_freq": {
            "type": "slider",
            "label": "Carrier Frequency",
            "min": 5,
            "max": 25,
            "step": 1,
            "default": 10,
            "unit": "kHz",
            "group": "FM/PM Controls",
        },
        "fm_deviation": {
            "type": "slider",
            "label": "Frequency Deviation (FM)",
            "min": 50,
            "max": 5000,
            "step": 50,
            "default": 1200,
            "unit": "Hz",
            "group": "FM/PM Controls",
        },
        "pm_sensitivity": {
            "type": "slider",
            "label": "Phase Sensitivity (PM)",
            "min": 0.2,
            "max": 10.0,
            "step": 0.1,
            "default": 1.2,
            "unit": "rad",
            "group": "FM/PM Controls",
        },
        "fm_pm_mode": {
            "type": "select",
            "label": "Modulation Type",
            "options": [
                {"value": "fm", "label": "FM (Frequency)"},
                {"value": "pm", "label": "PM (Phase)"},
            ],
            "default": "fm",
            "group": "FM/PM Controls",
        },
        # FDM Controls
        "fdm_channels": {
            "type": "slider",
            "label": "Number of Channels",
            "min": 1,
            "max": 5,
            "step": 1,
            "default": 3,
            "unit": "",
            "group": "FDM Controls",
        },
        "fdm_demod_channel": {
            "type": "slider",
            "label": "Demodulate Channel",
            "min": 1,
            "max": 5,
            "step": 1,
            "default": 1,
            "unit": "",
            "group": "FDM Controls",
        },
        "fdm_spacing": {
            "type": "slider",
            "label": "Channel Spacing",
            "min": 5,
            "max": 30,
            "step": 1,
            "default": 10,
            "unit": "kHz",
            "group": "FDM Controls",
        },
    }

    DEFAULT_PARAMS = {
        "demo_mode": "am",
        # AM
        "am_carrier_freq": 5,
        "am_carrier_dc": 1.2,
        "am_mode": "dsb_sc",
        # FM/PM
        "fm_carrier_freq": 10,
        "fm_deviation": 1200,
        "pm_sensitivity": 1.2,
        "fm_pm_mode": "fm",
        # FDM
        "fdm_channels": 3,
        "fdm_demod_channel": 1,
        "fdm_spacing": 10,
    }

    HUB_SLOTS = []

    def __init__(self, simulation_id: str):
        super().__init__(simulation_id)
        self._audio = None
        self._audio_norm = None
        self._time = None
        self._original_sr = self.SAMPLE_RATE

        # AM state
        self._am_modulated = None
        self._am_recovered = None

        # FM/PM state
        self._fm_modulated = None
        self._fm_recovered = None
        self._fm_inst_freq = None
        self._bw_hz = None

        # FDM state
        self._fdm_multiplexed = None
        self._fdm_demodulated = None
        self._fdm_carrier_freqs = []

        # Internal (oversampled) rate, BUG-191
        self._k = 1
        self._fs_sim = self.SAMPLE_RATE
        self._t_sim = None
        self._am_modulated_sim = None
        self._fm_modulated_sim = None
        self._fdm_multiplexed_sim = None
        self._peak_dev_hz = 0.0

    def initialize(self, params: Optional[Dict[str, Any]] = None) -> None:
        """Initialize simulation with parameters."""
        self.parameters = self.DEFAULT_PARAMS.copy()
        if params:
            for name, value in params.items():
                if name in self.parameters:
                    self.parameters[name] = self._validate_param(name, value)

        self._load_audio()
        self._initialized = True
        self._compute()

    def _load_audio(self) -> None:
        """Load audio file from assets."""
        audio_path = os.path.join(
            os.path.dirname(__file__),
            "..", "assets", "audio_sample.wav"
        )

        try:
            if os.path.exists(audio_path):
                sr, audio = wavfile.read(audio_path)
                self._original_sr = sr

                # Convert to float64 normalized to [-1, 1]
                if audio.dtype == np.int16:
                    audio = audio.astype(np.float64) / 32768.0
                elif audio.dtype == np.int32:
                    audio = audio.astype(np.float64) / 2147483648.0
                elif audio.dtype == np.uint8:
                    audio = (audio.astype(np.float64) - 128) / 128.0
                else:
                    audio = audio.astype(np.float64)

                # Convert stereo to mono
                if len(audio.shape) > 1:
                    audio = np.mean(audio, axis=1)

                self._audio = audio
            else:
                # Generate synthetic audio if file not found
                self._generate_synthetic_audio()
        except Exception as e:
            print(f"Error loading audio: {e}")
            self._generate_synthetic_audio()

    def _generate_synthetic_audio(self) -> None:
        """Generate synthetic audio signal."""
        duration = 3.0
        t = np.linspace(0, duration, int(self._original_sr * duration))
        # Composite tone: A4 + A5
        self._audio = 0.3 * np.sin(2 * np.pi * 440 * t) + 0.2 * np.sin(2 * np.pi * 880 * t)

    def update_parameter(self, name: str, value: Any) -> Dict[str, Any]:
        """Update a single parameter and recompute."""
        if name in self.parameters:
            self.parameters[name] = self._validate_param(name, value)
            self._compute()
        return self.get_state()

    def reset(self) -> Dict[str, Any]:
        """Reset simulation to default parameters."""
        self.parameters = self.DEFAULT_PARAMS.copy()
        self._initialized = True
        self._compute()
        return self.get_state()

    def _compute(self) -> None:
        """Compute based on current demo mode."""
        demo_mode = self.parameters["demo_mode"]

        if demo_mode == "am":
            self._compute_am()
        elif demo_mode == "fm_pm":
            self._compute_fm_pm()
        elif demo_mode == "fdm":
            self._compute_fdm()

    # Message bandwidth used to size the internal sample rate: 99.9 % of the
    # audio sample's energy lies below 6 kHz.
    MESSAGE_BW_HZ = 6000
    # Internal Nyquist must clear the top of the transmitted band by this factor.
    OVERSAMPLE_MARGIN = 1.2
    # Receiver low-pass (the message bandwidth the demodulators keep).
    RECEIVER_CUTOFF_HZ = 5000

    def _load_segment(self, duration_s: float) -> np.ndarray:
        """Peak-normalised message at the audio rate; sets self._time."""
        duration = min(duration_s, len(self._audio) / self._original_sr)
        n = int(duration * self._original_sr)
        audio = self._audio[:n].copy()
        self._time = np.arange(n) / self._original_sr
        self._audio_norm = audio / (np.max(np.abs(audio)) + 1e-10)
        return self._audio_norm

    def _oversample(self, audio_norm: np.ndarray, f_top_hz: float) -> np.ndarray:
        """Message at an internal rate high enough for a band reaching f_top_hz.

        The audio is sampled at 44.1 kHz, but carriers (up to 25 kHz) and FDM
        bands (up to ~130 kHz) are not audio: simulated at the audio rate they
        aliased, and the UI showed the artefacts as modulation behaviour
        (BUG-191: default FDM channels 2-3 recovered at 0.84 correlation). The
        signals are now simulated at K x the audio rate, the smallest K whose
        Nyquist clears f_top_hz by OVERSAMPLE_MARGIN (K = 1 when the audio rate
        already suffices). Sets self._k, self._fs_sim and self._t_sim.
        """
        fs = self._original_sr
        k = max(1, int(np.ceil(2 * self.OVERSAMPLE_MARGIN * f_top_hz / fs)))
        self._k = k
        self._fs_sim = fs * k
        msg = audio_norm if k == 1 else signal.resample_poly(audio_norm, k, 1)
        self._t_sim = np.arange(len(msg)) / self._fs_sim
        return msg

    def _to_audio_rate(self, sig: np.ndarray) -> np.ndarray:
        """Internal-rate signal back at the audio rate (anti-aliased: content
        above 22.05 kHz is removed, as a 44.1 kHz recorder would)."""
        if self._k == 1:
            return sig
        return signal.resample_poly(sig, 1, self._k, padtype="line")

    def _lowpass(self, sig: np.ndarray, order: int, fs: Optional[float] = None) -> np.ndarray:
        """Zero-phase Butterworth receiver low-pass at 5 kHz, at sample rate fs.

        Mirror ("even") padding over ~23 ms. filtfilt's default odd padding of
        18 samples left an edge transient as large as the carrier DC, and since
        every recovered signal is peak-normalised, that transient set the
        scale: AM+Carrier was drawn at 65 % and FDM at 72-80 % of its true
        amplitude (BUG-192).
        """
        fs = self._original_sr if fs is None else fs
        nyq = fs / 2.0
        cutoff = min(self.RECEIVER_CUTOFF_HZ, 0.9 * self._original_sr / 2.0)
        sos = signal.butter(order, min(0.99, cutoff / nyq), btype="low", output="sos")
        padlen = min(len(sig) - 1, int(round(1000 * fs / self._original_sr)))
        return signal.sosfiltfilt(sos, sig, padtype="even", padlen=padlen)

    @staticmethod
    def _peak_normalise(sig: np.ndarray) -> np.ndarray:
        return sig / (np.max(np.abs(sig)) + 1e-10)

    # =========================================================================
    # AM Computation (matching am.py)
    # =========================================================================

    def _compute_am(self) -> None:
        """Compute AM modulation and demodulation."""
        audio_norm = self._load_segment(self.AM_DURATION)

        fc_hz = self.parameters["am_carrier_freq"] * 1000
        carrier_dc = self.parameters["am_carrier_dc"]
        am_mode = self.parameters["am_mode"]

        msg = self._oversample(audio_norm, fc_hz + self.MESSAGE_BW_HZ)
        carrier = np.cos(2 * np.pi * fc_hz * self._t_sim)

        # Modulation
        if am_mode == "dsb_sc":
            modulated = msg * carrier
        else:
            modulated = (msg + carrier_dc) * carrier

        # Demodulation
        if am_mode == "envelope":
            # Envelope detection using Hilbert transform
            recovered = np.abs(signal.hilbert(modulated)) - carrier_dc
        else:
            # Synchronous demodulation
            recovered = self._lowpass(modulated * carrier, order=6, fs=self._fs_sim) * 2
            if am_mode == "am_carrier":
                # The detector returns m(t) + A; a receiver's DC block removes
                # the carrier term, as the envelope branch does (BUG-192).
                recovered = recovered - carrier_dc

        self._am_modulated_sim = modulated
        self._am_modulated = self._to_audio_rate(modulated)
        self._am_recovered = self._peak_normalise(self._to_audio_rate(recovered))

    # =========================================================================
    # FM/PM Computation (matching fm.py)
    # =========================================================================

    def _compute_fm_pm(self) -> None:
        """Compute FM or PM modulation and demodulation."""
        audio_norm = self._load_segment(self.FM_DURATION)

        fc_hz = self.parameters["fm_carrier_freq"] * 1000
        fm_pm_mode = self.parameters["fm_pm_mode"]
        fs = self._original_sr

        # Peak frequency deviation: kf for FM (|m| <= 1); kp max|m'| / 2 pi for PM.
        if fm_pm_mode == "fm":
            peak_dev = float(self.parameters["fm_deviation"])
        else:
            slope = np.max(np.abs(np.gradient(audio_norm) * fs))
            peak_dev = float(self.parameters["pm_sensitivity"] * slope / (2 * np.pi))
        self._peak_dev_hz = peak_dev

        msg = self._oversample(audio_norm, fc_hz + peak_dev + self.MESSAGE_BW_HZ)
        t = self._t_sim
        dt = 1.0 / self._fs_sim

        if fm_pm_mode == "fm":
            # FM: phase is integral of message
            kf = self.parameters["fm_deviation"]
            modulated = np.cos(2 * np.pi * (fc_hz * t + kf * np.cumsum(msg) * dt))
        else:
            # PM: phase is proportional to message
            kp = self.parameters["pm_sensitivity"]
            modulated = np.cos(2 * np.pi * fc_hz * t + kp * msg)

        # Demodulation from the analytic signal's phase
        inst_phase = np.unwrap(np.angle(signal.hilbert(modulated)))
        inst_freq = np.gradient(inst_phase, dt) / (2 * np.pi)
        if fm_pm_mode == "fm":
            recovered = (inst_freq - fc_hz) / kf
        else:
            recovered = (inst_phase - 2 * np.pi * fc_hz * t) / kp

        recovered = self._lowpass(recovered, order=5, fs=self._fs_sim)

        self._fm_modulated_sim = modulated
        self._fm_modulated = self._to_audio_rate(modulated)
        self._fm_inst_freq = self._to_audio_rate(inst_freq)
        self._fm_recovered = self._peak_normalise(self._to_audio_rate(recovered))

        # Transmission bandwidth, Carson's rule 2 (peak deviation + W), W = 5 kHz.
        # (PM previously used 2W(1 + kp), valid only for a single tone at W.)
        self._bw_hz = 2 * (peak_dev + self.RECEIVER_CUTOFF_HZ)

    # =========================================================================
    # FDM Computation (matching fdm.py)
    # =========================================================================

    def _compute_fdm(self) -> None:
        """Compute Frequency Division Multiplexing."""
        audio_norm = self._load_segment(self.FDM_DURATION)

        n_channels = int(self.parameters["fdm_channels"])
        spacing_hz = self.parameters["fdm_spacing"] * 1000
        base_freq = 5000  # 5 kHz base

        # Calculate carrier frequencies
        self._fdm_carrier_freqs = [base_freq + i * spacing_hz for i in range(n_channels)]

        msg = self._oversample(audio_norm, max(self._fdm_carrier_freqs) + self.MESSAGE_BW_HZ)
        t = self._t_sim

        # Create multiplexed signal (matching PyQt5 fdm.py logic)
        channels = []
        for i in range(n_channels):
            # Shift calculation matching PyQt5: idx * len / (num_channels * 2)
            shift_samples = int(i * len(audio_norm) / max(n_channels * 2, 1))
            shifted = self._peak_normalise(np.roll(msg, shift_samples * self._k))
            channels.append(shifted * np.cos(2 * np.pi * self._fdm_carrier_freqs[i] * t))

        multiplexed = np.sum(channels, axis=0) / max(n_channels, 1)

        # Demodulate selected channel. Clamp the stored value too, so the
        # slider shows the channel actually demodulated (BUG-193).
        if self.parameters["fdm_demod_channel"] > n_channels:
            self.parameters["fdm_demod_channel"] = n_channels
        demod_fc = self._fdm_carrier_freqs[int(self.parameters["fdm_demod_channel"]) - 1]

        # Synchronous demodulation with the 5 kHz receiver low-pass
        product = multiplexed * np.cos(2 * np.pi * demod_fc * t)
        demod = self._lowpass(product, order=6, fs=self._fs_sim) * 2

        self._fdm_multiplexed_sim = multiplexed
        self._fdm_multiplexed = self._to_audio_rate(multiplexed)
        self._fdm_demodulated = self._peak_normalise(self._to_audio_rate(demod))

    # =========================================================================
    # Audio encoding for web playback
    # =========================================================================

    def _encode_audio_base64(self, audio: np.ndarray, gain: float = 1.0,
                             peak: Optional[float] = None) -> str:
        """Convert audio array to base64 WAV string.

        peak: full-band peak to scale against (default: the signal's own).
        A modulated signal decimated to 44.1 kHz keeps only its audible part;
        scaling that by the full-band peak leaves an ultrasonic carrier silent
        instead of amplifying the anti-alias filter's residue to full scale.
        """
        audio_gained = audio * gain
        scale = np.max(np.abs(audio_gained)) if peak is None else peak * gain
        audio_norm = np.clip(audio_gained / (scale + 1e-10), -1.0, 1.0)
        audio_int16 = (audio_norm * 32767).astype(np.int16)

        buffer = io.BytesIO()
        wavfile.write(buffer, self._original_sr, audio_int16)
        buffer.seek(0)
        return f"data:audio/wav;base64,{base64.b64encode(buffer.read()).decode()}"

    # =========================================================================
    # Plot generation
    # =========================================================================

    def _display_segment(self):
        """Return (seg slice, t_seg_ms) for the centred display window."""
        length = len(self._audio_norm)
        seg_start = length // 4
        seg_end = min(seg_start + self.DISPLAY_SAMPLES, length)
        seg = slice(seg_start, seg_end)
        t_seg = self._time[seg] * 1000  # Convert to ms
        return seg, t_seg

    def _sim_trace(self, sig_sim, seg, name, color, width):
        """Display window of an internal-rate signal on the audio-rate time axis.

        K = 1: the samples themselves. K > 1: the minimum and maximum of each
        K-sample bucket (an oscilloscope's peak detect), so a carrier above the
        audio Nyquist is drawn as its true envelope, not an aliased waveform.
        """
        t_ms = self._time[seg] * 1000
        if self._k == 1:
            return self._line_trace(t_ms.tolist(), sig_sim[seg].tolist(), name, color, width)
        block = sig_sim[seg.start * self._k:seg.stop * self._k].reshape(-1, self._k)
        y = np.empty(2 * len(block))
        y[0::2] = block.min(axis=1)
        y[1::2] = block.max(axis=1)
        return self._line_trace(np.repeat(t_ms, 2).tolist(), y.tolist(), name, color, width)

    @staticmethod
    def _line_trace(x, y, name, color, width, dash=None, showlegend=None):
        """Build a Plotly line-scatter trace dict."""
        line = {"color": color, "width": width}
        if dash is not None:
            line["dash"] = dash
        trace = {
            "x": x,
            "y": y,
            "type": "scatter",
            "mode": "lines",
            "name": name,
            "line": line,
        }
        if showlegend is not None:
            trace["showlegend"] = showlegend
        return trace

    def _spectrum_plot(self, plot_id, title, sig, xrange, shapes_fn=None):
        """Welch PSD (dB) plot: welch → 10·log10 → base layout + xaxis + shapes."""
        # sig is at the internal rate: the spectrum reaches its Nyquist (BUG-191)
        freqs, psd = signal.welch(sig, self._fs_sim, nperseg=min(4096 * self._k, len(sig)))
        psd_db = 10 * np.log10(psd + 1e-12)

        layout = {
            **self._get_plot_layout("Frequency (kHz)", "Power (dB)"),
            "xaxis": {
                "title": "Frequency (kHz)",
                "range": xrange,
                "showgrid": True,
                "gridcolor": "rgba(148, 163, 184, 0.15)",
            },
        }
        if shapes_fn is not None:
            layout["shapes"] = shapes_fn(psd_db)

        return {
            "id": plot_id,
            "title": title,
            "data": [self._line_trace(
                (freqs / 1000).tolist(), psd_db.tolist(),
                "PSD", self.COLORS["warning"], 1.5,
            )],
            "layout": layout,
        }

    def get_plots(self) -> List[Dict[str, Any]]:
        """Generate plots based on current demo mode."""
        if not self._initialized:
            self.initialize()

        demo_mode = self.parameters["demo_mode"]

        if demo_mode == "am":
            return self._get_am_plots()
        elif demo_mode == "fm_pm":
            return self._get_fm_pm_plots()
        elif demo_mode == "fdm":
            return self._get_fdm_plots()

        return []

    def _get_am_plots(self) -> List[Dict[str, Any]]:
        """Generate AM demo plots (4 subplots like PyQt5)."""
        plots = []

        seg, t_seg = self._display_segment()

        fc_hz = self.parameters["am_carrier_freq"] * 1000
        am_mode = self.parameters["am_mode"]
        carrier_dc = self.parameters["am_carrier_dc"]

        t_ms = t_seg.tolist()

        # Plot 1: Message Signal
        plots.append({
            "id": "am_message",
            "title": "Message Signal x(t)",
            "data": [self._line_trace(
                t_ms, self._audio_norm[seg].tolist(),
                "Message", self.COLORS["accent"], 1.5,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 2: Modulated Signal
        mode_label = {"dsb_sc": "DSB-SC", "am_carrier": "AM+Carrier", "envelope": "Envelope"}
        mod_data = [self._sim_trace(
            self._am_modulated_sim, seg, "Modulated", self.COLORS["danger"], 1,
        )]

        # Add envelope for non-DSB-SC modes
        if am_mode != "dsb_sc":
            env = (self._audio_norm + carrier_dc)[seg]
            mod_data.extend([
                self._line_trace(
                    t_ms, env.tolist(),
                    "Envelope", self.COLORS["success"], 1.2,
                ),
                self._line_trace(
                    t_ms, (-env).tolist(),
                    "-Envelope", self.COLORS["success"], 1.2, showlegend=False,
                ),
            ])

        plots.append({
            "id": "am_modulated",
            "title": f"{mode_label.get(am_mode, am_mode)} Modulated (fc={fc_hz/1000:.0f} kHz)",
            "data": mod_data,
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 3: Recovered Signal
        method = "Envelope" if am_mode == "envelope" else "Synchronous"
        plots.append({
            "id": "am_recovered",
            "title": f"Recovered Signal ({method} demod)",
            "data": [self._line_trace(
                t_ms, self._am_recovered[seg].tolist(),
                "Recovered", self.COLORS["success"], 1.5,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 4: Spectrum
        def _am_shapes(psd_db):
            return [{
                "type": "line",
                "x0": fc_hz / 1000, "x1": fc_hz / 1000,
                "y0": float(psd_db.min() - 10), "y1": float(psd_db.max() + 5),
                "line": {"color": self.COLORS["danger"], "width": 2, "dash": "dash"},
            }]

        plots.append(self._spectrum_plot(
            "am_spectrum", "Spectrum", self._am_modulated_sim,
            [0, max(25, (fc_hz + 10000) / 1000)], _am_shapes,
        ))

        return plots

    def _get_fm_pm_plots(self) -> List[Dict[str, Any]]:
        """Generate FM/PM demo plots (5 subplots like PyQt5)."""
        plots = []

        seg, t_seg = self._display_segment()

        fc_hz = self.parameters["fm_carrier_freq"] * 1000
        fm_pm_mode = self.parameters["fm_pm_mode"]
        t_ms = t_seg.tolist()

        # Plot 1: Message Signal
        plots.append({
            "id": "fm_message",
            "title": "Message Signal x(t)",
            "data": [self._line_trace(
                t_ms, self._audio_norm[seg].tolist(),
                "Message", self.COLORS["accent"], 1.5,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 2: Modulated Signal
        if fm_pm_mode == "fm":
            title = f"FM Signal (fc={fc_hz/1000:.0f} kHz, Δf={self.parameters['fm_deviation']} Hz)"
        else:
            title = f"PM Signal (fc={fc_hz/1000:.0f} kHz, kp={self.parameters['pm_sensitivity']:.1f} rad)"

        plots.append({
            "id": "fm_modulated",
            "title": title,
            "data": [self._sim_trace(
                self._fm_modulated_sim, seg, "Modulated", self.COLORS["danger"], 1,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 3: Instantaneous Frequency
        inst_freq_khz = self._fm_inst_freq[seg] / 1000
        plots.append({
            "id": "fm_inst_freq",
            "title": "Instantaneous Frequency",
            "data": [
                self._line_trace(
                    t_ms, inst_freq_khz.tolist(),
                    "Inst. Freq", self.COLORS["purple"], 1.5,
                ),
                self._line_trace(
                    [t_seg[0], t_seg[-1]], [fc_hz / 1000, fc_hz / 1000],
                    "Carrier", self.COLORS["danger"], 1, dash="dash",
                ),
            ],
            "layout": self._get_plot_layout("Time (ms)", "Frequency (kHz)"),
        })

        # Plot 4: Recovered Signal
        plots.append({
            "id": "fm_recovered",
            "title": "Recovered Baseband",
            "data": [self._line_trace(
                t_ms, self._fm_recovered[seg].tolist(),
                "Recovered", self.COLORS["success"], 1.5,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 5: Spectrum
        # Carson's rule bandwidth (computed in _compute_fm_pm)
        bw_text = f"Carson BW ≈ {self._bw_hz/1000:.1f} kHz"

        plots.append(self._spectrum_plot(
            "fm_spectrum", f"Spectrum | {bw_text}", self._fm_modulated_sim,
            [0, max(30, (fc_hz + self._peak_dev_hz + 10000) / 1000)],
        ))

        return plots

    def _get_fdm_plots(self) -> List[Dict[str, Any]]:
        """Generate FDM demo plots (3 subplots like PyQt5)."""
        plots = []

        seg, t_seg = self._display_segment()

        n_channels = int(self.parameters["fdm_channels"])
        demod_channel = int(min(self.parameters["fdm_demod_channel"], n_channels))
        t_ms = t_seg.tolist()

        # Plot 1: Multiplexed Signal
        plots.append({
            "id": "fdm_multiplexed",
            "title": f"Multiplexed Signal ({n_channels} channel{'s' if n_channels != 1 else ''})",
            "data": [self._sim_trace(
                self._fdm_multiplexed_sim, seg, "Multiplexed", self.COLORS["warning"], 1,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        # Plot 2: Spectrum with channel markers
        def _fdm_shapes(psd_db):
            y0 = float(psd_db.min() - 10)
            y1 = float(psd_db.max() + 5)
            shapes = []
            for i, fc in enumerate(self._fdm_carrier_freqs):
                selected = i == demod_channel - 1
                color = self.COLORS["accent"] if selected else self.COLORS["text_secondary"]
                shapes.append({
                    "type": "line",
                    "x0": fc / 1000, "x1": fc / 1000,
                    "y0": y0, "y1": y1,
                    "line": {"color": color, "width": 2 if selected else 1, "dash": "dash"},
                })
            return shapes

        fdm_xrange = [0, max(fc / 1000 for fc in self._fdm_carrier_freqs) + 10]
        plots.append(self._spectrum_plot(
            "fdm_spectrum", f"Spectrum (Channel {demod_channel} selected)",
            self._fdm_multiplexed_sim, fdm_xrange, _fdm_shapes,
        ))

        # Plot 3: Demodulated Channel
        plots.append({
            "id": "fdm_demodulated",
            "title": f"Demodulated Channel {demod_channel}",
            "data": [self._line_trace(
                t_ms, self._fdm_demodulated[seg].tolist(),
                "Demodulated", self.COLORS["success"], 1.5,
            )],
            "layout": self._get_plot_layout("Time (ms)", "Amplitude"),
        })

        return plots

    def _get_plot_layout(self, x_title: str, y_title: str) -> Dict[str, Any]:
        """Get standard plot layout."""
        return {
            "xaxis": {
                "title": x_title,
                "showgrid": True,
                "gridcolor": "rgba(148, 163, 184, 0.15)",
                "zeroline": True,
                "zerolinecolor": "rgba(148, 163, 184, 0.3)",
            },
            "yaxis": {
                "title": y_title,
                "showgrid": True,
                "gridcolor": "rgba(148, 163, 184, 0.15)",
            },
            "margin": {"l": 50, "r": 20, "t": 40, "b": 40},
            "height": 180,
            "paper_bgcolor": "rgba(0,0,0,0)",
            "plot_bgcolor": "rgba(15, 23, 42, 0.5)",
            "font": {"color": "#e2e8f0", "size": 11},
        }

    # =========================================================================
    # State and metadata
    # =========================================================================

    def get_state(self) -> Dict[str, Any]:
        """Return current simulation state with visualization data."""
        state = super().get_state()

        demo_mode = self.parameters["demo_mode"]

        # Build audio playback data
        audio_data = self._build_audio_data()

        # Build system info for info panel
        system_info = self._build_system_info()

        state["metadata"] = {
            "simulation_type": "modulation_techniques",
            "hub_slots": self.HUB_SLOTS,
            "hub_domain": self.HUB_DOMAIN,
            "hub_dimensions": self.HUB_DIMENSIONS,
            "has_custom_viewer": True,
            "sticky_controls": True,
            "demo_mode": demo_mode,
            "audio_data": audio_data,
            "system_info": system_info,
        }

        return state

    def _build_audio_data(self) -> Dict[str, Any]:
        """Build audio playback data based on demo mode."""
        demo_mode = self.parameters["demo_mode"]

        if demo_mode == "am":
            return {
                "original": self._encode_audio_base64(self._audio_norm, gain=1.0),
                "modulated": self._encode_audio_base64(
                    self._am_modulated, gain=0.35, peak=np.max(np.abs(self._am_modulated_sim))),
                "recovered": self._encode_audio_base64(self._am_recovered, gain=0.9),
            }
        elif demo_mode == "fm_pm":
            return {
                "original": self._encode_audio_base64(self._audio_norm, gain=1.0),
                "modulated": self._encode_audio_base64(
                    self._fm_modulated, gain=0.25, peak=np.max(np.abs(self._fm_modulated_sim))),
                "recovered": self._encode_audio_base64(self._fm_recovered, gain=0.9),
            }
        elif demo_mode == "fdm":
            return {
                "multiplexed": self._encode_audio_base64(
                    self._fdm_multiplexed, gain=0.35, peak=np.max(np.abs(self._fdm_multiplexed_sim))),
                "demodulated": self._encode_audio_base64(self._fdm_demodulated, gain=1.0),
            }

        return {}

    def _rate_label(self) -> str:
        if self._k == 1:
            return f"{self._original_sr} Hz"
        return f"{self._fs_sim} Hz ({self._k}x oversampled; audio {self._original_sr} Hz)"

    def _build_system_info(self) -> Dict[str, Any]:
        """Build system info for display."""
        demo_mode = self.parameters["demo_mode"]

        if demo_mode == "am":
            am_mode = self.parameters["am_mode"]
            mode_label = {"dsb_sc": "DSB-SC", "am_carrier": "AM+Carrier", "envelope": "Envelope"}
            return {
                "mode": "Amplitude Modulation",
                "am_type": mode_label.get(am_mode, am_mode),
                "carrier_freq": f"{self.parameters['am_carrier_freq']} kHz",
                "carrier_dc": f"{self.parameters['am_carrier_dc']:.2f}",
                "sample_rate": self._rate_label(),
                "duration": f"{self.AM_DURATION:.1f}s",
            }
        elif demo_mode == "fm_pm":
            fm_pm_mode = self.parameters["fm_pm_mode"]
            if fm_pm_mode == "fm":
                return {
                    "mode": "Frequency Modulation",
                    "carrier_freq": f"{self.parameters['fm_carrier_freq']} kHz",
                    "freq_deviation": f"{self.parameters['fm_deviation']} Hz",
                    "carson_bw": f"{2 * (self.parameters['fm_deviation'] + 5000) / 1000:.1f} kHz",
                    "sample_rate": self._rate_label(),
                }
            else:
                return {
                    "mode": "Phase Modulation",
                    "carrier_freq": f"{self.parameters['fm_carrier_freq']} kHz",
                    "phase_sensitivity": f"{self.parameters['pm_sensitivity']:.1f} rad",
                    "peak_deviation": f"{self._peak_dev_hz:.0f} Hz",
                    "carson_bw": f"{self._bw_hz / 1000:.1f} kHz",
                    "sample_rate": self._rate_label(),
                }
        elif demo_mode == "fdm":
            return {
                "mode": "Frequency Division Multiplexing",
                "channels": self.parameters["fdm_channels"],
                "spacing": f"{self.parameters['fdm_spacing']} kHz",
                "demod_channel": self.parameters["fdm_demod_channel"],
                "carrier_freqs": ", ".join([f"{fc/1000:.0f}" for fc in self._fdm_carrier_freqs]) + " kHz",
                "sample_rate": self._rate_label(),
            }

        return {}
