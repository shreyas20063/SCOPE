"""
Second-Order System Response Simulator

Implements an interactive second-order system frequency response simulation with:
- Pole-Zero map in S-plane showing stability region
- System information panel (ω₀, Q, ζ, damping type, bandwidth)
- Bode magnitude and phase plots

Applicable to RLC circuits, mass-spring-damper systems, control systems, and more.
"""

import numpy as np
from typing import Any, Dict, List, Optional, Tuple
from .base_simulator import BaseSimulator


class SecondOrderSystemSimulator(BaseSimulator):
    """
    Second-Order System frequency response simulation.

    Parameters:
    - omega_0: Natural frequency (rad/s)
    - Q: Quality factor
    """

    # Configuration constants
    FREQ_RANGE = (-1.0, 4.0)  # Log scale: 0.1 to 10000 rad/s
    FREQ_POINTS = 2000

    # Fixed axis ranges (from original visuals.py)
    # Pole-zero frame in units of omega_0 (BUG-196): the omega_0 circle and the
    # underdamped poles always fit; Q moves the poles in a steady frame.
    POLE_ZERO_RADIUS = 1.3      # half-height, x omega_0
    POLE_ZERO_RHP = 0.3         # visible right half-plane, x omega_0
    BODE_MAG_X_RANGE = [0.1, 10000]
    BODE_MAG_Y_RANGE = [-80, 40]
    BODE_PHASE_Y_RANGE = [-200, 10]

    # Colors - Unified with DC Motor simulation
    POLE_COLOR = "#f87171"           # Coral red - poles marker
    OMEGA0_COLOR = "#fbbf24"         # Amber - ω₀ circle (natural frequency)
    RESPONSE_COLOR = "#22d3ee"       # Cyan - main response curve
    STABLE_REGION_COLOR = "#34d399"  # Emerald - stable region
    REFERENCE_COLOR = "#f472b6"      # Pink - reference lines
    IMAGINARY_AXIS_COLOR = "#a855f7" # Purple - stability boundary

    # Parameter schema - Q_slider uses 0-100 range with logarithmic mapping to Q 0.1-10
    # Slider 0-50% → Q 0.1 to 1 (low Q gets more resolution)
    # Slider 50-100% → Q 1 to 10 (high Q range)
    PARAMETER_SCHEMA = {
        "omega_0": {
            "type": "slider",
            "min": 1.0,
            "max": 100.0,
            "step": 0.5,
            "default": 10.0,
            "unit": "rad/s",
        },
        "Q_slider": {
            "type": "slider",
            "min": 0,
            "max": 100,
            "step": 1,
            "default": 50,
            "label": "Quality Factor Q (log: 0→0.1, 50→1, 100→10)",
            "display_transform": "q_log",
        },
    }

    DEFAULT_PARAMS = {
        "omega_0": 10.0,
        "Q_slider": 50,  # Maps to Q=1.0
    }

    HUB_SLOTS = ['control']

    HUB_PRODUCER_ONLY = True  # exports only; from_hub_data always returns False

    @staticmethod
    def _slider_to_Q(slider_value: float) -> float:
        """
        Transform slider value (0-100) to actual Q (0.1-10) using logarithmic mapping.
        Q = 10^((slider/50) - 1)
        - slider=0 → Q=0.1
        - slider=50 → Q=1.0
        - slider=100 → Q=10.0
        """
        # Clamp slider to valid range
        slider_value = max(0, min(100, slider_value))
        # Logarithmic mapping: Q = 10^((slider/50) - 1)
        Q = 10 ** ((slider_value / 50.0) - 1.0)
        return Q

    def __init__(self, simulation_id: str):
        super().__init__(simulation_id)
        self._poles = None
        self._damping_type = ""
        self._zeta = 0.0
        self._bandwidth = 0.0
        self._bandwidth_3db = 0.0
        self._resonant_freq = None
        self._is_underdamped = False
        self._peak_db = None
        self._omega = None
        self._magnitude_db = None
        self._phase_deg = None

    # =========================================================================
    # LIFECYCLE — thin, uniform: merge/validate → _compute → get_state
    # =========================================================================

    def initialize(self, params: Optional[Dict[str, Any]] = None) -> None:
        """Initialize simulation with parameters."""
        self.parameters = self.DEFAULT_PARAMS.copy()
        if params:
            for name, value in params.items():
                if name in self.parameters:
                    self.parameters[name] = self._validate_param(name, value)
        self._initialized = True
        self._compute()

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

    # =========================================================================
    # MATH — the ONLY place physics lives
    # =========================================================================

    def _compute(self) -> None:
        """Compute poles, damping classification, and Bode frequency response.

        Implements the standard second-order transfer function:
            H(s) = omega_0^2 / (s^2 + (omega_0/Q)*s + omega_0^2)

        Damping ratio zeta = 1/(2Q). Resonant peak exists when Q > 1/sqrt(2).

        Reference: Ogata, Modern Control Engineering, Sec. 3.6 (2nd-order systems).
        """
        omega_0 = self.parameters["omega_0"]
        Q = self._slider_to_Q(self.parameters["Q_slider"])

        # Analyze system characteristics
        self._analyze_system(omega_0, Q)

        # Compute frequency response
        self._compute_frequency_response(omega_0, Q)

    def _analyze_system(self, omega_0: float, Q: float) -> None:
        """Calculate poles, damping details, and derived metrics."""
        zeta = 1.0 / (2.0 * Q)
        self._zeta = zeta

        self._is_underdamped = Q > 0.5

        if self._is_underdamped:
            # Underdamped - complex conjugate poles
            real_part = -omega_0 * zeta
            imag_part = omega_0 * np.sqrt(max(0.0, 1.0 - zeta**2))
            self._poles = np.array([
                complex(real_part, imag_part),
                complex(real_part, -imag_part)
            ])
            self._damping_type = "Underdamped (Complex Conjugate Poles)"
        elif np.isclose(Q, 0.5):
            # Critically damped (zeta = 1): s^2 + 2 w0 s + w0^2 = (s + w0)^2,
            # a double pole at -w0 (BUG-195; was -w0 / 2)
            repeated_pole = -omega_0
            self._poles = np.array([repeated_pole, repeated_pole])
            self._damping_type = "Critically Damped (Repeated Real Poles)"
        else:
            # Overdamped - real distinct poles
            sqrt_term = np.sqrt(zeta**2 - 1.0)
            s1 = -omega_0 * (zeta + sqrt_term)
            s2 = -omega_0 * (zeta - sqrt_term)
            self._poles = np.array([s1, s2])
            self._damping_type = "Overdamped (Real Distinct Poles)"

        # Resonant frequency and peak (only exist for Q > 1/sqrt(2); with the
        # rounded 0.707 a Q just below 1/sqrt(2) gave sqrt of a negative)
        self._resonant_freq = None
        self._peak_db = None
        if Q > 1.0 / np.sqrt(2.0):
            self._resonant_freq = omega_0 * np.sqrt(1.0 - 1.0 / (2.0 * Q**2))
            self._peak_db = 20 * np.log10(Q / np.sqrt(1.0 - 1.0 / (2.0 * Q)**2))

        # Resonance width omega_0 / Q (= 2 zeta omega_0): the half-power width
        # of a resonant peak; kept under "bandwidth" for the CS01 benchmarks.
        self._bandwidth = omega_0 / Q

        # -3 dB bandwidth of this low-pass (BUG-194): |H(j w_B)|^2 = 1/2 gives
        # w_B = w0 sqrt(1 - 2 zeta^2 + sqrt(4 zeta^4 - 4 zeta^2 + 2)).
        self._bandwidth_3db = omega_0 * np.sqrt(
            1.0 - 2.0 * zeta**2 + np.sqrt(4.0 * zeta**4 - 4.0 * zeta**2 + 2.0))

    def _compute_frequency_response(self, omega_0: float, Q: float) -> None:
        """Compute Bode magnitude and phase response."""
        self._omega = np.logspace(
            self.FREQ_RANGE[0],
            self.FREQ_RANGE[1],
            self.FREQ_POINTS
        )

        # Transfer function: H(s) = ω₀² / (s² + (ω₀/Q)s + ω₀²)
        # H(jω) = ω₀² / ((jω)² + (ω₀/Q)(jω) + ω₀²)
        s = 1j * self._omega
        num = omega_0**2
        den = s**2 + (omega_0 / Q) * s + omega_0**2
        response = num / den

        self._magnitude_db = 20 * np.log10(np.abs(response))
        self._phase_deg = np.angle(response, deg=True)

    # =========================================================================
    # PRESENT — Plotly dicts only; never compute here
    # =========================================================================

    def get_plots(self) -> List[Dict[str, Any]]:
        """Generate Plotly plot dictionaries."""
        if not self._initialized:
            self.initialize()

        plots = [
            self._create_pole_zero_plot(),
            self._create_bode_magnitude_plot(),
            self._create_bode_phase_plot(),
        ]
        return plots

    @staticmethod
    def _base_layout(xaxis: Dict[str, Any], yaxis: Dict[str, Any],
                     uirevision: str) -> Dict[str, Any]:
        """Assemble a Plotly layout from per-plot axes plus shared chrome.

        The legend, margin, and transparent backgrounds are identical across
        all three plots; only the axes and uirevision differ.
        """
        return {
            "xaxis": xaxis,
            "yaxis": yaxis,
            "legend": {
                "orientation": "v",
                "yanchor": "bottom",
                "y": 0.02,
                "xanchor": "left",
                "x": 0.02,
                "bgcolor": "rgba(15, 23, 42, 0.8)",
                "bordercolor": "rgba(148, 163, 184, 0.2)",
                "borderwidth": 1,
                "font": {"size": 11},
            },
            "margin": {"l": 60, "r": 30, "t": 50, "b": 50},
            "plot_bgcolor": "rgba(0,0,0,0)",
            "paper_bgcolor": "rgba(0,0,0,0)",
            "uirevision": uirevision,
        }

    def _create_pole_zero_plot(self) -> Dict[str, Any]:
        """Create pole-zero map in S-plane with auto-adjusting axes."""
        omega_0 = self.parameters["omega_0"]
        Q = self._slider_to_Q(self.parameters["Q_slider"])

        # Get damping type for title
        damping_label = "Underdamped" if Q > 0.5 else ("Critical" if abs(Q - 0.5) < 0.01 else "Overdamped")

        # Frame scaled to omega_0 (BUG-196). The fixed [-600, 50] x [-120, 120]
        # frame carried over from the desktop version (larger omega_0) put the
        # default poles (|p| = 10) in a 650-unit-wide plane: both poles merged
        # into one blob against the j-omega axis and the omega_0 circle vanished.
        # Widened only for the far overdamped pole (up to ~20 omega_0 at Q = 0.1).
        radius = self.POLE_ZERO_RADIUS * omega_0
        far = max(abs(complex(p).real) for p in self._poles)
        xlim = [-max(radius, 1.15 * far), self.POLE_ZERO_RHP * omega_0]
        ylim = [-radius, radius]

        traces = []

        # The 1:1 aspect makes Plotly widen one range to fit the plot's shape,
        # so the region and the axis line extend far past any view (clipped).
        reach = 20 * max(-xlim[0], ylim[1])

        # Shade stable region (left half-plane) with emerald green
        traces.append({
            "x": [-reach, 0, 0, -reach, -reach],
            "y": [-reach, -reach, reach, reach, -reach],
            "type": "scatter",
            "mode": "lines",
            "fill": "toself",
            "fillcolor": "rgba(52, 211, 153, 0.08)",
            "line": {"color": "rgba(52, 211, 153, 0.4)", "width": 1.5},
            "name": "Stable Region (Re < 0)",
            "showlegend": True,
            "hoverinfo": "skip",
        })

        # Add imaginary axis (jω axis) - the stability boundary
        traces.append({
            "x": [0, 0],
            "y": [-reach, reach],
            "type": "scatter",
            "mode": "lines",
            "line": {"color": self.IMAGINARY_AXIS_COLOR, "width": 2.5, "dash": "solid"},
            "name": "jω axis (Stability Boundary)",
            "showlegend": True,
            "hoverinfo": "name",
        })

        # Add ωn circle only when complex poles exist (underdamped)
        has_complex_poles = len(self._poles) > 0 and self._is_underdamped
        if has_complex_poles:
            omega_n = np.abs(self._poles[0])
            theta = np.linspace(0, 2 * np.pi, 100)
            circle_x = omega_n * np.cos(theta)
            circle_y = omega_n * np.sin(theta)
            traces.append({
                "x": circle_x.tolist(),
                "y": circle_y.tolist(),
                "type": "scatter",
                "mode": "lines",
                "line": {"color": self.OMEGA0_COLOR, "width": 2, "dash": "dash"},
                "name": f"ωn = {omega_n:.2f} (Natural Freq.)",
                "showlegend": True,
                "hovertemplate": f"ωn = {omega_n:.2f}<extra></extra>",
            })

        # Create pole markers with improved styling
        for i, pole in enumerate(self._poles):
            if np.iscomplex(pole):
                traces.append({
                    "x": [pole.real],
                    "y": [pole.imag],
                    "type": "scatter",
                    "mode": "markers",
                    "marker": {
                        "symbol": "x",
                        "size": 16,
                        "color": self.POLE_COLOR,
                        "line": {"width": 3, "color": self.POLE_COLOR},
                    },
                    "name": "System Poles" if i == 0 else None,
                    "showlegend": i == 0,
                    "hovertemplate": f"Pole<br>σ = {pole.real:.3f}<br>ω = {pole.imag:.3f}j<extra></extra>",
                })
            else:
                traces.append({
                    "x": [float(pole)],
                    "y": [0],
                    "type": "scatter",
                    "mode": "markers",
                    "marker": {
                        "symbol": "x",
                        "size": 16,
                        "color": self.POLE_COLOR,
                        "line": {"width": 3, "color": self.POLE_COLOR},
                    },
                    "name": "System Poles" if i == 0 else None,
                    "showlegend": i == 0,
                    "hovertemplate": f"Pole<br>σ = {float(pole):.3f}<extra></extra>",
                })

        return {
            "id": "pole_zero",
            "title": f"Pole-Zero Map (S-Plane) | Q = {Q:.2f} ({damping_label})",
            "data": traces,
            "layout": self._base_layout(
                xaxis={
                    "title": "Real (σ)",
                    "showgrid": True,
                    "gridcolor": "rgba(148, 163, 184, 0.2)",
                    "zeroline": True,
                    "zerolinecolor": "rgba(0, 0, 0, 0.5)",
                    "zerolinewidth": 1,
                    "range": xlim,
                    # widen toward the left half-plane, keep the RHP sliver
                    "constrain": "range",
                    "constraintoward": "right",
                    "fixedrange": False,
                },
                yaxis={
                    "title": "Imaginary (ω)",
                    "showgrid": True,
                    "gridcolor": "rgba(148, 163, 184, 0.2)",
                    "zeroline": True,
                    "zerolinecolor": "rgba(0, 0, 0, 0.5)",
                    "zerolinewidth": 1,
                    "range": ylim,
                    "scaleanchor": "x",
                    "scaleratio": 1,
                    "fixedrange": False,
                },
                uirevision="constant",
            ),
        }

    def _create_bode_magnitude_plot(self) -> Dict[str, Any]:
        """Create Bode magnitude plot with auto-adjusting axes."""
        omega_0 = self.parameters["omega_0"]
        Q = self._slider_to_Q(self.parameters["Q_slider"])

        # Default y-axis limits
        default_ylim = self.BODE_MAG_Y_RANGE

        # Auto-adjust if magnitude exceeds bounds
        mag_max = float(np.max(self._magnitude_db))
        mag_min = float(np.min(self._magnitude_db))
        ylim = list(default_ylim)

        if mag_max > default_ylim[1]:
            ylim[1] = mag_max * 1.1
        if mag_min < default_ylim[0]:
            ylim[0] = mag_min * 1.1

        data = [
            # Magnitude response
            {
                "x": self._omega.tolist(),
                "y": self._magnitude_db.tolist(),
                "type": "scatter",
                "mode": "lines",
                "name": "|H(jω)| Magnitude",
                "line": {"color": self.RESPONSE_COLOR, "width": 2.5, "shape": "spline"},
                "hovertemplate": "ω = %{x:.2f} rad/s<br>|H| = %{y:.2f} dB<extra></extra>",
            },
            # ω₀ vertical line
            {
                "x": [omega_0, omega_0],
                "y": [ylim[0], ylim[1]],
                "type": "scatter",
                "mode": "lines",
                "name": f"ω₀ = {omega_0:.1f} rad/s",
                "line": {"color": self.REFERENCE_COLOR, "width": 2, "dash": "dash"},
            },
        ]

        # Add 0 dB reference as trace
        data.append({
            "x": [self.BODE_MAG_X_RANGE[0], self.BODE_MAG_X_RANGE[1]],
            "y": [0, 0],
            "type": "scatter",
            "mode": "lines",
            "name": "0 dB Reference",
            "line": {"color": "rgba(148, 163, 184, 0.4)", "width": 1.5, "dash": "dot"},
        })

        # Half-power level of the resonant peak (its width is ~ omega_0 / Q)
        if self._peak_db is not None:
            data.append({
                "x": [self.BODE_MAG_X_RANGE[0], self.BODE_MAG_X_RANGE[1]],
                "y": [self._peak_db - 3.0, self._peak_db - 3.0],
                "type": "scatter",
                "mode": "lines",
                "name": "Peak − 3 dB",
                "line": {"color": self.STABLE_REGION_COLOR, "width": 1.5, "dash": "dot"},
            })

        # -3 dB bandwidth of the low-pass: |H| = 1/sqrt(2) (BUG-194)
        data.append({
            "x": [self._bandwidth_3db],
            "y": [20 * np.log10(1 / np.sqrt(2))],
            "type": "scatter",
            "mode": "markers",
            "name": f"−3 dB bandwidth ω_B = {self._bandwidth_3db:.2f} rad/s",
            "marker": {"symbol": "circle-open", "size": 11, "color": self.REFERENCE_COLOR,
                       "line": {"width": 2.5, "color": self.REFERENCE_COLOR}},
            "hovertemplate": "ω_B = %{x:.2f} rad/s<br>|H| = −3.01 dB<extra></extra>",
        })

        return {
            "id": "bode_magnitude",
            "title": f"Bode Plot - Magnitude | ω₀ = {omega_0:.1f} rad/s, Q = {Q:.2f}",
            "data": data,
            "layout": self._base_layout(
                xaxis={
                    "title": "Frequency (rad/s)",
                    "type": "log",
                    "showgrid": True,
                    "gridcolor": "rgba(148, 163, 184, 0.2)",
                    "range": [np.log10(self.BODE_MAG_X_RANGE[0]), np.log10(self.BODE_MAG_X_RANGE[1])],
                    "fixedrange": False,
                },
                yaxis={
                    "title": "Magnitude (dB)",
                    "showgrid": True,
                    "gridcolor": "rgba(148, 163, 184, 0.2)",
                    "zeroline": True,
                    "zerolinecolor": "rgba(148, 163, 184, 0.3)",
                    "range": ylim,
                    "fixedrange": False,
                },
                uirevision="bode_mag",
            ),
        }

    def _create_bode_phase_plot(self) -> Dict[str, Any]:
        """Create Bode phase plot with unified styling."""
        omega_0 = self.parameters["omega_0"]
        Q = self._slider_to_Q(self.parameters["Q_slider"])

        data = [
            # Phase response
            {
                "x": self._omega.tolist(),
                "y": self._phase_deg.tolist(),
                "type": "scatter",
                "mode": "lines",
                "name": "∠H(jω) Phase",
                "line": {"color": self.RESPONSE_COLOR, "width": 2.5, "shape": "spline"},
                "hovertemplate": "ω = %{x:.2f} rad/s<br>∠H = %{y:.1f}°<extra></extra>",
            },
            # ω₀ vertical line
            {
                "x": [omega_0, omega_0],
                "y": [self.BODE_PHASE_Y_RANGE[0], self.BODE_PHASE_Y_RANGE[1]],
                "type": "scatter",
                "mode": "lines",
                "name": f"ω₀ = {omega_0:.1f} rad/s",
                "line": {"color": self.REFERENCE_COLOR, "width": 2, "dash": "dash"},
            },
            # -90° reference line
            {
                "x": [self.BODE_MAG_X_RANGE[0], self.BODE_MAG_X_RANGE[1]],
                "y": [-90, -90],
                "type": "scatter",
                "mode": "lines",
                "name": "-90° (At ω₀)",
                "line": {"color": "rgba(148, 163, 184, 0.4)", "width": 1.5, "dash": "dot"},
            },
            # -180° reference line
            {
                "x": [self.BODE_MAG_X_RANGE[0], self.BODE_MAG_X_RANGE[1]],
                "y": [-180, -180],
                "type": "scatter",
                "mode": "lines",
                "name": "-180° (High Freq)",
                "line": {"color": "rgba(148, 163, 184, 0.4)", "width": 1.5, "dash": "dot"},
            },
        ]

        return {
            "id": "bode_phase",
            "title": f"Bode Plot - Phase | ω₀ = {omega_0:.1f} rad/s, Q = {Q:.2f}",
            "data": data,
            "layout": self._base_layout(
                xaxis={
                    "title": "Frequency (rad/s)",
                    "type": "log",
                    "showgrid": True,
                    "gridcolor": "rgba(148, 163, 184, 0.2)",
                    "range": [np.log10(self.BODE_MAG_X_RANGE[0]), np.log10(self.BODE_MAG_X_RANGE[1])],
                    "fixedrange": False,
                },
                yaxis={
                    "title": "Phase (degrees)",
                    "showgrid": True,
                    "gridcolor": "rgba(148, 163, 184, 0.2)",
                    "zeroline": True,
                    "zerolinecolor": "rgba(148, 163, 184, 0.3)",
                    "range": self.BODE_PHASE_Y_RANGE,
                    "fixedrange": False,
                },
                uirevision="bode_phase",
            ),
        }

    # =========================================================================
    # STATE — contract + metadata (simulation_type REQUIRED), hub exports
    # =========================================================================

    def get_state(self) -> Dict[str, Any]:
        """Return current simulation state with system info metadata."""
        base_state = super().get_state()

        omega_0 = self.parameters["omega_0"]
        Q = self._slider_to_Q(self.parameters["Q_slider"])

        # Format pole information
        if self._is_underdamped:
            pole_str = f"s = {self._poles[0].real:.2f} ± {abs(self._poles[0].imag):.2f}j"
            pole_magnitude = round(abs(self._poles[0]), 2)
        else:
            pole_str = f"s₁ = {self._poles[0]:.2f}, s₂ = {self._poles[1]:.2f}"
            pole_magnitude = None

        # Add metadata with system info
        base_state["metadata"] = {
            "simulation_type": "second_order_system",
            "hub_slots": self.HUB_SLOTS,
            "hub_domain": self.HUB_DOMAIN,
            "hub_dimensions": self.HUB_DIMENSIONS,
            "sticky_controls": True,  # Keep control panel fixed when scrolling
            "system_info": {
                "omega_0": round(omega_0, 2),
                "Q": round(Q, 3),
                "zeta": round(self._zeta, 4),
                "damping_type": self._damping_type,
                "poles": pole_str,
                "pole_magnitude": pole_magnitude,
                "bandwidth": round(self._bandwidth, 2),  # omega_0 / Q (benchmarks)
                "resonance_width": round(self._bandwidth, 2),
                "bandwidth_3db": round(self._bandwidth_3db, 2),
                "resonant_freq": round(self._resonant_freq, 2) if self._resonant_freq else None,
            },
            "current_params": {
                "omega_0": omega_0,
                "Q": Q,
                "Q_slider": self.parameters["Q_slider"],
            },
        }

        return base_state

    def to_hub_data(self):
        """Export second-order TF: omega_0^2 / (s^2 + omega_0/Q * s + omega_0^2)."""
        omega_0 = float(self.parameters.get("omega_0", 10.0))
        Q = self._slider_to_Q(float(self.parameters.get("Q_slider", 50)))
        w2 = omega_0 ** 2
        return {
            "source": "tf",
            "domain": self.HUB_DOMAIN,
            "dimensions": self.HUB_DIMENSIONS,
            "tf": {
                "num": [w2],
                "den": [1.0, omega_0 / Q, w2],
                "variable": "s",
            },
        }

    def from_hub_data(self, hub_data):
        """Producer-only: parameterized by omega_0 and Q.

        An arbitrary input TF cannot be reduced to these two parameters
        unless it is exactly second-order with zero numerator dynamics,
        and even then there are sign ambiguities. Producer only — returns
        False so the frontend doesn't show a misleading hub-sync badge.
        """
        return False
