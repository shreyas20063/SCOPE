"""
Simulation Catalog - Contains metadata for all 13 simulations.

Each simulation entry includes:
- id: Unique identifier
- name: Display name
- description: Brief description
- category: Category for grouping
- thumbnail: Emoji icon
- tags: Search tags
- has_simulator: Whether a simulator class exists
- controls: List of parameter definitions
- default_params: Default parameter values
- plots: List of plot definitions
"""

# Category definitions with colors
CATEGORIES = {
    "Signal Processing": {"color": "#06b6d4", "icon": "wave"},
    "Circuits": {"color": "#8b5cf6", "icon": "circuit"},
    "Control Systems": {"color": "#f59e0b", "icon": "gear"},
    "Transforms": {"color": "#10b981", "icon": "transform"},
    "Optics": {"color": "#ec4899", "icon": "lens"},
}

# Section definitions for landing page organization
# Follows the paper's complete design pipeline as the primary "Tools" section
SECTIONS = {
    "tools": {
        "name": "Design Pipeline",
        "subtitle": "TF input \u2192 Block diagrams \u2192 SFG \u2192 Stability analysis \u2192 Controller design \u2192 3D visualization",
        "color": "#14b8a6",
        "order": 1,
    },
    "analytical": {
        "name": "Analytical Tools",
        "subtitle": "Interactive solvers, explorers, and analysis workbenches",
        "color": "#3b82f6",
        "order": 2,
    },
    "simulations": {
        "name": "System Simulations",
        "subtitle": "Physical systems \u2014 circuits, motors, pendulums, optics",
        "color": "#8b5cf6",
        "order": 3,
    },
    "signals": {
        "name": "Signal Explorations",
        "subtitle": "Signals, sampling, Fourier, Z-transforms, Laplace, and more",
        "color": "#06b6d4",
        "order": 4,
    },
}

# Maps simulation IDs to (section_key, display_order_within_section)
SECTION_MAP = {
    # ── Design Pipeline (paper workflow) ──────────────────────────
    "block_diagram_builder":      ("tools", 1),
    "signal_flow_scope":          ("tools", 2),
    "root_locus":                 ("tools", 3),
    "routh_hurwitz":              ("tools", 4),
    "nyquist_stability":          ("tools", 5),
    "nyquist_bode_comparison":    ("tools", 6),
    "state_space_analyzer":       ("tools", 7),
    "steady_state_error":         ("tools", 8),
    "controller_tuning_lab":      ("tools", 9),
    "lead_lag_designer":          ("tools", 10),
    "nonlinear_control_lab":      ("tools", 11),
    "phase_portrait":             ("tools", 12),
    "mimo_design_studio":         ("tools", 13),
    "furuta_pendulum":            ("tools", 14),
    "inverted_pendulum_3d":       ("tools", 15),
    "ball_beam_3d":               ("tools", 16),
    "coupled_tanks_3d":           ("tools", 17),

    # ── Analytical Tools ──────────────────────────────────────────
    "dt_difference_equation":     ("analytical", 1),
    "operator_algebra":           ("analytical", 2),
    "cyclic_path_detector":       ("analytical", 3),
    "polynomial_multiplication":  ("analytical", 4),
    "cascade_parallel":           ("analytical", 5),
    "dt_system_representations":  ("analytical", 6),
    "audio_freq_response":        ("analytical", 7),
    "vector_freq_response":       ("analytical", 8),
    "eigenfunction_tester":       ("analytical", 9),
    "inverse_z_transform":        ("analytical", 10),
    "ode_laplace_solver":         ("analytical", 11),

    # ── System Simulations ────────────────────────────────────────
    "rc_lowpass_filter":          ("simulations", 1),
    "amplifier_topologies":       ("simulations", 2),
    "dc_motor":                   ("simulations", 3),
    "feedback_system_analysis":   ("simulations", 4),
    "second_order_system":        ("simulations", 5),
    "mass_spring_system":         ("simulations", 6),
    "complex_poles_modes":        ("simulations", 7),
    "resonance_anatomy":          ("simulations", 8),
    "delay_instability":          ("simulations", 9),
    "lens_optics":                ("simulations", 10),

    # ── Signal Explorations ───────────────────────────────────────
    "aliasing_quantization":      ("signals", 1),
    "convolution_simulator":      ("signals", 2),
    "modulation_techniques":      ("signals", 3),
    "signal_operations":          ("signals", 4),
    "sampling_reconstruction":    ("signals", 5),
    "feedback_convergence":       ("signals", 6),
    "pole_behavior":              ("signals", 7),
    "fundamental_modes":          ("signals", 8),
    "dt_ct_comparator":           ("signals", 9),
    "impulse_construction":       ("signals", 10),
    "ct_impulse_response":        ("signals", 11),
    "fourier_series":             ("signals", 12),
    "fourier_phase_vs_magnitude": ("signals", 13),
    "z_transform_properties":     ("signals", 14),
    "z_transform_roc":            ("signals", 15),
    "laplace_roc":                ("signals", 16),
    "laplace_properties":         ("signals", 17),
    "ivt_fvt_visualizer":         ("signals", 18),
    "ct_dt_poles":                ("signals", 19),
}


# Complete simulation catalog with parameter definitions from 4A analysis
SIMULATION_CATALOG = [
    # =========================================================================
    # 1. RC LOWPASS FILTER
    # =========================================================================
    {
        "id": "rc_lowpass_filter",
        "name": "RC Lowpass Filter",
        "description": "Interactive RC filter simulation showing frequency response and filtering of square wave input signals. Adjust frequency and RC time constant in real-time.",
        "category": "Circuits",
        "thumbnail": "📉",
        "tags": ["filter", "frequency response", "bode plot", "cutoff"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "frequency", "label": "Input Frequency", "min": 1, "max": 300, "step": 1, "default": 100, "unit": "Hz", "group": "Input Signal"},
            {"type": "slider", "name": "rc_ms", "label": "RC Time Constant", "min": 0.1, "max": 10.0, "step": 0.01, "default": 1.0, "unit": "ms", "group": "Filter"},
            {"type": "slider", "name": "amplitude", "label": "Input Amplitude", "min": 1.0, "max": 10.0, "step": 0.1, "default": 5.0, "unit": "V", "group": "Input Signal"},
        ],
        "default_params": {"frequency": 100, "rc_ms": 1.0, "amplitude": 5.0},
        "plots": [
            {"id": "time_domain", "title": "Time Domain", "description": "Input and output signals over time"},
            {"id": "bode", "title": "Frequency Domain (Bode Plot)", "description": "Filter magnitude response with harmonics"},
        ],
    },

    # =========================================================================
    # 2. ALIASING & QUANTIZATION (Matching PyQt5 with 3 demo modes)
    # =========================================================================
    {
        "id": "aliasing_quantization",
        "name": "Aliasing & Quantization",
        "description": "Explore the Nyquist theorem, aliasing effects, and compare quantization methods (Standard, Dither, Robert's). Features audio aliasing, audio quantization, and image quantization demos.",
        "category": "Signal Processing",
        "thumbnail": "📊",
        "tags": ["nyquist", "sampling", "ADC", "digital", "dither", "quantization", "aliasing"],
        "has_simulator": True,
        "controls": [
            # Note: demo_mode is controlled by tabs in AliasingQuantizationViewer (not in control panel)
            # Aliasing Demo Controls
            {"type": "slider", "name": "downsample_factor", "label": "Downsampling Factor", "min": 1, "max": 20, "step": 1, "default": 4, "unit": "x", "group": "Aliasing", "visible_when": {"demo_mode": "aliasing"}},
            {"type": "checkbox", "name": "anti_aliasing", "label": "Anti-Aliasing Filter", "default": False, "group": "Aliasing", "visible_when": {"demo_mode": "aliasing"}},
            # Audio Quantization Demo Controls - method selector at top
            {"type": "select", "name": "quant_method", "label": "Method", "options": [
                {"value": "standard", "label": "Standard"},
                {"value": "dither", "label": "Dither"},
                {"value": "roberts", "label": "Robert's"}
            ], "default": "standard", "group": "Quantization", "visible_when": {"demo_mode": "quantization"}},
            {"type": "slider", "name": "bit_depth", "label": "Bit Depth", "min": 1, "max": 16, "step": 1, "default": 4, "unit": "bits", "group": "Quantization", "visible_when": {"demo_mode": "quantization"}},
            # Image Demo Controls
            {"type": "slider", "name": "image_bits", "label": "Image Bit Depth", "min": 1, "max": 8, "step": 1, "default": 3, "unit": "bits", "group": "Image", "visible_when": {"demo_mode": "image"}},
        ],
        "default_params": {
            "demo_mode": "aliasing",
            "downsample_factor": 4,
            "anti_aliasing": False,
            "bit_depth": 4,
            "quant_method": "standard",
            "image_bits": 3
        },
        "plots": [
            # Aliasing mode
            {"id": "original_signal", "title": "Original Signal", "description": "Original audio signal"},
            {"id": "downsampled_signal", "title": "Downsampled", "description": "Downsampled signal"},
            {"id": "frequency_spectrum", "title": "Spectrum", "description": "Frequency spectrum with Nyquist markers"},
            # Quantization mode
            {"id": "original_audio", "title": "Original Audio", "description": "Original audio waveform"},
            {"id": "quantized_audio", "title": "Quantized Audio", "description": "Quantized audio waveform"},
            {"id": "error_spectrum", "title": "Error Spectrum", "description": "Quantization error spectrum"},
            {"id": "quant_function", "title": "Quantization Function", "description": "Quantization transfer function"},
            # Image mode
            {"id": "original_image", "title": "Original Image", "description": "Original test image"},
            {"id": "standard_image", "title": "Standard Quantized", "description": "Standard quantized image"},
            {"id": "dither_image", "title": "Dithered Image", "description": "Dither quantized image"},
            {"id": "roberts_image", "title": "Roberts Image", "description": "Roberts quantized image"},
            {"id": "mse_comparison", "title": "MSE Comparison", "description": "Mean squared error comparison"},
            {"id": "histograms", "title": "Histograms", "description": "Image histograms"},
        ],
    },

    # =========================================================================
    # 3. AMPLIFIER TOPOLOGIES (Matching PyQt5 exactly)
    # =========================================================================
    {
        "id": "amplifier_topologies",
        "name": "Amplifier Topologies",
        "description": "Explore various amplifier configurations including simple, feedback, push-pull (crossover distortion), and compensated designs. Visualize gain curves, transfer characteristics, and input/output signals in real-time.",
        "category": "Circuits",
        "thumbnail": "🔊",
        "tags": ["amplifier", "gain", "feedback", "crossover distortion", "push-pull"],
        "has_simulator": True,
        "controls": [
            # Amplifier Configuration (matching PyQt5 radio buttons)
            {"type": "select", "name": "amplifier_type", "label": "Amplifier Configuration", "options": [
                {"value": "simple", "label": "1. Simple Amplifier"},
                {"value": "feedback", "label": "2. Feedback System"},
                {"value": "crossover", "label": "3. Crossover Distortion"},
                {"value": "compensated", "label": "4. Compensated System"}
            ], "default": "simple", "group": "Mode"},
            # Parameters (matching PyQt5 sliders exactly)
            {"type": "slider", "name": "F0", "label": "F₀ - Power Amp Gain", "min": 8, "max": 12, "step": 0.01, "default": 10.0, "unit": "", "group": "Amplifier"},
            {"type": "slider", "name": "K", "label": "K - Forward Gain", "min": 1, "max": 200, "step": 1, "default": 100, "unit": "", "group": "Amplifier"},
            {"type": "slider", "name": "beta", "label": "β - Feedback Factor", "min": 0.01, "max": 1.0, "step": 0.01, "default": 0.1, "unit": "", "group": "Feedback"},
            # Input source selection
            {"type": "select", "name": "input_source", "label": "Input Source", "options": [
                {"value": "pure_sine", "label": "Pure Sine Wave"},
                {"value": "rich_sine", "label": "Rich Sine (Harmonics)"}
            ], "default": "pure_sine", "group": "Input"},
        ],
        "default_params": {"K": 100, "F0": 10.0, "beta": 0.1, "amplifier_type": "simple", "input_source": "pure_sine"},
        "plots": [
            {"id": "input_signal", "title": "Input Signal (Time Domain)", "description": "Input waveform"},
            {"id": "output_signal", "title": "Output Signal (Time Domain)", "description": "Amplified output with dynamic scaling"},
            {"id": "gain_curve", "title": "Gain vs. F₀ Variation", "description": "Simple vs feedback gain curves with ideal (1/β)"},
            {"id": "xy_linearity", "title": "Output vs. Input (Linearity)", "description": "Transfer characteristic showing linearity/distortion"},
        ],
        # Circuit diagram display
        "displays": [
            {"id": "circuit_diagram", "type": "image", "description": "Circuit diagram for current mode"},
            {"id": "gain_info", "type": "info", "description": "Effective gain and formula"},
        ],
    },

    # =========================================================================
    # 4. CONVOLUTION SIMULATOR (Custom Viewer - matching PyQt5)
    # =========================================================================
    {
        "id": "convolution_simulator",
        "name": "Convolution Simulator",
        "description": "Visualize continuous and discrete convolution operations step-by-step. Understand how signals combine through convolution with interactive animations.",
        "category": "Signal Processing",
        "thumbnail": "🔄",
        "tags": ["convolution", "LTI", "impulse response", "signals"],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            # Signal type (Continuous/Discrete)
            {"type": "select", "name": "mode", "label": "Signal Type", "options": [
                {"value": "continuous", "label": "Continuous"},
                {"value": "discrete", "label": "Discrete"}
            ], "default": "continuous", "group": "Mode"},
            # Input source (Preset/Custom)
            {"type": "select", "name": "input_mode", "label": "Input Source", "options": [
                {"value": "preset", "label": "Demo Presets"},
                {"value": "custom", "label": "Custom Expressions"}
            ], "default": "preset", "group": "Mode"},
            # Continuous demo preset selector
            {"type": "select", "name": "demo_preset_ct", "label": "Demo Preset", "options": [
                {"value": "rect_tri", "label": "Rect + Triangle"},
                {"value": "step_exp", "label": "Step + Exponential"},
                {"value": "rect_rect", "label": "Rect + Rect"},
                {"value": "exp_exp", "label": "Exp + Exp"},
                {"value": "sinc_rect", "label": "Sinc + Rect"}
            ], "default": "rect_tri", "group": "Signals", "visible_when": {"input_mode": "preset", "mode": "continuous"}},
            # Discrete demo preset selector
            {"type": "select", "name": "demo_preset_dt", "label": "Demo Preset", "options": [
                {"value": "simple_seq", "label": "[1,2,1] * [1,1]"},
                {"value": "exp_diff", "label": "Exp + Differentiator"},
                {"value": "moving_avg", "label": "Moving Average"},
                {"value": "impulse_response", "label": "Impulse Response"},
                {"value": "echo", "label": "Echo Effect"}
            ], "default": "simple_seq", "group": "Signals", "visible_when": {"input_mode": "preset", "mode": "discrete"}},
            # Custom expressions - continuous mode
            {"type": "expression", "name": "custom_x", "label": "x(t)", "default": "rect(t)", "group": "Signals", "visible_when": {"input_mode": "custom", "mode": "continuous"}},
            {"type": "expression", "name": "custom_h", "label": "h(t)", "default": "exp(-t) * u(t)", "group": "Signals", "visible_when": {"input_mode": "custom", "mode": "continuous"}},
            # Custom expressions - discrete mode
            {"type": "expression", "name": "custom_x", "label": "x[n]", "default": "[1, 2, 1]", "group": "Signals", "visible_when": {"input_mode": "custom", "mode": "discrete"}},
            {"type": "expression", "name": "custom_h", "label": "h[n]", "default": "[1, 1]", "group": "Signals", "visible_when": {"input_mode": "custom", "mode": "discrete"}},
            # Playback controls
            {"type": "button", "name": "play_pause", "label": "Play", "group": "Playback"},
            {"type": "button", "name": "step_backward", "label": "Step Back", "group": "Playback"},
            {"type": "button", "name": "step_forward", "label": "Step Forward", "group": "Playback"},
            {"type": "button", "name": "rewind", "label": "Rewind", "group": "Playback"},
            {"type": "slider", "name": "time_shift", "label": "Time Position (t₀)", "min": -8, "max": 12, "step": 0.1, "default": 0, "unit": "", "group": "Playback"},
            {"type": "slider", "name": "animation_speed", "label": "Animation Speed", "min": 0.1, "max": 4.0, "step": 0.1, "default": 0.5, "unit": "x", "group": "Playback"},
        ],
        "default_params": {
            "time_shift": 0,
            "mode": "continuous",
            "running": False,
            "input_mode": "preset",
            "demo_preset_ct": "rect_tri",
            "demo_preset_dt": "simple_seq",
            "custom_x": "rect(t)",
            "custom_h": "exp(-t) * u(t)",
            "animation_speed": 0.5
        },
        "plots": [
            {"id": "signal_x", "title": "Signal x(τ)", "description": "First input signal"},
            {"id": "signal_h", "title": "Signal h(t₀-τ)", "description": "Flipped and shifted impulse response"},
            {"id": "product", "title": "Product x(τ)h(t₀-τ)", "description": "Overlapping product (area = y(t₀))"},
            {"id": "result", "title": "Convolution Result y(t)", "description": "(x * h)(t)"},
        ],
    },

    # =========================================================================
    # 5. CT/DT POLES CONVERSION
    # =========================================================================
    {
        "id": "ct_dt_poles",
        "name": "CT/DT Poles Conversion",
        "description": "How a continuous-time pole becomes a discrete-time pole. Sampling maps s exactly to z = e^(sT); Forward Euler, Backward Euler and Trapezoidal (Tustin) only approximate that map. Compare each method's pole with the exact one, map it back to an equivalent CT pole (s = ln z / T), and see how the resulting difference equation's step response compares with the CT one.",
        "category": "Transforms",
        "thumbnail": "🎯",
        "tags": ["poles", "s-plane", "z-plane", "sampling", "z = e^sT", "zoh", "euler", "tustin", "bilinear", "difference equation", "stability"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "t_tau_ratio", "label": "Step size T/τ", "min": 0.01, "max": 3.0, "step": 0.01, "default": 0.50, "unit": "", "group": "Sampling", "description": "Sampling period T relative to the time constant τ = 1 s"},
            {"type": "select", "name": "method", "label": "CT → DT method", "options": [
                {"value": "forward_euler", "label": "Forward Euler: z = 1 + sT"},
                {"value": "backward_euler", "label": "Backward Euler: z = 1/(1 − sT)"},
                {"value": "trapezoidal", "label": "Trapezoidal (Tustin): z = (1 + sT/2)/(1 − sT/2)"},
                {"value": "exact_zoh", "label": "Exact sampling (ZOH): z = e^(sT)"},
            ], "default": "forward_euler", "group": "Sampling", "description": "How the differential equation is turned into a difference equation"},
            {"type": "select", "name": "guided_scenario", "label": "Guided scenario", "options": [
                {"value": "none", "label": "Free exploration"},
                {"value": "0", "label": "1: Small step (stable)"},
                {"value": "1", "label": "2: Deadbeat at T = τ"},
                {"value": "2", "label": "3: Near the FE limit"},
                {"value": "3", "label": "4: FE unstable"},
                {"value": "4", "label": "5: Backward Euler, same T"},
                {"value": "5", "label": "6: Trapezoidal, same T"},
                {"value": "6", "label": "7: Exact sampling"},
            ], "default": "none", "group": "Guided Scenarios", "description": "Load a preset that illustrates one idea"},
        ],
        "default_params": {"t_tau_ratio": 0.50, "method": "forward_euler", "guided_scenario": "none"},
        "plots": [
            {"id": "s_plane", "title": "s-plane", "description": "CT pole, the region the method maps inside |z| < 1, and the equivalent CT pole ln(z)/T"},
            {"id": "z_plane", "title": "z-plane", "description": "Method pole vs the exact sampled pole e^(sT), with the image of the jω axis"},
            {"id": "response", "title": "Step response", "description": "Step response y[n] of the difference equation against the exact CT step response y(t)"},
            {"id": "pole_vs_step", "title": "DT pole vs step size", "description": "Method pole and exact pole as T/τ varies"},
        ],
    },

    # =========================================================================
    # 6. DC MOTOR FEEDBACK CONTROL (Matching PyQt5 exactly)
    # =========================================================================
    {
        "id": "dc_motor",
        "name": "DC Motor Feedback Control",
        "description": "Interactive simulation demonstrating feedback control principles for DC motors. Explore how amplifier gain, feedback, and motor parameters affect system behavior through pole-zero maps and step response analysis.",
        "category": "Control Systems",
        "thumbnail": "⚙️",
        "tags": ["motor", "feedback", "control", "poles", "transfer function", "stability"],
        "has_simulator": True,
        "controls": [
            # Model selection (matching PyQt5 radio buttons)
            {"type": "select", "name": "model_type", "label": "Model Selection", "options": [
                {"value": "first_order", "label": "First-Order"},
                {"value": "second_order", "label": "Second-Order"}
            ], "default": "first_order", "group": "Model"},
            # Parameters (ranges fixed to include PyQt5 defaults)
            {"type": "slider", "name": "alpha", "label": "α (Amplifier gain)", "min": 0.1, "max": 50.0, "step": 0.1, "default": 10.0, "unit": "", "group": "Parameters"},
            {"type": "slider", "name": "beta", "label": "β (Feedback gain)", "min": 0.01, "max": 1.0, "step": 0.01, "default": 0.5, "unit": "", "group": "Parameters"},
            {"type": "slider", "name": "gamma", "label": "γ (Motor constant)", "min": 0.1, "max": 5.0, "step": 0.1, "default": 1.0, "unit": "", "group": "Parameters"},
            {"type": "slider", "name": "p", "label": "p (Lag pole)", "min": 1.0, "max": 30.0, "step": 0.1, "default": 10.0, "unit": "", "group": "Parameters", "visible_when": {"model_type": "second_order"}},
        ],
        "default_params": {"model_type": "first_order", "alpha": 10.0, "beta": 0.5, "gamma": 1.0, "p": 10.0},
        "plots": [
            {"id": "pole_zero_map", "title": "Pole-Zero Map (s-plane)", "description": "System poles with stability region"},
            {"id": "step_response", "title": "Step Response", "description": "System transient response with final value"},
        ],
        # Additional display elements
        "displays": [
            {"id": "block_diagram", "type": "image", "description": "Feedback control block diagram"},
            {"id": "transfer_function", "type": "equation", "description": "System transfer function"},
            {"id": "poles_info", "type": "info", "description": "Pole locations and stability info"},
            {"id": "steady_state", "type": "value", "description": "Steady-state value (1/β)"},
        ],
    },

    # =========================================================================
    # 7. FEEDBACK SYSTEM ANALYSIS (Matching PyQt5 exactly)
    # =========================================================================
    {
        "id": "feedback_system_analysis",
        "name": "Feedback System Analysis",
        "description": "Interactive visualization of negative feedback effects on amplifier performance. Compare open-loop vs closed-loop behavior including gain, bandwidth, rise time, and pole locations. Features step response, Bode plots, and S-plane pole visualization.",
        "category": "Circuits",
        "thumbnail": "🔁",
        "tags": ["feedback", "stability", "gain", "bandwidth", "bode", "amplifier", "poles"],
        "has_simulator": True,
        "controls": [
            # β (Feedback Factor) - PyQt5: 0 to 0.01, step 0.0001, default 0.0041
            {"type": "slider", "name": "beta", "label": "β (Feedback Factor)", "min": 0.0, "max": 0.01, "step": 0.0001, "default": 0.0041, "unit": "", "group": "Feedback", "description": "Feedback strength - affects gain reduction and bandwidth expansion"},
            # K₀ (Open-Loop Gain) - PyQt5: 10,000 to 500,000, step 1000, default 200,000
            {"type": "slider", "name": "K0", "label": "K₀ (Open-Loop Gain)", "min": 10000, "max": 500000, "step": 1000, "default": 200000, "unit": "V/V", "group": "Amplifier", "description": "Amplifier open-loop gain"},
            # α (Pole Location) - PyQt5: 10 to 200, step 1, default 40
            {"type": "slider", "name": "alpha", "label": "α (Pole Location)", "min": 10, "max": 200, "step": 1, "default": 40, "unit": "rad/s", "group": "Amplifier", "description": "Open-loop pole location - affects bandwidth"},
            # Input Amplitude - PyQt5: 0.1 to 2.0, step 0.01, default 1.0
            {"type": "slider", "name": "input_amp", "label": "Input Amplitude", "min": 0.1, "max": 2.0, "step": 0.01, "default": 1.0, "unit": "V", "group": "Input", "description": "Input signal amplitude for step response"},
        ],
        "default_params": {"beta": 0.0041, "K0": 200000, "alpha": 40, "input_amp": 1.0},
        "plots": [
            {"id": "step_response", "title": "Step Response", "description": "Open-loop vs closed-loop step response with speedup indicator"},
            {"id": "bode_magnitude", "title": "Bode Magnitude", "description": "Frequency response magnitude with bandwidth markers"},
            {"id": "bode_phase", "title": "Bode Phase", "description": "Frequency response phase comparison"},
            {"id": "s_plane", "title": "S-Plane Poles", "description": "Pole locations showing feedback effect on stability"},
        ],
    },

    # =========================================================================
    # 8. FOURIER ANALYSIS: PHASE VS MAGNITUDE (Matching PyQt5 exactly)
    # =========================================================================
    {
        "id": "fourier_phase_vs_magnitude",
        "name": "Fourier Analysis: Phase Vs Magnitude",
        "description": "Interactive demonstration that phase carries more structural information than magnitude. Compare images/audio signals and their hybrids to see how phase dominates perception. Supports both 2D image analysis and 1D audio analysis.",
        "category": "Transforms",
        "thumbnail": "📈",
        "tags": ["FFT", "spectrum", "frequency", "magnitude", "phase", "image", "audio", "hybrid", "SSIM"],
        "has_simulator": True,
        "controls": [
            # Analysis Mode (Image vs Audio)
            {"type": "select", "name": "analysis_mode", "label": "Analysis Mode", "options": [
                {"value": "image", "label": "Image Analysis"},
                {"value": "audio", "label": "Audio Analysis"}
            ], "default": "image", "group": "Mode", "description": "Switch between 2D image and 1D audio Fourier analysis"},
            # Image Source Selection
            {"type": "select", "name": "image1_pattern", "label": "Image 1 Pattern", "options": [
                {"value": "building", "label": "Building"},
                {"value": "face", "label": "Face"},
                {"value": "geometric", "label": "Geometric"},
                {"value": "texture", "label": "Texture"}
            ], "default": "building", "group": "Image Source", "visible_when": {"analysis_mode": "image"}},
            {"type": "select", "name": "image2_pattern", "label": "Image 2 Pattern", "options": [
                {"value": "building", "label": "Building"},
                {"value": "face", "label": "Face"},
                {"value": "geometric", "label": "Geometric"},
                {"value": "texture", "label": "Texture"}
            ], "default": "face", "group": "Image Source", "visible_when": {"analysis_mode": "image"}},
            # Image Mode Selection
            {"type": "select", "name": "image1_mode", "label": "Image 1 Mode", "options": [
                {"value": "original", "label": "Original"},
                {"value": "uniform_magnitude", "label": "Uniform Magnitude"},
                {"value": "uniform_phase", "label": "Uniform Phase"}
            ], "default": "original", "group": "Fourier Mode", "visible_when": {"analysis_mode": "image"}},
            {"type": "select", "name": "image2_mode", "label": "Image 2 Mode", "options": [
                {"value": "original", "label": "Original"},
                {"value": "uniform_magnitude", "label": "Uniform Magnitude"},
                {"value": "uniform_phase", "label": "Uniform Phase"}
            ], "default": "original", "group": "Fourier Mode", "visible_when": {"analysis_mode": "image"}},
            # Audio Source Selection
            {"type": "select", "name": "audio1_type", "label": "Audio 1 Signal", "options": [
                {"value": "sine", "label": "Sine + harmonics (220 Hz)"},
                {"value": "square", "label": "Square (220 Hz)"},
                {"value": "sawtooth", "label": "Sawtooth (220 Hz)"},
                {"value": "beat", "label": "Beat (220 Hz, 3 Hz AM)"}
            ], "default": "sine", "group": "Audio Source", "visible_when": {"analysis_mode": "audio"}},
            {"type": "select", "name": "audio2_type", "label": "Audio 2 Signal", "options": [
                {"value": "sine", "label": "Sine + harmonics (220 Hz)"},
                {"value": "square", "label": "Square (220 Hz)"},
                {"value": "sawtooth", "label": "Sawtooth (220 Hz)"},
                {"value": "beat", "label": "Beat (220 Hz, 3 Hz AM)"}
            ], "default": "square", "group": "Audio Source", "visible_when": {"analysis_mode": "audio"}},
            # Uniform Value Sliders (matching PyQt5 exactly)
            {"type": "slider", "name": "uniform_magnitude", "label": "Uniform Magnitude", "min": 0.1, "max": 100.0, "step": 0.1, "default": 10.0, "unit": "", "group": "Uniform Values", "description": "Value for uniform magnitude replacement", "visible_when": {"analysis_mode": "image"}},
            {"type": "slider", "name": "uniform_phase", "label": "Uniform Phase", "min": -3.14, "max": 3.14, "step": 0.01, "default": 0.0, "unit": "rad", "group": "Uniform Values", "description": "Value for uniform phase replacement (-π to π)", "visible_when": {"analysis_mode": "image"}},
        ],
        "default_params": {
            "analysis_mode": "image",
            "image1_pattern": "building",
            "image2_pattern": "face",
            "image1_mode": "original",
            "image2_mode": "original",
            "audio1_type": "sine",
            "audio2_type": "square",
            "uniform_magnitude": 10.0,
            "uniform_phase": 0.0
        },
        "plots": [
            # Image mode: plots are empty — images delivered via visualization_data
            # Audio mode: waveform plots only
            {"id": "audio1_waveform", "title": "Audio 1 Waveform", "description": "Time domain signal 1"},
            {"id": "audio2_waveform", "title": "Audio 2 Waveform", "description": "Time domain signal 2"},
            {"id": "hybrid1_waveform", "title": "Hybrid: Mag1 + Phase2", "description": "Phase from signal 2"},
            {"id": "hybrid2_waveform", "title": "Hybrid: Mag2 + Phase1", "description": "Phase from signal 1"},
        ],
    },

    # =========================================================================
    # 9. FOURIER SERIES
    # =========================================================================
    {
        "id": "fourier_series",
        "name": "Fourier Series",
        "description": "Decompose periodic waveforms into harmonic components. Build signals from sine and cosine terms and visualize convergence with increasing harmonics.",
        "category": "Transforms",
        "thumbnail": "〰️",
        "tags": ["harmonics", "periodic", "synthesis", "waveforms"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "waveform", "label": "Waveform Type", "options": [{"value": "square", "label": "Square Wave"}, {"value": "triangle", "label": "Triangle Wave"}], "default": "square", "group": "Waveform"},
            {"type": "slider", "name": "harmonics", "label": "Number of Harmonics", "min": 1, "max": 50, "step": 1, "default": 10, "unit": "", "group": "Waveform"},
            {"type": "slider", "name": "frequency", "label": "Fundamental Frequency", "min": 0.5, "max": 5, "step": 0.5, "default": 1.0, "unit": "Hz", "group": "Waveform"},
        ],
        "default_params": {"waveform": "square", "harmonics": 10, "frequency": 1.0},
        "plots": [
            {"id": "approximation", "title": "Fourier Approximation", "description": "Original waveform vs Fourier series approximation"},
            {"id": "components", "title": "Harmonic Components", "description": "Individual harmonic terms"},
            {"id": "spectrum", "title": "Coefficient Spectrum", "description": "Magnitude of Fourier coefficients"},
        ],
    },

    # =========================================================================
    # 10. FURUTA PENDULUM (Matching PyQt5 exactly)
    # =========================================================================
    {
        "id": "furuta_pendulum",
        "name": "Furuta Pendulum",
        "description": (
            "3D simulation of a rotary inverted pendulum (Furuta Pendulum) with swappable controllers. "
            "Switch between No Control, PID, LQR, Pole Placement, and LQG to see how different "
            "strategies stabilize the upright equilibrium. Full nonlinear dynamics with RK45 integration."
        ),
        "category": "Control Systems",
        "thumbnail": "🎢",
        "tags": ["inverted pendulum", "balance", "nonlinear", "control", "PID", "LQR",
                 "pole placement", "LQG", "3D visualization", "stability"],
        "has_simulator": True,
        "controls": [
            # Plant
            {"type": "slider", "name": "mass", "label": "Pendulum Mass", "min": 0.05, "max": 0.3,
             "step": 0.01, "default": 0.1, "unit": "kg", "group": "Plant"},
            {"type": "slider", "name": "pendulum_length", "label": "Pendulum Length", "min": 0.15, "max": 0.5,
             "step": 0.01, "default": 0.3, "unit": "m", "group": "Plant"},
            {"type": "slider", "name": "arm_length", "label": "Arm Length", "min": 0.1, "max": 0.3,
             "step": 0.01, "default": 0.2, "unit": "m", "group": "Plant"},
            {"type": "slider", "name": "initial_angle", "label": "Initial Angle", "min": -90, "max": 90,
             "step": 1, "default": 15, "unit": "deg", "group": "Plant"},
            # Controller selection
            {"type": "select", "name": "controller", "label": "Controller",
             "options": [
                 {"value": "none", "label": "No Control"},
                 {"value": "pid", "label": "PID"},
                 {"value": "zn_closed", "label": "Auto-Tune (Fast)"},
                 {"value": "itae_optimal", "label": "Auto-Tune (ITAE)"},
                 {"value": "lqr", "label": "LQR (Optimal)"},
                 {"value": "pole_placement", "label": "Pole Placement"},
                 {"value": "lqg", "label": "LQG (Observer)"},
             ],
             "default": "pid", "group": "Controller"},
            # PID
            {"type": "slider", "name": "Kp", "label": "Kp (Proportional)", "min": 0, "max": 100,
             "step": 1, "default": 1, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "Kd", "label": "Kd (Derivative)", "min": 0, "max": 20,
             "step": 0.5, "default": 0, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "Ki", "label": "Ki (Integral)", "min": 0, "max": 10,
             "step": 0.5, "default": 0.5, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            # LQR
            {"type": "slider", "name": "lqr_q_theta", "label": "Q₁₁ (θ weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_q_phi", "label": "Q₃₃ (φ weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_r", "label": "R (effort cost)", "min": 0.01, "max": 10,
             "step": 0.01, "default": 0.1, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            # Pole Placement
            {"type": "slider", "name": "pp_real", "label": "Dominant pole real part", "min": -10, "max": -0.5,
             "step": 0.1, "default": -3.0, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            {"type": "slider", "name": "pp_spread", "label": "Pole spread factor", "min": 1.0, "max": 3.0,
             "step": 0.1, "default": 1.5, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            # LQG
            {"type": "slider", "name": "lqg_q_theta", "label": "Q₁₁ (θ weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 10.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_q_phi", "label": "Q₃₃ (φ weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 1.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_r", "label": "R (effort cost)", "min": 0.01, "max": 10,
             "step": 0.01, "default": 0.1, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_process_noise", "label": "Kalman Q (process σ²)", "description": "Kalman-filter design weight: the process-noise variance the observer assumes. No noise is added to the simulated plant.", "min": 0.001, "max": 1.0,
             "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_sensor_noise", "label": "Kalman R (sensor σ²)", "description": "Kalman-filter design weight: the sensor-noise variance the observer assumes. No noise is added to the simulated measurements.", "min": 0.001, "max": 1.0,
             "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
        ],
        "default_params": {
            "mass": 0.1, "pendulum_length": 0.3, "arm_length": 0.2,
            "initial_angle": 15, "controller": "pid",
            "Kp": 1, "Kd": 0, "Ki": 0.5,
            "lqr_q_theta": 10.0, "lqr_q_phi": 1.0, "lqr_r": 0.1,
            "pp_real": -3.0, "pp_spread": 1.5,
            "lqg_q_theta": 10.0, "lqg_q_phi": 1.0, "lqg_r": 0.1,
            "lqg_process_noise": 0.01, "lqg_sensor_noise": 0.01,
        },
        "plots": [
            {"id": "pendulum_angle", "title": "Pendulum Angle", "description": "θ vs time with stability bands"},
            {"id": "control_torque", "title": "Control Torque", "description": "τ vs time (motor command)"},
            {"id": "arm_position", "title": "Arm Rotation", "description": "φ vs time (arm angle)"},
        ],
        # 3D visualization metadata
        "has_3d_visualization": True,
        "visualization_type": "furuta_pendulum_3d",
    },

    # =========================================================================
    # 11. LENS OPTICS (Matching PyQt5 exactly)
    # =========================================================================
    {
        "id": "lens_optics",
        "name": "Lens Optics",
        "description": "Model optical systems using convolution. Simulate lens blur with diffraction-limited Airy disk PSF, aperture effects, atmospheric seeing, and analyze image quality. Features PSF cross-sections, encircled energy plots, and MTF curves.",
        "category": "Optics",
        "thumbnail": "🔍",
        "tags": ["PSF", "blur", "aperture", "imaging", "Airy disk", "diffraction", "MTF", "seeing"],
        "has_simulator": True,
        "controls": [
            # Test Pattern (first - most important selection)
            {"type": "select", "name": "test_pattern", "label": "Test Pattern", "options": [
                {"value": "edge_target", "label": "Edge Target"},
                {"value": "resolution_chart", "label": "Resolution Chart"},
                {"value": "point_sources", "label": "Point Sources"},
                {"value": "star_field", "label": "Star Field"}
            ], "default": "edge_target", "group": "Input", "description": "Test image for PSF evaluation"},
            # Lens Parameters (matching PyQt5 exactly)
            {"type": "slider", "name": "diameter", "label": "Aperture Diameter", "min": 50, "max": 200, "step": 1, "default": 100, "unit": "mm", "group": "Lens", "description": "Lens aperture diameter"},
            {"type": "slider", "name": "focal_length", "label": "Focal Length", "min": 200, "max": 1000, "step": 10, "default": 500, "unit": "mm", "group": "Lens", "description": "Lens focal length"},
            {"type": "slider", "name": "wavelength", "label": "Wavelength", "min": 400, "max": 700, "step": 10, "default": 550, "unit": "nm", "group": "Lens", "description": "Light wavelength (550nm = green)"},
            {"type": "slider", "name": "pixel_size", "label": "Pixel Size", "min": 0.5, "max": 10.0, "step": 0.1, "default": 1.0, "unit": "μm", "group": "Sensor", "description": "Sensor pixel size"},
            # Atmosphere
            {"type": "checkbox", "name": "enable_atmosphere", "label": "Enable Atmospheric Seeing", "default": False, "group": "Atmosphere"},
            {"type": "slider", "name": "atmospheric_seeing", "label": "Seeing (FWHM)", "min": 0.5, "max": 5.0, "step": 0.1, "default": 1.5, "unit": "arcsec", "group": "Atmosphere", "description": "Atmospheric seeing FWHM", "visible_when": {"enable_atmosphere": True}},
        ],
        "default_params": {
            "diameter": 100,
            "focal_length": 500,
            "wavelength": 550,
            "pixel_size": 1.0,
            "enable_atmosphere": False,
            "atmospheric_seeing": 1.5,
            "test_pattern": "edge_target"
        },
        "plots": [
            {"id": "original_image", "title": "Original Image", "description": "Test pattern input"},
            {"id": "blurred_image", "title": "Blurred Image", "description": "PSF-convolved output"},
            {"id": "psf", "title": "Point Spread Function", "description": "Airy disk PSF (log scale)"},
            {"id": "cross_section", "title": "PSF Cross-Section", "description": "Horizontal and vertical profiles"},
            {"id": "encircled_energy", "title": "Encircled Energy", "description": "Energy vs radius with EE50/EE80"},
            {"id": "mtf", "title": "Modulation Transfer Function", "description": "MTF curve with 50% cutoff"},
        ],
        # Display metadata for custom viewer
        "displays": [
            {"id": "lens_info", "type": "info", "description": "Lens parameters and f-number"},
            {"id": "psf_metrics", "type": "metrics", "description": "PSF quality metrics"},
            {"id": "quality_metrics", "type": "metrics", "description": "Image quality metrics"},
        ],
    },

    # =========================================================================
    # 12. MODULATION TECHNIQUES (Matches PyQt5 version with tabs)
    # =========================================================================
    {
        "id": "modulation_techniques",
        "name": "Modulation Techniques",
        "description": "Explore AM, FM/PM, and FDM modulation with real audio. Switch between Amplitude Modulation, Frequency/Phase Modulation, and Frequency Division Multiplexing demos.",
        "category": "Signal Processing",
        "thumbnail": "📡",
        "tags": ["AM", "FM", "PM", "FDM", "modulation", "carrier", "radio", "audio"],
        "has_simulator": True,
        "controls": [
            # Demo mode is controlled by tabs in ModulationViewer, hidden from controls panel
            {"type": "select", "name": "demo_mode", "label": "Demo Mode", "options": [
                {"value": "am", "label": "Amplitude Modulation"},
                {"value": "fm_pm", "label": "Frequency & Phase Modulation"},
                {"value": "fdm", "label": "Frequency Division Multiplexing"}
            ], "default": "am", "hidden": True},
            # AM Controls - mode selector first, then other params
            {"type": "select", "name": "am_mode", "label": "Mode", "options": [
                {"value": "dsb_sc", "label": "DSB-SC"},
                {"value": "am_carrier", "label": "AM+Carrier"},
                {"value": "envelope", "label": "Envelope Detection"}
            ], "default": "dsb_sc", "group": "AM Controls", "visible_when": {"demo_mode": "am"}},
            {"type": "slider", "name": "am_carrier_freq", "label": "Carrier Frequency", "min": 1, "max": 20, "step": 1, "default": 5, "unit": "kHz", "group": "AM Controls", "visible_when": {"demo_mode": "am"}},
            {"type": "slider", "name": "am_carrier_dc", "label": "Carrier DC Offset", "min": 0.0, "max": 2.0, "step": 0.1, "default": 1.2, "unit": "", "group": "AM Controls", "visible_when": {"demo_mode": "am", "am_mode": ["am_carrier", "envelope"]}},
            # FM/PM Controls - mode selector first, then other params
            {"type": "select", "name": "fm_pm_mode", "label": "Mode", "options": [
                {"value": "fm", "label": "FM (Frequency)"},
                {"value": "pm", "label": "PM (Phase)"}
            ], "default": "fm", "group": "FM/PM Controls", "visible_when": {"demo_mode": "fm_pm"}},
            {"type": "slider", "name": "fm_carrier_freq", "label": "Carrier Frequency", "min": 5, "max": 25, "step": 1, "default": 10, "unit": "kHz", "group": "FM/PM Controls", "visible_when": {"demo_mode": "fm_pm"}},
            {"type": "slider", "name": "fm_deviation", "label": "Frequency Deviation (FM)", "min": 50, "max": 5000, "step": 50, "default": 1200, "unit": "Hz", "group": "FM/PM Controls", "visible_when": {"demo_mode": "fm_pm", "fm_pm_mode": "fm"}},
            {"type": "slider", "name": "pm_sensitivity", "label": "Phase Sensitivity (PM)", "min": 0.2, "max": 10.0, "step": 0.1, "default": 1.2, "unit": "rad", "group": "FM/PM Controls", "visible_when": {"demo_mode": "fm_pm", "fm_pm_mode": "pm"}},
            # FDM Controls
            {"type": "slider", "name": "fdm_channels", "label": "Number of Channels", "min": 1, "max": 5, "step": 1, "default": 3, "unit": "", "group": "FDM Controls", "visible_when": {"demo_mode": "fdm"}},
            {"type": "slider", "name": "fdm_demod_channel", "label": "Demodulate Channel", "min": 1, "max": 5, "step": 1, "default": 1, "unit": "", "group": "FDM Controls", "visible_when": {"demo_mode": "fdm"}},
            {"type": "slider", "name": "fdm_spacing", "label": "Channel Spacing", "min": 5, "max": 30, "step": 1, "default": 10, "unit": "kHz", "group": "FDM Controls", "visible_when": {"demo_mode": "fdm"}},
        ],
        "default_params": {
            "demo_mode": "am",
            "am_carrier_freq": 5, "am_carrier_dc": 1.2, "am_mode": "dsb_sc",
            "fm_carrier_freq": 10, "fm_deviation": 1200, "pm_sensitivity": 1.2, "fm_pm_mode": "fm",
            "fdm_channels": 3, "fdm_demod_channel": 1, "fdm_spacing": 10
        },
        "plots": [
            # AM mode
            {"id": "am_message", "title": "AM Message Signal", "description": "Original message waveform"},
            {"id": "am_modulated", "title": "AM Modulated", "description": "Modulated carrier signal"},
            {"id": "am_recovered", "title": "AM Recovered", "description": "Demodulated recovered signal"},
            {"id": "am_spectrum", "title": "AM Spectrum", "description": "Frequency spectrum of AM signal"},
            # FM/PM mode
            {"id": "fm_message", "title": "FM/PM Message", "description": "Original message waveform"},
            {"id": "fm_modulated", "title": "FM/PM Modulated", "description": "Frequency/phase modulated signal"},
            {"id": "fm_inst_freq", "title": "Instantaneous Frequency", "description": "Instantaneous frequency over time"},
            {"id": "fm_recovered", "title": "FM/PM Recovered", "description": "Demodulated recovered signal"},
            {"id": "fm_spectrum", "title": "FM/PM Spectrum", "description": "Frequency spectrum of FM/PM signal"},
            # FDM mode
            {"id": "fdm_multiplexed", "title": "FDM Multiplexed", "description": "Combined multiplexed signal"},
            {"id": "fdm_spectrum", "title": "FDM Spectrum", "description": "Frequency spectrum of FDM signal"},
            {"id": "fdm_demodulated", "title": "FDM Demodulated", "description": "Demodulated channel signal"},
        ],
    },

    # =========================================================================
    # 13. SECOND-ORDER SYSTEM RESPONSE
    # =========================================================================
    {
        "id": "second_order_system",
        "name": "Second-Order System Response",
        "description": "Explore second-order system dynamics including pole locations, frequency response, and damping behavior. Visualize how Q-factor affects resonance, bandwidth, and transient response.",
        "category": "Control Systems",
        "thumbnail": "📉",
        "tags": ["second-order", "Q-factor", "damping", "resonance", "poles", "bode plot", "frequency response"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "omega_0", "label": "Natural Frequency ω₀", "min": 1.0, "max": 100.0, "step": 0.5, "default": 10.0, "unit": "rad/s", "group": "System"},
            {"type": "slider", "name": "Q_slider", "label": "Quality Factor Q", "min": 0, "max": 100, "step": 1, "default": 50, "unit": "", "group": "System", "display_transform": "q_log"},
        ],
        "default_params": {"omega_0": 10.0, "Q_slider": 50},
        "plots": [
            {"id": "pole_zero", "title": "Pole-Zero Plot", "description": "S-plane with system poles"},
            {"id": "bode_magnitude", "title": "Bode Magnitude", "description": "|H(jω)| in dB"},
            {"id": "bode_phase", "title": "Bode Phase", "description": "∠H(jω) in degrees"},
        ],
    },

    # =========================================================================
    # 14. BLOCK DIAGRAM BUILDER
    # =========================================================================
    {
        "id": "block_diagram_builder",
        "name": "Block Diagram Builder",
        "description": "Build block diagrams by dragging and connecting Gain, Adder, Delay, and Integrator blocks. Switch between building diagrams to get transfer functions, or entering transfer functions to see their block diagram realization.",
        "category": "Control Systems",
        "thumbnail": "🔲",
        "tags": ["block diagram", "transfer function", "feedback", "operator", "simulink", "DT", "CT"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "system_type", "label": "System Type", "options": [
                {"label": "Discrete-Time (DT)", "value": "dt"},
                {"label": "Continuous-Time (CT)", "value": "ct"}
            ], "default": "dt", "group": "System"},
            {"type": "select", "name": "mode", "label": "Mode", "options": [
                {"label": "Build Diagram → TF", "value": "build"},
                {"label": "Enter TF → Diagram", "value": "parse"}
            ], "default": "build", "group": "System"},
        ],
        "default_params": {"system_type": "dt", "mode": "build"},
        "plots": [
            {"id": "response", "title": "System Response", "description": "Step/impulse response of the computed transfer function"},
        ],
    },

    # =========================================================================
    # 15. SIGNAL OPERATIONS PLAYGROUND
    # =========================================================================
    {
        "id": "signal_operations",
        "name": "Signal Operations Explorer",
        "description": "Interactive canvas for exploring signal transformations: time-scaling, time-shifting, time-reversal, amplitude scaling, and DC offset. Apply chains of operations, view original vs. transformed signals with overlay mode, analyze signal metrics, and explore even/odd decomposition.",
        "category": "Signal Processing",
        "thumbnail": "🎛️",
        "tags": ["signal operations", "time scaling", "time shifting", "time reversal", "amplitude", "transformations", "even odd decomposition"],
        "has_simulator": True,
        "controls": [
            # Signal Selection
            {"type": "select", "name": "signal_type", "label": "Base Signal", "options": [
                {"value": "sine", "label": "Sine Wave"},
                {"value": "square", "label": "Square Wave"},
                {"value": "triangle", "label": "Triangle Wave"},
                {"value": "sawtooth", "label": "Sawtooth Wave"},
                {"value": "unit_step", "label": "Unit Step u(t)"},
                {"value": "impulse", "label": "Impulse δ(t)"},
                {"value": "exponential_decay", "label": "Exponential Decay"},
                {"value": "gaussian", "label": "Gaussian Pulse"},
                {"value": "sinc", "label": "Sinc Function"},
                {"value": "ramp", "label": "Ramp r(t)"},
            ], "default": "sine", "group": "Signal"},
            {"type": "slider", "name": "frequency", "label": "Frequency", "min": 0.5, "max": 10.0, "step": 0.1, "default": 1.0, "unit": "Hz", "group": "Signal", "visible_when": {"signal_type": ["sine", "square", "triangle", "sawtooth", "exponential_decay", "gaussian", "sinc"]}},

            # Transformations
            {"type": "slider", "name": "amplitude", "label": "Amplitude A", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Transformations", "description": "A in A·f(t)"},
            {"type": "slider", "name": "time_scale", "label": "Time Scale a", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Transformations", "description": "a in f(a·t)"},
            {"type": "slider", "name": "time_shift", "label": "Time Shift t₀", "min": -5.0, "max": 5.0, "step": 0.1, "default": 0.0, "unit": "s", "group": "Transformations", "description": "t₀ in f(t - t₀)"},
            {"type": "checkbox", "name": "time_reverse", "label": "Time Reverse f(−t)", "default": False, "group": "Transformations"},
            {"type": "slider", "name": "dc_offset", "label": "DC Offset", "min": -2.0, "max": 2.0, "step": 0.1, "default": 0.0, "group": "Transformations"},

            # Analysis
            {"type": "checkbox", "name": "show_decomposition", "label": "Show Even/Odd Decomposition", "default": False, "group": "Analysis"},
        ],
        "default_params": {
            "signal_type": "sine",
            "frequency": 1.0,
            "amplitude": 1.0,
            "time_scale": 1.0,
            "time_shift": 0.0,
            "time_reverse": False,
            "dc_offset": 0.0,
            "show_decomposition": False,
        },
        "plots": [
            {"id": "original", "title": "Original Signal f(t)", "description": "Base signal before any transformations"},
            {"id": "transformed", "title": "Transformed Signal", "description": "Signal after applying all operations, with original ghost overlay"},
            {"id": "decomposition", "title": "Even/Odd Decomposition", "description": "Even and odd components of the original signal"},
        ],
    },
    # =========================================================================
    # 18. FEEDBACK & CONVERGENCE EXPLORER
    # =========================================================================
    {
        "id": "feedback_convergence",
        "name": "Feedback & Convergence Explorer",
        "description": "Explore how a single feedback loop with gain p\u2080 creates geometric sequences. Watch the impulse response y[n] = p\u2080\u207f converge or diverge as you adjust the pole, and trace the signal path cycle by cycle through the feedback loop.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f501",
        "tags": ["feedback", "convergence", "divergence", "geometric", "impulse response", "poles", "modes", "discrete-time"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "p0", "label": "Feedback Gain p\u2080", "min": -2.0, "max": 2.0, "step": 0.01, "default": 0.5, "unit": "", "group": "Feedback Loop"},
            {"type": "slider", "name": "num_samples", "label": "Number of Samples", "min": 5, "max": 30, "step": 1, "default": 15, "unit": "", "group": "Display"},
            {"type": "checkbox", "name": "show_envelope", "label": "Show Envelope \u00b1|p\u2080|\u207f", "default": True, "group": "Display"},
            {"type": "checkbox", "name": "show_unit_circle", "label": "Show |p\u2080|=1 Boundary", "default": False, "group": "Display"},
            {"type": "button", "name": "play_pause", "label": "Play", "group": "Playback"},
            {"type": "button", "name": "step_backward", "label": "Step Back", "group": "Playback"},
            {"type": "button", "name": "step_forward", "label": "Step Forward", "group": "Playback"},
            {"type": "button", "name": "reset_animation", "label": "Reset Animation", "group": "Playback"},
            {"type": "slider", "name": "animation_speed", "label": "Animation Speed", "min": 0.1, "max": 4.0, "step": 0.1, "default": 0.1, "unit": "x", "group": "Playback"},
        ],
        "default_params": {
            "p0": 0.5,
            "num_samples": 15,
            "animation_speed": 0.1,
            "show_envelope": True,
            "show_unit_circle": False,
        },
        "plots": [
            {"id": "impulse_response", "title": "Impulse Response", "description": "Stem plot of y[n] = p\u2080\u207f \u2014 green for converging, red for diverging"},
            {"id": "geometric_sum", "title": "Partial Sum", "description": "Cumulative sum S[n] = \u03a3 p\u2080\u1d4f showing geometric series convergence"},
        ],
    },

    # =========================================================================
    # 16. SAMPLING & RECONSTRUCTION EXPLORER
    # =========================================================================
    {
        "id": "sampling_reconstruction",
        "name": "Sampling & Reconstruction",
        "description": "See what happens when you digitize a signal. Adjust the sampling rate and watch the frequency spectrum reveal whether you capture the signal faithfully or corrupt it through aliasing.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f4f6",
        "tags": ["sampling", "reconstruction", "nyquist", "interpolation", "sinc", "zero-order hold", "DAC"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "signal_type", "label": "Signal Preset", "options": [
                {"value": "sine", "label": "Pure Sine"},
                {"value": "sum_of_sines", "label": "Sum of Sines (f\u2080 + f\u2080+4 Hz)"},
                {"value": "square", "label": "Square Wave"},
                {"value": "triangle", "label": "Triangle Wave"},
                {"value": "chirp", "label": "Chirp (Frequency Sweep)"},
                {"value": "custom_multitone", "label": "Multi-tone (1 + 4 + 9 Hz)"},
            ], "default": "sum_of_sines", "group": "Signal"},
            {"type": "slider", "name": "signal_frequency", "label": "Primary Frequency", "min": 0.5, "max": 20.0, "step": 0.1, "default": 3.0, "unit": "Hz", "group": "Signal"},
            {"type": "slider", "name": "sampling_frequency", "label": "Sampling Frequency (fs)", "min": 1.0, "max": 100.0, "step": 0.5, "default": 20.0, "unit": "Hz", "group": "Sampling"},
            {"type": "slider", "name": "time_window", "label": "Time Window", "min": 0.5, "max": 5.0, "step": 0.1, "default": 2.0, "unit": "s", "group": "Display"},
            {"type": "checkbox", "name": "show_zoh", "label": "Zero-Order Hold", "default": False, "group": "Reconstruction Methods"},
            {"type": "checkbox", "name": "show_linear", "label": "Linear Interpolation", "default": False, "group": "Reconstruction Methods"},
            {"type": "checkbox", "name": "show_sinc", "label": "Ideal Sinc", "default": True, "group": "Reconstruction Methods"},
            {"type": "checkbox", "name": "show_original", "label": "Show Original Signal", "default": True, "group": "Display"},
            {"type": "checkbox", "name": "show_error", "label": "Show Error Plot", "default": False, "group": "Display"},
        ],
        "default_params": {
            "signal_type": "sum_of_sines",
            "signal_frequency": 3.0,
            "sampling_frequency": 20.0,
            "time_window": 2.0,
            "show_zoh": False,
            "show_linear": False,
            "show_sinc": True,
            "show_original": True,
            "show_error": False,
        },
        "plots": [
            {"id": "sampling", "title": "Sampling", "description": "Continuous signal with discrete sample points"},
            {"id": "spectrum", "title": "Frequency Spectrum", "description": "Original spectrum and spectral copies from sampling — aliasing visible when copies overlap"},
            {"id": "reconstruction", "title": "Reconstruction", "description": "Comparison of ZOH, linear, and sinc reconstruction methods"},
            {"id": "error", "title": "Reconstruction Error", "description": "Error between original and each reconstruction method"},
        ],
    },
    # =========================================================================
    # 17. SPRING MASS DAMPER SYSTEM
    # =========================================================================
    {
        "id": "mass_spring_system",
        "name": "Spring Mass Damper System",
        "description": (
            "Animated mass-spring-damper with swappable controllers. In passive mode, watch base "
            "excitation drive the mass. Switch to PID, LQR, Pole Placement, or LQG to see active "
            "force control track a step reference or regulate from displaced initial conditions."
        ),
        "category": "Control Systems",
        "thumbnail": "\U0001f529",
        "tags": ["mass-spring", "damper", "oscillation", "second-order", "resonance",
                 "natural frequency", "damping ratio", "ODE", "PID", "LQR", "pole placement", "LQG"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "mass", "label": "Mass (m)", "min": 0.1, "max": 5.0,
             "step": 0.1, "default": 1.0, "unit": "kg", "group": "System"},
            {"type": "slider", "name": "spring_constant", "label": "Spring Constant (k)", "min": 1, "max": 100,
             "step": 1, "default": 10, "unit": "N/m", "group": "System"},
            {"type": "slider", "name": "damping", "label": "Damping (b)", "min": 0, "max": 10,
             "step": 0.1, "default": 0.5, "unit": "Ns/m", "group": "System"},
            {"type": "select", "name": "input_type", "label": "Input Waveform", "options": [
                {"value": "step", "label": "Step Input"},
                {"value": "sinusoid", "label": "Sinusoidal"},
                {"value": "impulse", "label": "Impulse"},
                {"value": "none", "label": "Free Response"},
            ], "default": "step", "group": "Input"},
            {"type": "slider", "name": "input_frequency", "label": "Input Frequency", "min": 0.1, "max": 10.0,
             "step": 0.1, "default": 1.0, "unit": "Hz", "group": "Input",
             "visible_when": {"input_type": "sinusoid"}},
            {"type": "slider", "name": "input_amplitude", "label": "Amplitude / Initial Disp.", "min": 0.1, "max": 2.0,
             "step": 0.1, "default": 1.0, "unit": "m", "group": "Input"},
            {"type": "slider", "name": "simulation_time", "label": "Duration", "min": 2, "max": 20,
             "step": 1, "default": 10, "unit": "s", "group": "Simulation"},
            # Controller selection
            {"type": "select", "name": "controller", "label": "Controller",
             "options": [
                 {"value": "none", "label": "No Control (Passive)"},
                 {"value": "pid", "label": "PID"},
                 {"value": "lqr", "label": "LQR (Optimal)"},
                 {"value": "pole_placement", "label": "Pole Placement"},
                 {"value": "lqg", "label": "LQG (Observer)"},
             ],
             "default": "none", "group": "Controller"},
            # PID
            {"type": "slider", "name": "pid_Kp", "label": "Kp", "min": 0, "max": 200,
             "step": 1, "default": 50, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid_Ki", "label": "Ki", "min": 0, "max": 50,
             "step": 0.5, "default": 10, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid_Kd", "label": "Kd", "min": 0, "max": 50,
             "step": 0.5, "default": 15, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            # LQR
            {"type": "slider", "name": "lqr_q_y", "label": "Q₁₁ (position weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_q_ydot", "label": "Q₂₂ (velocity weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_r", "label": "R (effort cost)", "min": 0.01, "max": 10,
             "step": 0.01, "default": 0.1, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            # Pole Placement
            {"type": "slider", "name": "pp_real", "label": "Dominant pole real part", "min": -20, "max": -0.5,
             "step": 0.1, "default": -5.0, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            {"type": "slider", "name": "pp_spread", "label": "Pole spread factor", "min": 1.0, "max": 3.0,
             "step": 0.1, "default": 1.5, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            # LQG
            {"type": "slider", "name": "lqg_q_y", "label": "Q₁₁ (position weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 10.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_q_ydot", "label": "Q₂₂ (velocity weight)", "min": 0.1, "max": 100,
             "step": 0.1, "default": 1.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_r", "label": "R (effort cost)", "min": 0.01, "max": 10,
             "step": 0.01, "default": 0.1, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_process_noise", "label": "Kalman Q (process σ²)", "description": "Kalman-filter design weight: the process-noise variance the observer assumes. No noise is added to the simulated plant.", "min": 0.001, "max": 1.0,
             "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_sensor_noise", "label": "Kalman R (sensor σ²)", "description": "Kalman-filter design weight: the sensor-noise variance the observer assumes. No noise is added to the simulated measurements.", "min": 0.001, "max": 1.0,
             "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
        ],
        "default_params": {
            "mass": 1.0, "spring_constant": 10.0, "damping": 0.5,
            "input_type": "step", "input_frequency": 1.0, "input_amplitude": 1.0,
            "simulation_time": 10.0, "controller": "none",
            "pid_Kp": 50, "pid_Ki": 10, "pid_Kd": 15,
            "lqr_q_y": 10.0, "lqr_q_ydot": 1.0, "lqr_r": 0.1,
            "pp_real": -5.0, "pp_spread": 1.5,
            "lqg_q_y": 10.0, "lqg_q_ydot": 1.0, "lqg_r": 0.1,
            "lqg_process_noise": 0.01, "lqg_sensor_noise": 0.01,
        },
        "plots": [
            {"id": "response", "title": "System Response", "description": "Input/reference and output overlaid"},
            {"id": "phase_portrait", "title": "Phase Portrait", "description": "y vs y' trajectory in phase plane"},
            {"id": "energy", "title": "Energy Analysis", "description": "Kinetic, potential, dissipated, and total energy"},
            {"id": "control_force", "title": "Control Force", "description": "Applied force F(t) — only shown with active controller"},
        ],
    },
    # =========================================================================
    # 18. DT DIFFERENCE EQUATION STEP-BY-STEP SOLVER
    # =========================================================================
    {
        "id": "dt_difference_equation",
        "name": "DT Difference Equation Solver",
        "description": "Step-by-step evaluation of discrete-time difference equations with synchronized block diagram visualization. Watch signal values propagate through gain, delay, and adder blocks one sample at a time. For the recursive equations, load an initial condition y[−1] into the feedback delay and split the output into zero-input and zero-state responses.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f522",
        "tags": ["difference equation", "discrete-time", "block diagram", "step-by-step", "impulse response", "accumulator", "initial conditions", "zero-input response", "zero-state response"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "equation_preset", "label": "Difference Equation", "options": [
                {"value": "difference_machine", "label": "Difference Machine: y[n] = x[n] \u2212 x[n\u22121]"},
                {"value": "accumulator", "label": "Accumulator: y[n] = x[n] + y[n\u22121]"},
                {"value": "moving_average", "label": "Moving Average: y[n] = (x[n]+x[n\u22121])/2"},
                {"value": "leaky_integrator", "label": "Leaky Integrator: y[n] = 0.9y[n\u22121]+0.1x[n]"},
            ], "default": "difference_machine", "group": "Equation"},
            {"type": "select", "name": "input_signal", "label": "Input Signal", "options": [
                {"value": "impulse", "label": "Unit Impulse \u03b4[n]"},
                {"value": "step", "label": "Unit Step u[n]"},
                {"value": "ramp", "label": "Ramp n\u00b7u[n]"},
            ], "default": "impulse", "group": "Input Signal"},
            # Initial condition = auxiliary condition y[-1], held in the feedback delay at n = 0
            # (O&W 2.4.2, O&S 2.5). Recursive presets only: a non-recursive equation (N = 0)
            # needs no auxiliary conditions. 0 = initial rest (original behaviour).
            {"type": "slider", "name": "ic_y_minus_1", "label": "y[−1] (stored in delay)", "min": -5.0, "max": 5.0, "step": 0.1, "default": 0.0, "group": "Initial Conditions",
             "visible_when": {"equation_preset": ["accumulator", "leaky_integrator"]},
             "description": "Initial condition: the past output y[−1] held in the feedback delay at n = 0. 0 = initial rest."},
            {"type": "checkbox", "name": "show_decomposition", "label": "Show zero-input + zero-state split", "default": False, "group": "Initial Conditions",
             "visible_when": {"equation_preset": ["accumulator", "leaky_integrator"]},
             "description": "Plot the zero-input response (IC only, x = 0) and the zero-state response (input only, IC = 0); their sum is the output."},
            {"type": "slider", "name": "animation_speed", "label": "Animation Speed", "min": 0.5, "max": 3.0, "step": 0.5, "default": 1.0, "unit": "x", "group": "Playback"},
            {"type": "button", "name": "step_forward", "label": "Step Forward", "group": "Playback"},
            {"type": "button", "name": "step_backward", "label": "Step Back", "group": "Playback"},
            {"type": "button", "name": "restart", "label": "Rewind", "group": "Playback"},  # rewind, keep settings (BUG-207)
            {"type": "button", "name": "play_pause", "label": "Play", "group": "Playback"},
        ],
        "default_params": {
            "equation_preset": "difference_machine",
            "input_signal": "impulse",
            "ic_y_minus_1": 0.0,
            "show_decomposition": False,
            "animation_speed": 1.0,
        },
        "plots": [
            {"id": "input_signal", "title": "Input Signal x[n]", "description": "Discrete input signal stem plot, growing incrementally"},
            {"id": "output_signal", "title": "Output Signal y[n]", "description": "Computed output signal stem plot, growing incrementally; a y[−1] initial condition is drawn at n = −1"},
            {"id": "decomposition", "title": "Zero-Input + Zero-State Decomposition", "description": "Recursive equations, when the split is enabled: y[n] = y_zi[n] + y_zs[n]"},
        ],
    },
    # =========================================================================
    # 19. POLYNOMIAL MULTIPLICATION VISUALIZER
    # =========================================================================
    {
        "id": "polynomial_multiplication",
        "name": "Polynomial Multiplication",
        "description": "Visualize the tabular/anti-diagonal method for multiplying two operator series (1 + aR + a²R² + …) × (1 + bR + b²R² + …). Watch how collecting terms along anti-diagonals produces the combined unit-sample response of cascaded first-order systems.",
        "category": "Signal Processing",
        "thumbnail": "\u2716",
        "tags": ["polynomial", "multiplication", "operator series", "cascade", "convolution", "anti-diagonal", "impulse response", "first-order"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "pole_a", "label": "Pole a", "min": -0.95, "max": 0.95, "step": 0.05, "default": 0.5, "group": "System Poles"},
            {"type": "slider", "name": "pole_b", "label": "Pole b", "min": -0.95, "max": 0.95, "step": 0.05, "default": 0.3, "group": "System Poles"},
            {"type": "slider", "name": "num_terms", "label": "Number of Terms", "min": 3, "max": 10, "step": 1, "default": 6, "group": "Display"},
            {"type": "select", "name": "view_mode", "label": "View Mode", "options": [
                {"value": "tabular", "label": "Tabular (Anti-Diagonal)"},
                {"value": "graphical", "label": "Graphical (Cascade)"},
            ], "default": "tabular", "group": "Display"},
        ],
        "default_params": {
            "pole_a": 0.5,
            "pole_b": 0.3,
            "num_terms": 6,
            "view_mode": "tabular",
        },
        "plots": [
            {"id": "h1_response", "title": "h₁[n] = aⁿ", "description": "Impulse response of first system (pole at a)"},
            {"id": "h2_response", "title": "h₂[n] = bⁿ", "description": "Impulse response of second system (pole at b)"},
            {"id": "combined_response", "title": "Combined cₙ", "description": "Combined unit-sample response from anti-diagonal sums"},
        ],
    },
    # =========================================================================
    # 20. OPERATOR ALGEBRA VISUALIZER
    # =========================================================================
    {
        "id": "operator_algebra",
        "name": "Operator Algebra Visualizer",
        "description": "Explore the R-operator (delay operator) algebra for discrete-time systems. Type an operator polynomial like (1-R)^2 and instantly see the expanded form, factored form, difference equation, block diagram, and impulse response.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f522",
        "tags": ["R-operator", "delay", "difference equation", "polynomial", "discrete-time", "impulse response", "block diagram"],
        "has_simulator": True,
        "controls": [
            {"type": "expression", "name": "expression", "label": "Operator Polynomial P(R)", "default": "(1-R)^2", "placeholder": "e.g. (1-R)^2, 1+2R+R^2", "group": "Expression"},
            {"type": "slider", "name": "num_samples", "label": "Impulse Response Length", "min": 5, "max": 40, "step": 1, "default": 15, "unit": "samples", "group": "Display"},
        ],
        "default_params": {
            "expression": "(1-R)^2",
            "num_samples": 15,
        },
        "plots": [
            {"id": "impulse_response", "title": "Impulse Response h[n]", "description": "Stem plot of the system impulse response (coefficients of the operator polynomial)"},
        ],
    },
    # =========================================================================
    # 21. POLE BEHAVIOR EXPLORER
    # =========================================================================
    {
        "id": "pole_behavior",
        "name": "Pole Behavior Explorer",
        "description": "Drag a pole along the real number line and watch the first-order DT system response y[n] = p\u2080\u207f u[n] update in real time. See how pole location determines convergence, divergence, and alternating-sign behavior. Quiz mode tests your intuition.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f3af",
        "tags": ["poles", "discrete-time", "stability", "convergence", "first-order", "z-transform", "unit sample response"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "pole_position", "label": "Pole Position (p\u2080)", "min": -2.0, "max": 2.0, "step": 0.01, "default": 0.5, "group": "Pole", "visible_when": {"mode": "explore"}},
            {"type": "slider", "name": "num_samples", "label": "Number of Samples", "min": 10, "max": 50, "step": 1, "default": 20, "group": "Display"},
            {"type": "checkbox", "name": "show_envelope", "label": "Show Envelope |\u2009p\u2080\u2009|\u207f", "default": False, "group": "Display", "visible_when": {"mode": "explore"}},
            {"type": "select", "name": "mode", "label": "Mode", "options": [
                {"value": "explore", "label": "Explore"},
                {"value": "quiz", "label": "Quiz"},
            ], "default": "explore", "group": "Mode"},
            {"type": "button", "name": "new_quiz", "label": "New Question", "group": "Quiz", "visible_when": {"mode": "quiz"}},
        ],
        "default_params": {
            "pole_position": 0.5,
            "num_samples": 20,
            "show_envelope": False,
            "mode": "explore",
        },
        "plots": [
            {"id": "stem_plot", "title": "Unit-Sample Response", "description": "Stem plot of y[n] = p\u2080\u207f u[n] showing the system's impulse response as the pole moves"},
        ],
    },
    # =========================================================================
    # 22. CYCLIC PATH DETECTOR
    # =========================================================================
    {
        "id": "cyclic_path_detector",
        "name": "Cyclic Path Detector",
        "description": "Detect cyclic signal paths in block diagrams. Identify feedback loops, classify systems as FIR or IIR, and test your understanding in quiz mode.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f517",
        "tags": ["cyclic paths", "feedback", "FIR", "IIR", "block diagram", "acyclic", "discrete-time", "operator"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "preset", "label": "Diagram Preset", "options": [
                {"value": "difference", "label": "Difference Machine"},
                {"value": "accumulator", "label": "Accumulator"},
                {"value": "cascaded_diff", "label": "Cascaded Difference"},
                {"value": "slide48_a", "label": "Quiz \u2014 System A"},
                {"value": "slide48_b", "label": "Quiz \u2014 System B"},
                {"value": "slide48_c", "label": "Quiz \u2014 System C"},
                {"value": "slide48_d", "label": "Quiz \u2014 System D"},
            ], "default": "difference", "group": "Diagram"},
            {"type": "select", "name": "mode", "label": "Mode", "options": [
                {"value": "explore", "label": "Explore"},
                {"value": "quiz", "label": "Quiz"},
            ], "default": "explore", "group": "Mode"},
            {"type": "checkbox", "name": "show_cycles", "label": "Highlight Cycles", "default": True, "group": "Display", "visible_when": {"mode": "explore"}},
            {"type": "slider", "name": "impulse_steps", "label": "Impulse Response Steps", "min": 5, "max": 30, "step": 1, "default": 15, "unit": "steps", "group": "Analysis"},
            {"type": "button", "name": "new_quiz", "label": "New Question", "group": "Quiz", "visible_when": {"mode": "quiz"}},
        ],
        "default_params": {
            "preset": "difference",
            "mode": "explore",
            "show_cycles": True,
            "impulse_steps": 15,
        },
        "plots": [
            {"id": "impulse_response", "title": "Impulse Response h[n]", "description": "Stem plot showing FIR (finite) vs IIR (infinite) impulse response"},
        ],
    },
    # =========================================================================
    # CASCADE & PARALLEL DECOMPOSITION
    # =========================================================================
    {
        "id": "cascade_parallel",
        "name": "Cascade & Parallel Decomposition",
        "description": "Decompose a second-order DT system into cascade (series) and parallel (partial fraction) forms. Watch step-by-step factoring of the operator polynomial and see that all three representations produce the same impulse response.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f500",
        "tags": [
            "decomposition", "cascade", "parallel", "partial fractions",
            "poles", "transfer function", "DT", "impulse response", "modes",
            "second order", "factoring",
        ],
        "has_simulator": True,
        "controls": [
            {
                "type": "slider", "name": "a1", "label": "a\u2081 (Feedback Coeff 1)",
                "min": -2.0, "max": 2.0, "step": 0.01, "default": 1.6,
                "unit": "", "group": "System Coefficients",
                "description": "First feedback coefficient in y[n] = a\u2081 y[n-1] + a\u2082 y[n-2] + x[n]",
            },
            {
                "type": "slider", "name": "a2", "label": "a\u2082 (Feedback Coeff 2)",
                "min": -1.0, "max": 1.0, "step": 0.01, "default": -0.63,
                "unit": "", "group": "System Coefficients",
                "description": "Second feedback coefficient",
            },
            {
                "type": "button", "name": "decompose",
                "label": "Decompose \u2192", "group": "Animation",
            },
            {
                "type": "button", "name": "reset_decomposition",
                "label": "Reset Steps", "group": "Animation",
            },
        ],
        "default_params": {"a1": 1.6, "a2": -0.63},
        "plots": [
            {"id": "original_response", "title": "Original Form: h[n]", "description": "Impulse response computed directly from the difference equation"},
            {"id": "cascade_response", "title": "Cascade Form: h\u2081[n] * h\u2082[n]", "description": "Impulse response from convolving two first-order responses"},
            {"id": "parallel_response", "title": "Parallel Form: A\u2081p\u2081\u207f + A\u2082p\u2082\u207f", "description": "Impulse response from partial fraction sum"},
            {"id": "individual_modes", "title": "Individual Modes", "description": "Geometric modes shown separately with sum overlay"},
        ],
    },
    # =========================================================================
    # FUNDAMENTAL MODES SUPERPOSITION
    # =========================================================================
    {
        "id": "fundamental_modes",
        "name": "Fundamental Modes Superposition",
        "description": "Visualize how any Nth-order DT system's unit-sample response is a weighted sum of N fundamental modes (geometric sequences). Adjust poles and weights to see how individual modes A\u2096\u00b7p\u2096\u207f combine into the total response y[n] = \u03a3A\u2096\u00b7p\u2096\u207f.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f4ca",
        "tags": [
            "poles", "modes", "superposition", "discrete-time",
            "partial fractions", "geometric sequences", "impulse response",
            "DT systems", "parallel form",
        ],
        "has_simulator": True,
        "controls": [
            {
                "type": "select", "name": "system_order", "label": "System Order",
                "options": [
                    {"value": "2", "label": "2 Poles"},
                    {"value": "3", "label": "3 Poles"},
                    {"value": "4", "label": "4 Poles"},
                ],
                "default": "2", "group": "System",
                "description": "Number of poles (fundamental modes)",
            },
            {
                "type": "select", "name": "mode", "label": "Mode",
                "options": [
                    {"value": "explore", "label": "Explore"},
                    {"value": "reconstruct", "label": "Reconstruct Challenge"},
                ],
                "default": "explore", "group": "System",
                "description": "Explore modes freely or match a mystery signal",
            },
            {
                "type": "slider", "name": "num_samples", "label": "Samples",
                "min": 5, "max": 50, "step": 1, "default": 25,
                "unit": "", "group": "Display",
                "description": "Number of discrete-time samples to display",
            },
            {
                "type": "slider", "name": "p1", "label": "Pole p\u2081",
                "min": -1.5, "max": 1.5, "step": 0.01, "default": 0.9,
                "unit": "", "group": "Poles",
                "description": "Location of pole 1 on the real line",
            },
            {
                "type": "slider", "name": "p2", "label": "Pole p\u2082",
                "min": -1.5, "max": 1.5, "step": 0.01, "default": 0.7,
                "unit": "", "group": "Poles",
                "description": "Location of pole 2 on the real line",
            },
            {
                "type": "slider", "name": "p3", "label": "Pole p\u2083",
                "min": -1.5, "max": 1.5, "step": 0.01, "default": -0.5,
                "unit": "", "group": "Poles",
                "description": "Location of pole 3 on the real line",
                "visible_when": {"system_order": ["3", "4"]},
            },
            {
                "type": "slider", "name": "p4", "label": "Pole p\u2084",
                "min": -1.5, "max": 1.5, "step": 0.01, "default": 0.3,
                "unit": "", "group": "Poles",
                "description": "Location of pole 4 on the real line",
                "visible_when": {"system_order": ["4"]},
            },
            {
                "type": "slider", "name": "A1", "label": "Weight A\u2081",
                "min": -5.0, "max": 5.0, "step": 0.1, "default": 4.5,
                "unit": "", "group": "Weights",
                "description": "Partial-fraction coefficient for mode 1",
            },
            {
                "type": "slider", "name": "A2", "label": "Weight A\u2082",
                "min": -5.0, "max": 5.0, "step": 0.1, "default": -3.5,
                "unit": "", "group": "Weights",
                "description": "Partial-fraction coefficient for mode 2",
            },
            {
                "type": "slider", "name": "A3", "label": "Weight A\u2083",
                "min": -5.0, "max": 5.0, "step": 0.1, "default": 1.0,
                "unit": "", "group": "Weights",
                "description": "Partial-fraction coefficient for mode 3",
                "visible_when": {"system_order": ["3", "4"]},
            },
            {
                "type": "slider", "name": "A4", "label": "Weight A\u2084",
                "min": -5.0, "max": 5.0, "step": 0.1, "default": 1.0,
                "unit": "", "group": "Weights",
                "description": "Partial-fraction coefficient for mode 4",
                "visible_when": {"system_order": ["4"]},
            },
            {
                "type": "select", "name": "difficulty", "label": "Difficulty",
                "options": [
                    {"value": "easy", "label": "Easy (2 poles)"},
                    {"value": "medium", "label": "Medium (3 poles)"},
                    {"value": "hard", "label": "Hard (4 poles)"},
                ],
                "default": "easy", "group": "Challenge",
                "description": "Challenge difficulty level",
                "visible_when": {"mode": "reconstruct"},
            },
            {
                "type": "button", "name": "new_challenge",
                "label": "New Challenge", "group": "Challenge",
                "visible_when": {"mode": "reconstruct"},
            },
            {
                "type": "button", "name": "show_answer",
                "label": "Reveal Answer", "group": "Challenge",
                "visible_when": {"mode": "reconstruct"},
            },
        ],
        "default_params": {
            "system_order": "2",
            "mode": "explore",
            "num_samples": 25,
            "p1": 0.9,
            "p2": 0.7,
            "p3": -0.5,
            "p4": 0.3,
            "A1": 4.5,
            "A2": -3.5,
            "A3": 1.0,
            "A4": 1.0,
            "difficulty": "easy",
        },
        "plots": [
            {"id": "modes_overlay", "title": "Fundamental Modes & Total Response", "description": "Stem plot showing each mode A\u2096\u00b7p\u2096\u207f as colored stems, with the total y[n] in white"},
            {"id": "pole_map", "title": "Pole Locations (Z-Plane)", "description": "Poles on the z-plane with unit circle stability boundary"},
            {"id": "mode_envelopes", "title": "Mode Competition (Amplitude Envelopes)", "description": "Envelope |A\u2096\u00b7p\u2096\u207f| showing which mode dominates at each time step"},
        ],
        "sticky_controls": True,
    },
    # =========================================================================
    # DT ↔ CT SIDE-BY-SIDE COMPARATOR
    # =========================================================================
    {
        "id": "dt_ct_comparator",
        "name": "DT \u2194 CT Comparator",
        "description": "Puts the same number p into two different first-order systems: the DT system H(z) = 1/(1 \u2212 p z\u207b\u00b9) with impulse response p\u207f u[n] (stable exactly when |p| < 1) and the CT system H(s) = 1/(s \u2212 p) with e\u1d56\u1d57 u(t) (stable exactly when Re(p) < 0) \u2014 the same number, two different worlds. They are not a sampling pair: sampling e\u1d56\u1d57 every T seconds gives the DT pole z = e\u1d56\u1d40, not p.",
        "category": "Signal Processing",
        "thumbnail": "\u2696\ufe0f",
        "tags": ["DT", "CT", "poles", "stability", "unit circle", "s-plane", "impulse response", "exponential", "comparison"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "p", "label": "Pole Value (p)", "min": -2.0, "max": 2.0, "step": 0.01, "default": 0.5, "unit": "", "group": "Pole", "description": "The same number is used as the DT pole (z = p) and the CT pole (s = p); the two systems are not related by sampling"},
            {"type": "slider", "name": "num_samples", "label": "DT Samples", "min": 5, "max": 30, "step": 1, "default": 20, "unit": "", "group": "Display"},
            {"type": "slider", "name": "ct_duration", "label": "CT Duration", "min": 1.0, "max": 8.0, "step": 0.5, "default": 4.0, "unit": "s", "group": "Display"},
            {"type": "checkbox", "name": "show_envelope", "label": "Show Envelope", "default": True, "group": "Display"},
            {"type": "select", "name": "mode", "label": "Mode", "options": [
                {"value": "explore", "label": "Explore"},
                {"value": "quiz", "label": "Quiz"},
            ], "default": "explore", "group": "Mode"},
            {"type": "button", "name": "new_quiz", "label": "New Question", "group": "Quiz", "visible_when": {"mode": "quiz"}},
        ],
        "default_params": {
            "p": 0.5,
            "num_samples": 20,
            "ct_duration": 4.0,
            "show_envelope": True,
            "mode": "explore",
        },
        "plots": [
            {"id": "dt_response", "title": "DT: y[n] = p\u207f u[n]", "description": "Stem plot of the discrete-time impulse response"},
            {"id": "ct_response", "title": "CT: y(t) = e\u1d56\u1d57 u(t)", "description": "Continuous-time impulse response curve"},
        ],
    },
    # =========================================================================
    # UNIT IMPULSE CONSTRUCTION LAB
    # =========================================================================
    {
        "id": "impulse_construction",
        "name": "Unit Impulse Construction",
        "description": "Build intuition for the Dirac delta function by watching rectangular pulses p\u03b5(t) of width 2\u03b5 and height 1/(2\u03b5) \u2014 always unit area \u2014 converge to \u03b4(t) as \u03b5\u21920. See the integral converge to u(t), pass the pulse through a first-order CT system, and contrast with the 'bad' building block w(t).",
        "category": "Signal Processing",
        "thumbnail": "\u26a1",
        "tags": ["impulse", "delta function", "Dirac delta", "unit step", "limiting process", "continuous-time", "rectangular pulse", "system response"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "epsilon", "label": "Pulse Half-Width (\u03b5)", "min": 0.01, "max": 1.0, "step": 0.01, "default": 0.5, "unit": "s", "group": "Pulse Shape"},
            {"type": "select", "name": "mode", "label": "View Mode", "options": [
                {"value": "construction", "label": "Delta Construction"},
                {"value": "system_response", "label": "System Response"},
                {"value": "contrast", "label": "Contrast: Bad Building Block"},
            ], "default": "construction", "group": "Mode"},
            {"type": "slider", "name": "system_pole", "label": "System Pole (p)", "min": -5.0, "max": -0.1, "step": 0.1, "default": -1.0, "group": "System", "visible_when": {"mode": "system_response"}},
            {"type": "checkbox", "name": "show_limit", "label": "Show Ideal Limit", "default": True, "group": "Display"},
        ],
        "default_params": {
            "epsilon": 0.5,
            "mode": "construction",
            "system_pole": -1.0,
            "show_limit": True,
        },
        "plots": [
            {"id": "pulse_plot", "title": "Rectangular Pulse p\u03b5(t)", "description": "Unit-area rectangular pulse of width 2\u03b5 and height 1/(2\u03b5)"},
            {"id": "integral_plot", "title": "Running Integral", "description": "Cumulative integral converging to the unit step u(t)"},
            {"id": "system_output", "title": "System Output", "description": "Output when p\u03b5(t) is passed through a first-order CT system"},
            {"id": "contrast_plot", "title": "Contrast: w(t)", "description": "The 'bad' building block w(t) = 1 at t=0 only, whose integral is zero"},
        ],
    },
    # =========================================================================
    # CT IMPULSE RESPONSE BUILDER
    # =========================================================================
    {
        "id": "ct_impulse_response",
        "name": "CT Impulse Response Builder",
        "description": "Build the continuous-time impulse response e^(pt)u(t) term-by-term from the Taylor/operator series expansion A(1 + pA + p\u00b2A\u00b2 + \u2026)\u03b4(t). The series converges for every p: the partial sums approach a decaying exponential for stable poles (p < 0) and a growing one for unstable poles (p > 0).",
        "category": "Signal Processing",
        "thumbnail": "\u2211",
        "tags": [
            "impulse response", "continuous-time", "operator", "Taylor series",
            "exponential", "convergence", "feedback", "CT", "s-plane", "poles",
        ],
        "has_simulator": True,
        "controls": [
            {
                "type": "slider", "name": "pole_p", "label": "Pole Value p",
                "min": -5.0, "max": 5.0, "step": 0.1, "default": -2.0,
                "unit": "", "group": "System",
                "description": "CT pole location on the real axis",
            },
            {
                "type": "slider", "name": "num_terms", "label": "Max Terms",
                "min": 1, "max": 20, "step": 1, "default": 10,
                "unit": "", "group": "Display",
                "description": "Maximum number of Taylor series terms to add",
            },
            {
                "type": "checkbox", "name": "show_all_partials",
                "label": "Show All Partial Sums", "default": True,
                "group": "Display",
            },
            {
                "type": "checkbox", "name": "show_individual_terms",
                "label": "Show Individual Terms", "default": False,
                "group": "Display",
            },
            {
                "type": "button", "name": "add_term",
                "label": "\u25b6 Add Term", "group": "Animation",
            },
            {
                "type": "button", "name": "remove_term",
                "label": "\u25c0 Remove Term", "group": "Animation",
            },
            {
                "type": "button", "name": "reset_terms",
                "label": "\u21ba Reset Terms", "group": "Animation",
            },
        ],
        "default_params": {
            "pole_p": -2.0,
            "num_terms": 10,
            "show_all_partials": True,
            "show_individual_terms": False,
        },
        "plots": [
            {
                "id": "taylor_buildup",
                "title": "Taylor Series Buildup",
                "description": "Partial sums S_N(t) approaching e^(pt)u(t)",
            },
            {
                "id": "individual_terms",
                "title": "Individual Terms",
                "description": "Each Taylor term T_k(t) = (pt)^k / k!",
            },
        ],
    },
    # =========================================================================
    # COMPLEX POLES & SINUSOIDAL MODES
    # =========================================================================
    {
        "id": "complex_poles_modes",
        "name": "Complex Poles & Sinusoidal Modes",
        "description": "Visualize how complex conjugate poles of a CT second-order system (mass-spring-damper) produce sinusoidal oscillation from the superposition of two complex exponential modes. Explore s-plane pole locations, mode decomposition, Taylor series convergence, and the 3D helix of e^(j\u03c9t).",
        "category": "Control Systems",
        "thumbnail": "\U0001f30a",
        "tags": [
            "complex poles", "sinusoidal modes", "mass-spring", "damping",
            "s-plane", "complex exponential", "Taylor series", "helix",
            "conjugate poles", "second order", "continuous time", "impulse response",
        ],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            {"type": "slider", "name": "K", "label": "Spring Constant (K)", "min": 1, "max": 100, "step": 1, "default": 10, "unit": "N/m", "group": "Physical System"},
            {"type": "slider", "name": "M", "label": "Mass (M)", "min": 0.1, "max": 5.0, "step": 0.1, "default": 1.0, "unit": "kg", "group": "Physical System"},
            {"type": "slider", "name": "b", "label": "Damping (b)", "min": 0.0, "max": 10.0, "step": 0.1, "default": 0.0, "unit": "Ns/m", "group": "Physical System"},
            {"type": "slider", "name": "num_taylor_terms", "label": "Taylor Terms", "min": 1, "max": 15, "step": 1, "default": 5, "unit": "", "group": "Taylor Series"},
            {"type": "slider", "name": "time_window", "label": "Time Window", "min": 1, "max": 20, "step": 0.5, "default": 5, "unit": "s", "group": "Display"},
        ],
        "default_params": {"K": 10.0, "M": 1.0, "b": 0.0, "num_taylor_terms": 5, "time_window": 5.0},
        "plots": [
            {"id": "s_plane", "title": "S-Plane Poles", "description": "Complex conjugate pole locations with stability regions"},
            {"id": "mode_decomposition", "title": "Mode Decomposition", "description": "Two complex exponential modes and their real sum h(t)"},
            {"id": "taylor_convergence", "title": "Taylor Series Convergence", "description": "Partial sums of sin(\u03c9\u2080t) Taylor series"},
            {"id": "helix_3d", "title": "3D Complex Exponential Helix", "description": "e^(j\u03c9\u2080t) as a helix in (t, Re, Im) space with real projection"},
        ],
    },
    # =========================================================================
    # Z-TRANSFORM PROPERTIES LAB
    # =========================================================================
    {
        "id": "z_transform_properties",
        "name": "Z-Transform Properties Lab",
        "description": "Interactive demonstration of the four key Z-transform properties: linearity, time delay, multiply-by-n, and convolution. Pick signals from a library, apply a property, and see the operation in both time domain and z-domain simultaneously with animated convolution and ROC visualization.",
        "category": "Transforms",
        "thumbnail": "\u2124",
        "tags": [
            "z-transform", "linearity", "delay", "convolution",
            "ROC", "poles", "zeros", "discrete-time", "properties",
        ],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "signal_1", "label": "Signal x\u2081[n]", "options": [
                {"value": "impulse", "label": "\u03b4[n] (Impulse)"},
                {"value": "unit_step", "label": "u[n] (Unit Step)"},
                {"value": "geometric", "label": "a\u207f u[n] (Geometric)"},
                {"value": "ramp_geometric", "label": "n\u00b7a\u207f u[n] (Ramp)"},
                {"value": "cosine", "label": "cos(\u03c9\u2080n) u[n]"},
                {"value": "finite_121", "label": "[1, 2, 1] (Finite)"},
            ], "default": "unit_step", "group": "Signals"},
            {"type": "slider", "name": "signal_1_a", "label": "a (Signal 1)", "min": -0.95, "max": 0.95, "step": 0.05, "default": 0.5, "group": "Signals", "visible_when": {"signal_1": ["geometric", "ramp_geometric"]}},
            {"type": "slider", "name": "signal_1_omega0", "label": "\u03c9\u2080 (Signal 1)", "min": 0.1, "max": 3.0, "step": 0.1, "default": 1.0, "unit": "rad", "group": "Signals", "visible_when": {"signal_1": "cosine"}},

            {"type": "select", "name": "signal_2", "label": "Signal x\u2082[n]", "options": [
                {"value": "impulse", "label": "\u03b4[n] (Impulse)"},
                {"value": "unit_step", "label": "u[n] (Unit Step)"},
                {"value": "geometric", "label": "a\u207f u[n] (Geometric)"},
                {"value": "ramp_geometric", "label": "n\u00b7a\u207f u[n] (Ramp)"},
                {"value": "cosine", "label": "cos(\u03c9\u2080n) u[n]"},
                {"value": "finite_121", "label": "[1, 2, 1] (Finite)"},
            ], "default": "geometric", "group": "Signals", "visible_when": {"property": ["linearity", "convolution"]}},
            {"type": "slider", "name": "signal_2_a", "label": "a (Signal 2)", "min": -0.95, "max": 0.95, "step": 0.05, "default": 0.3, "group": "Signals", "visible_when": {"signal_2": ["geometric", "ramp_geometric"], "property": ["linearity", "convolution"]}},
            {"type": "slider", "name": "signal_2_omega0", "label": "\u03c9\u2080 (Signal 2)", "min": 0.1, "max": 3.0, "step": 0.1, "default": 1.0, "unit": "rad", "group": "Signals", "visible_when": {"signal_2": "cosine", "property": ["linearity", "convolution"]}},

            {"type": "select", "name": "property", "label": "Property", "options": [
                {"value": "linearity", "label": "Linearity"},
                {"value": "delay", "label": "Time Delay"},
                {"value": "multiply_n", "label": "Multiply by n"},
                {"value": "convolution", "label": "Convolution"},
            ], "default": "linearity", "group": "Property"},

            {"type": "slider", "name": "alpha", "label": "\u03b1 (alpha)", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Property", "visible_when": {"property": "linearity"}},
            {"type": "slider", "name": "beta", "label": "\u03b2 (beta)", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Property", "visible_when": {"property": "linearity"}},
            {"type": "slider", "name": "delay_k", "label": "Delay k", "min": 0, "max": 10, "step": 1, "default": 2, "group": "Property", "visible_when": {"property": "delay"}},

            {"type": "slider", "name": "num_samples", "label": "Samples", "min": 10, "max": 40, "step": 1, "default": 20, "group": "Display"},
        ],
        "default_params": {
            "signal_1": "unit_step",
            "signal_2": "geometric",
            "property": "linearity",
            "alpha": 1.0,
            "beta": 1.0,
            "delay_k": 2,
            "signal_1_a": 0.5,
            "signal_1_omega0": 1.0,
            "signal_2_a": 0.3,
            "signal_2_omega0": 1.0,
            "num_samples": 20,
        },
        "plots": [
            {"id": "signal_1", "title": "x\u2081[n]", "description": "Time-domain samples of signal 1"},
            {"id": "signal_2", "title": "x\u2082[n]", "description": "Time-domain samples of signal 2"},
            {"id": "result", "title": "Result", "description": "Result of applying the selected property"},
            {"id": "z_plane", "title": "Z-Plane", "description": "Pole-zero plot with ROC regions"},
        ],
    },
    # =========================================================================
    # Z TRANSFORM & ROC EXPLORER
    # =========================================================================
    {
        "id": "z_transform_roc",
        "name": "Z Transform & ROC Explorer",
        "description": "Interactive z-plane visualization exploring Z transforms, regions of convergence, and how ROC determines causality. See how the same H(z) maps to different time-domain signals depending on the ROC selection.",
        "category": "Transforms",
        "thumbnail": "Z",
        "tags": ["z-transform", "ROC", "poles", "zeros", "causality", "inverse z-transform", "stability", "convergence"],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            {"type": "select", "name": "signal_family", "label": "Signal Family", "options": [
                {"value": "right_exponential", "label": "Right-sided: a\u207fu[n]"},
                {"value": "left_exponential", "label": "Left-sided: -a\u207fu[-n-1]"},
                {"value": "two_sided", "label": "Two-sided Exponential"},
                {"value": "second_order", "label": "Second-order (2 poles)"},
                {"value": "damped_sinusoid", "label": "Damped Sinusoid: r\u207fcos(\u03c9\u2080n)u[n]"},
                {"value": "custom_rational", "label": "Custom Rational H(z)"},
            ], "default": "right_exponential", "group": "Signal"},

            {"type": "slider", "name": "pole_real", "label": "Pole 1 Real", "min": -1.5, "max": 1.5, "step": 0.01, "default": 0.7, "group": "Poles",
             "visible_when": {"signal_family": ["right_exponential", "left_exponential", "two_sided", "second_order"]}},
            {"type": "slider", "name": "pole_imag", "label": "Pole 1 Imaginary", "min": -1.5, "max": 1.5, "step": 0.01, "default": 0.0, "group": "Poles",
             "visible_when": {"signal_family": ["two_sided", "second_order"]}},
            {"type": "slider", "name": "pole2_real", "label": "Pole 2 Real", "min": -1.5, "max": 1.5, "step": 0.01, "default": -0.5, "group": "Poles",
             "visible_when": {"signal_family": ["two_sided", "second_order"]}},
            {"type": "slider", "name": "pole2_imag", "label": "Pole 2 Imaginary", "min": -1.5, "max": 1.5, "step": 0.01, "default": 0.0, "group": "Poles",
             "visible_when": {"signal_family": ["two_sided", "second_order"]}},

            {"type": "slider", "name": "r_magnitude", "label": "Radius r", "min": 0.1, "max": 1.5, "step": 0.01, "default": 0.8, "group": "Damped Sinusoid",
             "visible_when": {"signal_family": "damped_sinusoid"}},
            {"type": "slider", "name": "omega_0", "label": "Frequency \u03c9\u2080", "min": 0.1, "max": 3.14, "step": 0.01, "default": 0.785, "unit": "rad", "group": "Damped Sinusoid",
             "visible_when": {"signal_family": "damped_sinusoid"}},

            {"type": "expression", "name": "custom_num_coeffs", "label": "Numerator coeffs (comma-separated)", "default": "1", "group": "Custom H(z)",
             "visible_when": {"signal_family": "custom_rational"}},
            {"type": "expression", "name": "custom_den_coeffs", "label": "Denominator coeffs (comma-separated)", "default": "1, -0.7", "group": "Custom H(z)",
             "visible_when": {"signal_family": "custom_rational"}},

            {"type": "select", "name": "roc_selection", "label": "ROC Region", "options": [
                {"value": "auto_causal", "label": "Causal (outside all poles)"},
                {"value": "auto_anticausal", "label": "Anti-causal (inside all poles)"},
                {"value": "annular", "label": "Annular Ring (two-sided)"},
            ], "default": "auto_causal", "group": "Region of Convergence",
             # right/left-sided families fix their own ROC; the selector did
             # nothing there (BUG-230)
             "visible_when": {"signal_family": ["two_sided", "second_order", "damped_sinusoid", "custom_rational"]}},

            {"type": "slider", "name": "num_samples", "label": "Samples", "min": 10, "max": 60, "step": 1, "default": 30, "group": "Display"},
            {"type": "checkbox", "name": "show_convergence", "label": "Show Convergence", "default": False, "group": "Display"},
            {"type": "slider", "name": "convergence_terms", "label": "Partial Sum Terms", "min": 1, "max": 50, "step": 1, "default": 10, "group": "Display",
             "visible_when": {"show_convergence": True}},
        ],
        "default_params": {
            "signal_family": "right_exponential",
            "pole_real": 0.7, "pole_imag": 0.0,
            "pole2_real": -0.5, "pole2_imag": 0.0,
            "r_magnitude": 0.8, "omega_0": 0.785,
            "roc_selection": "auto_causal",
            "num_samples": 30,
            "show_convergence": False,
            "convergence_terms": 10,
            "custom_num_coeffs": "1",
            "custom_den_coeffs": "1, -0.7",
        },
        "plots": [
            {"id": "z_plane", "title": "Z-Plane", "description": "Poles, zeros, unit circle, and ROC region"},
            {"id": "time_domain", "title": "Time-Domain Signal x[n]", "description": "Inverse Z-transform stem plot determined by ROC selection"},
            {"id": "convergence", "title": "Convergence of Partial Sums", "description": "Watch partial sums approach the closed-form H(z)"},
        ],
    },
    # =========================================================================
    # INVERSE Z TRANSFORM STEP-BY-STEP SOLVER
    # =========================================================================
    {
        "id": "inverse_z_transform",
        "name": "Inverse Z Transform Solver",
        "description": "Step-by-step inverse Z transform solver. Factor the denominator, perform partial fraction decomposition, match Z-transform pairs based on ROC, and assemble the time-domain signal h[n]. Includes quiz mode and multiple solution methods.",
        "category": "Transforms",
        "thumbnail": "\u2124\u207b\u00b9",
        "tags": ["z-transform", "inverse", "partial fractions", "ROC", "poles", "residues", "step-by-step", "quiz"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "preset", "label": "Example H(z)", "options": [
                {"value": "example_1", "label": "Two Real Poles: z/((z\u22120.5)(z\u22120.8))"},
                {"value": "example_2", "label": "Standard PFE"},
                {"value": "example_3", "label": "Repeated Pole"},
                {"value": "example_4", "label": "Complex Poles"},
                {"value": "example_5", "label": "Mixed Causal/Anticausal"},
                {"value": "custom", "label": "Custom Coefficients"},
            ], "default": "example_1", "group": "Transfer Function"},
            {"type": "expression", "name": "num_coeffs", "label": "Numerator b[] (descending z)", "default": "1, 0", "group": "Transfer Function", "visible_when": {"preset": "custom"}},
            {"type": "expression", "name": "den_coeffs", "label": "Denominator a[] (descending z)", "default": "1, -1.3, 0.4", "group": "Transfer Function", "visible_when": {"preset": "custom"}},
            {"type": "select", "name": "roc_type", "label": "ROC Specification", "options": [
                {"value": "causal", "label": "Causal (|z| > max|pole|)"},
                {"value": "anticausal", "label": "Anti-causal (|z| < min|pole|)"},
                {"value": "custom", "label": "Custom (per-pole in viewer)"},
            ], "default": "causal", "group": "ROC"},
            {"type": "select", "name": "active_method", "label": "Solution Method", "options": [
                {"value": "partial_fractions", "label": "A: Partial Fractions"},
                {"value": "long_division", "label": "B: Long Division"},
                {"value": "power_series", "label": "C: Power Series"},
            ], "default": "partial_fractions", "group": "Method"},
            {"type": "select", "name": "mode", "label": "Mode", "options": [
                {"value": "solve", "label": "Solve"},
                {"value": "quiz", "label": "Quiz"},
            ], "default": "solve", "group": "Mode"},
            {"type": "slider", "name": "num_samples", "label": "Samples", "min": 10, "max": 60, "step": 1, "default": 30, "unit": "", "group": "Display"},
            {"type": "button", "name": "prev_step", "label": "\u2190 Prev Step", "group": "Navigation"},
            {"type": "button", "name": "next_step", "label": "Next Step \u2192", "group": "Navigation"},
            {"type": "button", "name": "show_all", "label": "Show All Steps", "group": "Navigation"},
            {"type": "button", "name": "reset_steps", "label": "Reset Steps", "group": "Navigation"},
            {"type": "button", "name": "new_quiz", "label": "New Quiz", "group": "Quiz", "visible_when": {"mode": "quiz"}},
        ],
        "default_params": {
            "preset": "example_1",
            "num_coeffs": "1, 0",
            "den_coeffs": "1, -1.3, 0.4",
            "roc_type": "causal",
            "active_method": "partial_fractions",
            "mode": "solve",
            "num_samples": 30,
        },
        "plots": [
            {"id": "pole_zero_map", "title": "Pole-Zero Map & ROC", "description": "Z-plane with poles, zeros, unit circle, and ROC shading"},
            {"id": "impulse_response", "title": "Impulse Response h[n]", "description": "Stem plot of the inverse Z transform result"},
            {"id": "magnitude_response", "title": "|H(e\u02b2\u03c9)|", "description": "Magnitude response on the unit circle"},
        ],
    },
    # =========================================================================
    # DT SYSTEM REPRESENTATION NAVIGATOR
    # =========================================================================
    {
        "id": "dt_system_representations",
        "name": "DT System Representation Navigator",
        "description": "Interactive concept map showing five equivalent representations of a discrete-time LTI system: block diagram, difference equation, system functional H(R), system function H(z), and impulse response h[n]. Enter a system in any form and see all five simultaneously with animated conversion paths.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f5fa",
        "tags": [
            "representations", "difference equation", "transfer function",
            "impulse response", "block diagram", "H(z)", "H(R)",
            "delay operator", "z-transform", "concept map", "DT",
        ],
        "has_simulator": True,
        "controls": [
            {
                "type": "select", "name": "preset", "label": "System Preset",
                "options": [
                    {"value": "first_difference", "label": "First Difference (FIR)"},
                    {"value": "accumulator", "label": "Accumulator (IIR)"},
                    {"value": "moving_average_3", "label": "3-Point Moving Avg (FIR)"},
                    {"value": "leaky_integrator", "label": "Leaky Integrator (IIR)"},
                    {"value": "second_order", "label": "2nd-Order Resonator (IIR)"},
                    {"value": "two_tap_fir", "label": "Two-Tap Echo (FIR)"},
                    {"value": "custom", "label": "Custom Coefficients"},
                ],
                "default": "first_difference", "group": "System",
            },
            {
                "type": "expression", "name": "b_coefficients",
                "label": "b coefficients (feedforward)",
                "default": "1, -1",
                "placeholder": "e.g. 1, -0.5, 0.25",
                "group": "Custom Input",
                "visible_when": {"preset": "custom"},
            },
            {
                "type": "expression", "name": "a_coefficients",
                "label": "a coefficients (feedback)",
                "default": "1",
                "placeholder": "e.g. 1, -0.9 (a\u2080 = 1 always)",
                "group": "Custom Input",
                "visible_when": {"preset": "custom"},
            },
            {
                "type": "slider", "name": "num_samples",
                "label": "Impulse Response Samples",
                "min": 8, "max": 30, "step": 1, "default": 15,
                "group": "Display",
            },
            {
                "type": "select", "name": "mode", "label": "Mode",
                "options": [
                    {"value": "explore", "label": "Explore"},
                    {"value": "challenge", "label": "Challenge"},
                ],
                "default": "explore", "group": "Mode",
            },
            {
                "type": "button", "name": "new_challenge",
                "label": "New Challenge",
                "group": "Challenge",
                "visible_when": {"mode": "challenge"},
            },
            {
                "type": "button", "name": "reveal_all",
                "label": "Reveal Answer",
                "group": "Challenge",
                "visible_when": {"mode": "challenge"},
            },
        ],
        "default_params": {
            "preset": "first_difference",
            "b_coefficients": "1, -1",
            "a_coefficients": "1",
            "num_samples": 15,
            "mode": "explore",
        },
        "plots": [
            {"id": "impulse_response", "title": "Impulse Response h[n]", "description": "Stem plot of the system impulse response"},
            {"id": "pole_zero", "title": "Pole-Zero Map", "description": "Poles and zeros on the z-plane with unit circle"},
        ],
    },
    # =========================================================================
    # Laplace Transform
    # =========================================================================
    {
        "id": "laplace_roc",
        "name": "Laplace Transform & s-Plane ROC Explorer",
        "description": "Explore how the Laplace transform maps continuous-time signals to the s-plane. Select different signal types, move poles, and click ROC regions to see how the same H(s) produces different time-domain signals depending on the region of convergence.",
        "category": "Transforms",
        "thumbnail": "\U0001f504",
        "tags": ["laplace", "s-plane", "roc", "convergence", "causality", "transforms"],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            {
                "type": "select", "name": "signal_family",
                "label": "Signal Type",
                "options": [
                    {"value": "right_exponential", "label": "Right-sided: e\u1d43\u1d57u(t)"},
                    {"value": "left_exponential", "label": "Left-sided: -e\u1d43\u1d57u(-t)"},
                    {"value": "two_sided", "label": "Two-sided: e\u207b\u1d43|t|"},
                    {"value": "sum_exponentials", "label": "Sum: e\u1d56\u00b9\u1d57u(t) + e\u1d56\u00b2\u1d57u(t)"},
                    {"value": "second_order", "label": "Second-order (complex poles)"},
                    {"value": "custom_rational", "label": "Custom Rational H(s)"},
                ],
                "default": "right_exponential", "group": "Signal",
            },
            {
                "type": "slider", "name": "pole1_real",
                "label": "Pole 1 (Re)", "min": -5.0, "max": 5.0, "step": 0.1,
                "default": -1.0, "unit": "", "group": "Poles",
                # each pole slider only where its family reads it; Custom uses
                # the coefficients and pole 2 (Im) was read by no family (BUG-244)
                "visible_when": {"signal_family": ["right_exponential", "left_exponential", "two_sided", "sum_exponentials", "second_order"]},
            },
            {
                "type": "slider", "name": "pole1_imag",
                "label": "Pole 1 (Im)", "min": -5.0, "max": 5.0, "step": 0.1,
                "default": 0.0, "unit": "", "group": "Poles",
                "visible_when": {"signal_family": "second_order"},
            },
            {
                "type": "slider", "name": "pole2_real",
                "label": "Pole 2 (Re)", "min": -5.0, "max": 5.0, "step": 0.1,
                "default": 2.0, "unit": "", "group": "Poles",
                "visible_when": {"signal_family": ["two_sided", "sum_exponentials"]},
            },
            {
                "type": "select", "name": "roc_selection",
                "label": "ROC Region",
                "options": [
                    {"value": "auto_causal", "label": "Causal (right of rightmost pole)"},
                    {"value": "auto_anticausal", "label": "Anti-causal (left of leftmost pole)"},
                    {"value": "strip", "label": "Strip (between poles)"},
                ],
                "default": "auto_causal", "group": "ROC",
                # right/left-sided and two-sided force their own ROC
                "visible_when": {"signal_family": ["sum_exponentials", "second_order", "custom_rational"]},
            },
            {
                "type": "slider", "name": "time_range",
                "label": "Time Range (\u00b1T)", "min": 1.0, "max": 10.0, "step": 0.5,
                "default": 5.0, "unit": "s", "group": "Display",
            },
            {
                "type": "slider", "name": "num_points",
                "label": "Plot Points", "min": 200, "max": 2000, "step": 100,
                "default": 500, "unit": "", "group": "Display",
            },
            {
                "type": "checkbox", "name": "show_convergence",
                "label": "Show Convergence Test",
                "default": False, "group": "Convergence",
            },
            {
                "type": "slider", "name": "sigma_test",
                "label": "Test \u03c3", "min": -5.0, "max": 5.0, "step": 0.1,
                "default": 0.0, "unit": "", "group": "Convergence",
                "visible_when": {"show_convergence": True},
            },
            {
                "type": "expression", "name": "custom_num_coeffs",
                "label": "Numerator coeffs", "default": "1", "group": "Custom",
                "visible_when": {"signal_family": "custom_rational"},
            },
            {
                "type": "expression", "name": "custom_den_coeffs",
                "label": "Denominator coeffs", "default": "1, 1", "group": "Custom",
                "visible_when": {"signal_family": "custom_rational"},
            },
        ],
        "default_params": {
            "signal_family": "right_exponential",
            "pole1_real": -1.0,
            "pole1_imag": 0.0,
            "pole2_real": 2.0,
            "pole2_imag": 0.0,
            "roc_selection": "auto_causal",
            "time_range": 5.0,
            "num_points": 500,
            "show_convergence": False,
            "sigma_test": 0.0,
            "custom_num_coeffs": "1",
            "custom_den_coeffs": "1, 1",
        },
        "plots": [
            {"id": "s_plane", "title": "s-Plane: Poles, Zeros & ROC", "description": "Complex s-plane showing pole/zero locations and the Region of Convergence as a shaded vertical strip"},
            {"id": "time_domain", "title": "Time-Domain Signal x(t)", "description": "Continuous-time waveform determined by H(s) and the chosen ROC"},
            {"id": "convergence", "title": "Convergence Test", "description": "Shows |x(t)e^{-\u03c3t}| to visualize where the Laplace integral converges"},
        ],
    },
    # =========================================================================
    # INITIAL & FINAL VALUE THEOREM VISUALIZER
    # =========================================================================
    {
        "id": "ivt_fvt_visualizer",
        "name": "Initial & Final Value Theorem",
        "description": "Interactive visualization of the Initial and Final Value Theorems for Laplace transforms. Explore how the kernel s\u00b7e^{-st} scans a signal: as s\u2192\u221e it concentrates near t=0 (IVT), as s\u21920 it flattens to capture the steady-state (FVT). Includes failure mode demonstrations where FVT breaks down.",
        "category": "Transforms",
        "thumbnail": "\u221e",
        "tags": [
            "laplace", "initial value theorem", "final value theorem",
            "IVT", "FVT", "s-domain", "kernel", "convergence",
            "steady-state", "stability", "failure modes",
        ],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            {
                "type": "select", "name": "signal_type",
                "label": "Signal",
                "options": [
                    {"value": "decaying_exp", "label": "Decaying Exp: e^{-t}u(t)"},
                    {"value": "step_response", "label": "Step Response: (1-e^{-2t})u(t)"},
                    {"value": "oscillatory_decay", "label": "Damped Oscillation: e^{-0.5t}cos(3t)u(t)"},
                ],
                "default": "decaying_exp", "group": "Signal",
            },
            {
                "type": "checkbox", "name": "failure_mode",
                "label": "Enable Failure Mode",
                "default": False, "group": "Signal",
            },
            {
                "type": "slider", "name": "log_s",
                "label": "log\u2081\u2080(s)",
                "min": -2.0, "max": 2.0, "step": 0.01,
                "default": 0.0, "unit": "", "group": "Laplace Variable",
            },
        ],
        "default_params": {
            "signal_type": "decaying_exp",
            "failure_mode": False,
            "log_s": 0.0,
        },
        "plots": [
            {"id": "signal_xt", "title": "Signal x(t)", "description": "The signal being analyzed with initial and final value reference lines"},
            {"id": "kernel_set", "title": "Laplace Kernel s\u00b7e^{-st}", "description": "The scanning kernel that concentrates near t=0 for large s and flattens for small s"},
            {"id": "product_integral", "title": "Product & Integral", "description": "x(t) multiplied by the kernel; the shaded area equals sX(s)"},
        ],
    },
    # =========================================================================
    # LAPLACE PROPERTIES LAB
    # =========================================================================
    {
        "id": "laplace_properties",
        "name": "Laplace Properties Lab",
        "description": "Interactive demonstration of the seven key Laplace transform properties: linearity, time delay, multiply-by-t, frequency shift, differentiation, integration, and convolution. Pick signals from a library, apply a property, and see the operation in both time domain and s-domain simultaneously with ROC visualization.",
        "category": "Transforms",
        "thumbnail": "\u2112",
        "tags": [
            "laplace", "linearity", "delay", "convolution",
            "ROC", "poles", "zeros", "continuous-time", "properties",
            "differentiation", "integration", "frequency-shift",
        ],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "signal_1", "label": "Signal x\u2081(t)", "options": [
                {"value": "impulse", "label": "\u03b4(t) (Impulse)"},
                {"value": "unit_step", "label": "u(t) (Unit Step)"},
                {"value": "exponential", "label": "e^(\u2212\u03b1t) u(t)"},
                {"value": "ramp_exp", "label": "t\u00b7e^(\u2212\u03b1t) u(t)"},
                {"value": "cosine", "label": "cos(\u03c9\u2080t) u(t)"},
                {"value": "damped_cosine", "label": "e^(\u2212\u03b1t)cos(\u03c9\u2080t) u(t)"},
            ], "default": "unit_step", "group": "Signals"},
            {"type": "slider", "name": "signal_1_alpha", "label": "\u03b1 (Signal 1)", "min": 0.1, "max": 5.0, "step": 0.1, "default": 1.0, "group": "Signals",
             "visible_when": {"signal_1": ["exponential", "ramp_exp", "damped_cosine"]}},
            {"type": "slider", "name": "signal_1_omega0", "label": "\u03c9\u2080 (Signal 1)", "min": 0.1, "max": 10.0, "step": 0.1, "default": 2.0, "unit": "rad/s", "group": "Signals",
             "visible_when": {"signal_1": ["cosine", "damped_cosine"]}},

            {"type": "select", "name": "signal_2", "label": "Signal x\u2082(t)", "options": [
                {"value": "impulse", "label": "\u03b4(t) (Impulse)"},
                {"value": "unit_step", "label": "u(t) (Unit Step)"},
                {"value": "exponential", "label": "e^(\u2212\u03b1t) u(t)"},
                {"value": "ramp_exp", "label": "t\u00b7e^(\u2212\u03b1t) u(t)"},
                {"value": "cosine", "label": "cos(\u03c9\u2080t) u(t)"},
                {"value": "damped_cosine", "label": "e^(\u2212\u03b1t)cos(\u03c9\u2080t) u(t)"},
            ], "default": "exponential", "group": "Signals",
             "visible_when": {"property": ["linearity", "convolution"]}},
            {"type": "slider", "name": "signal_2_alpha", "label": "\u03b1 (Signal 2)", "min": 0.1, "max": 5.0, "step": 0.1, "default": 1.0, "group": "Signals",
             "visible_when": {"signal_2": ["exponential", "ramp_exp", "damped_cosine"]}},
            {"type": "slider", "name": "signal_2_omega0", "label": "\u03c9\u2080 (Signal 2)", "min": 0.1, "max": 10.0, "step": 0.1, "default": 2.0, "unit": "rad/s", "group": "Signals",
             "visible_when": {"signal_2": ["cosine", "damped_cosine"]}},

            {"type": "select", "name": "property", "label": "Property", "options": [
                {"value": "linearity", "label": "Linearity"},
                {"value": "delay", "label": "Time Delay"},
                {"value": "multiply_t", "label": "Multiply by t"},
                {"value": "freq_shift", "label": "Frequency Shift"},
                {"value": "differentiate", "label": "Differentiation"},
                {"value": "integrate", "label": "Integration"},
                {"value": "convolution", "label": "Convolution"},
            ], "default": "linearity", "group": "Property"},

            {"type": "slider", "name": "alpha", "label": "a (scale \u2081)", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Property",
             "visible_when": {"property": "linearity"}},
            {"type": "slider", "name": "beta", "label": "b (scale \u2082)", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Property",
             "visible_when": {"property": "linearity"}},
            {"type": "slider", "name": "delay_T", "label": "Delay T", "min": 0.0, "max": 5.0, "step": 0.1, "default": 1.0, "unit": "s", "group": "Property",
             "visible_when": {"property": "delay"}},
            {"type": "slider", "name": "freq_shift_alpha", "label": "Shift \u03b1", "min": -3.0, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Property",
             "visible_when": {"property": "freq_shift"}},
        ],
        "default_params": {
            "signal_1": "unit_step",
            "signal_2": "exponential",
            "property": "linearity",
            "alpha": 1.0,
            "beta": 1.0,
            "delay_T": 1.0,
            "freq_shift_alpha": 1.0,
            "signal_1_alpha": 1.0,
            "signal_1_omega0": 2.0,
            "signal_2_alpha": 1.0,
            "signal_2_omega0": 2.0,
        },
        "plots": [
            {"id": "signal_1", "title": "x\u2081(t)", "description": "Time-domain plot of signal 1"},
            {"id": "signal_2", "title": "x\u2082(t)", "description": "Time-domain plot of signal 2"},
            {"id": "result", "title": "Result", "description": "Result of applying the selected property"},
            {"id": "s_plane", "title": "S-Plane", "description": "Pole-zero plot with ROC regions in the s-plane"},
        ],
    },

    # =========================================================================
    # ODE SOLVER VIA LAPLACE TRANSFORM
    # =========================================================================
    {
        "id": "ode_laplace_solver",
        "name": "ODE Solver via Laplace Transform",
        "description": "Step-by-step solution of linear constant-coefficient ODEs with initial conditions using the unilateral Laplace transform: take L{} (initial conditions at t = 0\u207b enter through the derivative property), solve algebraically for Y(s), split it into zero-state and zero-input parts, partial fractions, inverse Laplace, and plot y(t). See why y(0\u207a) can differ from y(0\u207b).",
        "category": "Transforms",
        "thumbnail": "\u2112",
        "tags": ["ODE", "Laplace transform", "unilateral Laplace", "initial conditions", "zero-input response", "zero-state response", "differential equation", "partial fractions", "inverse Laplace", "s-domain"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "preset", "label": "ODE Preset", "options": [
                {"value": "first_order_impulse", "label": "Lec 6 Ex 1: \u1e8f + y = \u03b4(t)"},
                {"value": "second_order_impulse", "label": "Lec 6 Ex 2: \u00ff + 3\u1e8f + 2y = \u03b4(t)"},
                {"value": "second_order_step", "label": "Step: \u00ff + 3\u1e8f + 2y = u(t)"},
                {"value": "underdamped", "label": "Underdamped: \u00ff + 2\u1e8f + 5y = \u03b4(t)"},
                {"value": "repeated_poles", "label": "Repeated: \u00ff + 2\u1e8f + y = \u03b4(t)"},
                {"value": "third_order", "label": "3rd: y\u2034 + 6y\u2033 + 11\u1e8f + 6y = \u03b4(t)"},
                {"value": "exponential_input", "label": "Exp: \u1e8f + 2y = e\u207b\u1d57u(t)"},
                {"value": "custom", "label": "Custom Coefficients"},
            ], "default": "first_order_impulse", "group": "ODE"},
            {"type": "expression", "name": "output_coeffs", "label": "Output coeffs a\u2099,...,a\u2080 (descending)", "default": "1, 3, 2", "group": "ODE", "visible_when": {"preset": "custom"}},
            {"type": "expression", "name": "input_coeffs", "label": "Input coeffs b\u2098,...,b\u2080 (descending)", "default": "1", "group": "ODE", "visible_when": {"preset": "custom"}},
            {"type": "select", "name": "input_signal", "label": "Input Signal x(t)", "options": [
                {"value": "delta", "label": "\u03b4(t) \u2014 Impulse"},
                {"value": "step", "label": "u(t) \u2014 Unit Step"},
                {"value": "exp", "label": "e^(\u2212\u03b1t)u(t) \u2014 Exponential"},
                {"value": "cosine", "label": "cos(\u03c9t)u(t) \u2014 Cosine"},
            ], "default": "delta", "group": "Input"},
            {"type": "slider", "name": "alpha", "label": "\u03b1 (decay rate)", "min": 0.1, "max": 10.0, "step": 0.1, "default": 1.0, "unit": "", "group": "Input", "visible_when": {"input_signal": "exp"}},
            {"type": "slider", "name": "omega", "label": "\u03c9 (frequency)", "min": 0.1, "max": 20.0, "step": 0.1, "default": 2.0, "unit": "rad/s", "group": "Input", "visible_when": {"input_signal": "cosine"}},
            # Initial conditions at t = 0\u207b (unilateral Laplace). Sliders shown = ODE order for presets;
            # for custom coefficients all three are shown and the backend uses exactly the first n.
            {"type": "slider", "name": "ic_y0", "label": "y(0\u207b)", "min": -5.0, "max": 5.0, "step": 0.1, "default": 0.0, "unit": "", "group": "Initial Conditions", "description": "Output value at t = 0\u207b, just before the input acts"},
            {"type": "slider", "name": "ic_y1", "label": "y\u2032(0\u207b)", "min": -5.0, "max": 5.0, "step": 0.1, "default": 0.0, "unit": "", "group": "Initial Conditions", "description": "First derivative at t = 0\u207b (used for order \u2265 2)", "visible_when": {"preset": ["second_order_impulse", "second_order_step", "underdamped", "repeated_poles", "third_order", "custom"]}},
            {"type": "slider", "name": "ic_y2", "label": "y\u2033(0\u207b)", "min": -5.0, "max": 5.0, "step": 0.1, "default": 0.0, "unit": "", "group": "Initial Conditions", "description": "Second derivative at t = 0\u207b (used for order \u2265 3)", "visible_when": {"preset": ["third_order", "custom"]}},
            {"type": "select", "name": "response_view", "label": "y(t) plot", "options": [
                {"value": "total", "label": "Total y(t)"},
                {"value": "decomposition", "label": "Zero-input + zero-state + total"},
            ], "default": "total", "group": "Display"},
            {"type": "checkbox", "name": "show_compare", "label": "Compare: Classical Method", "default": False, "group": "Display"},
            {"type": "slider", "name": "t_max", "label": "Time Range", "min": 2.0, "max": 20.0, "step": 0.5, "default": 8.0, "unit": "s", "group": "Display"},
        ],
        "default_params": {
            "preset": "first_order_impulse",
            "output_coeffs": "1, 3, 2",
            "input_coeffs": "1",
            "input_signal": "delta",
            "alpha": 1.0,
            "omega": 2.0,
            "ic_y0": 0.0,
            "ic_y1": 0.0,
            "ic_y2": 0.0,
            "response_view": "total",
            "show_compare": False,
            "t_max": 8.0,
        },
        "plots": [
            {"id": "input_signal", "title": "Input Signal x(t)", "description": "The input driving signal"},
            {"id": "pole_zero_splane", "title": "Pole-Zero Map (s-plane)", "description": "Poles and zeros of Y(s) in the complex s-plane; the zeros move with the initial conditions, the poles do not"},
            {"id": "time_response", "title": "Time-Domain Response y(t)", "description": "The solution of the ODE for t > 0, optionally split into zero-input and zero-state responses"},
        ],
    },
    # =========================================================================
    # RESONANCE ANATOMY EXPLORER
    # =========================================================================
    {
        "id": "resonance_anatomy",
        "name": "Resonance Anatomy Explorer",
        "description": "Dissect the three characteristic frequencies of a second-order system H(s) = K/(Ms\u00b2 + Bs + K): the undamped natural frequency \u03c9\u2080, the damped oscillation frequency \u03c9_d, and the magnitude peak frequency \u03c9_peak. Watch them converge and disappear as damping increases.",
        "category": "Control Systems",
        "thumbnail": "\U0001f50d",
        "tags": [
            "resonance", "second order", "natural frequency", "damped frequency",
            "peak frequency", "damping ratio", "mass-spring-damper", "s-plane",
            "frequency response", "impulse response",
        ],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            {"type": "slider", "name": "K", "label": "Spring Constant (K)", "min": 1, "max": 100, "step": 0.5, "default": 25, "unit": "N/m", "group": "Physical System"},
            {"type": "slider", "name": "M", "label": "Mass (M)", "min": 0.1, "max": 5.0, "step": 0.1, "default": 1.0, "unit": "kg", "group": "Physical System"},
            {"type": "slider", "name": "B", "label": "Damping (B)", "min": 0.0, "max": 20.0, "step": 0.1, "default": 2.0, "unit": "Ns/m", "group": "Physical System"},
            {"type": "slider", "name": "time_window", "label": "Time Window", "min": 1, "max": 20, "step": 0.5, "default": 8, "unit": "s", "group": "Display"},
        ],
        "default_params": {"K": 25.0, "M": 1.0, "B": 2.0, "time_window": 8.0},
        "plots": [
            {"id": "magnitude_response", "title": "Magnitude Response |H(j\u03c9)|", "description": "Frequency response with \u03c9\u2080, \u03c9_d, and \u03c9_peak markers"},
            {"id": "s_plane", "title": "S-Plane Poles", "description": "Complex conjugate poles with geometric \u03c3/\u03c9_d decomposition"},
            {"id": "impulse_response", "title": "Impulse Response h(t)", "description": "Time-domain oscillation at \u03c9_d with exponential envelope"},
        ],
    },

    # =========================================================================
    # EIGENFUNCTION TESTER LAB
    # =========================================================================
    {
        "id": "eigenfunction_tester",
        "name": "Eigenfunction Tester Lab",
        "description": "Test which signals are eigenfunctions of LTI systems. A complex exponential e^{st} is an eigenfunction of every LTI system whose transfer function converges at s (s in the ROC), with eigenvalue H(s). Verify this for multiple systems and signal types, with vector diagrams in the s-plane.",
        "category": "Transforms",
        "thumbnail": "\u03bb",
        "tags": [
            "eigenfunction", "eigenvalue", "LTI", "frequency response",
            "transfer function", "complex exponential", "Laplace", "H(s)",
        ],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            # System selection
            {"type": "select", "name": "system_preset", "label": "LTI System", "options": [
                {"value": "first_order", "label": "First Order: H(s) = 1/(s+2)"},
                {"value": "integrator", "label": "Integrator: H(s) = 1/s"},
                {"value": "second_order_real", "label": "2nd Order: 1/((s+1)(s+3))"},
                {"value": "second_order_complex", "label": "Underdamped: 1/(s\u00b2+2s+5)"},
                {"value": "unstable", "label": "Unstable: 1/(s\u22121)"},
                {"value": "allpass", "label": "Allpass: (s\u22121)/(s+1)"},
                {"value": "custom", "label": "Custom Coefficients"},
            ], "default": "first_order", "group": "System"},
            # Custom coefficients
            {"type": "expression", "name": "num_coeffs", "label": "Numerator N(s) coeffs", "default": "1", "placeholder": "e.g. 1 or 2, 7, 8", "group": "System", "visible_when": {"system_preset": "custom"}},
            {"type": "expression", "name": "den_coeffs", "label": "Denominator D(s) coeffs", "default": "1, 2", "placeholder": "e.g. 1, 2 or 1, 3, 4", "group": "System", "visible_when": {"system_preset": "custom"}},
            # Signal selection
            {"type": "select", "name": "test_signal", "label": "Test Signal", "options": [
                {"value": "exp_neg", "label": "e^{\u22121t} (s = \u22121)"},
                {"value": "exp_pos", "label": "e^{t} (s = 1)"},
                {"value": "exp_jt", "label": "e^{jt} (s = j)"},
                {"value": "exp_neg_jt", "label": "e^{\u2212jt} (s = \u2212j)"},
                {"value": "cos_t", "label": "cos(t)"},
                {"value": "sin_t", "label": "sin(t)"},
                {"value": "unit_step", "label": "u(t)"},
                {"value": "t_squared", "label": "t\u00b2 u(t)"},
                {"value": "custom_exp", "label": "e^{st} (custom s)"},
            ], "default": "exp_neg", "group": "Signal"},
            # Custom s parameters
            {"type": "slider", "name": "custom_s_real", "label": "\u03c3 (Real part of s)", "min": -5.0, "max": 5.0, "step": 0.1, "default": -1.0, "group": "Signal", "visible_when": {"test_signal": "custom_exp"}},
            {"type": "slider", "name": "custom_s_imag", "label": "\u03c9 (Imag part of s)", "min": -5.0, "max": 5.0, "step": 0.1, "default": 0.0, "group": "Signal", "visible_when": {"test_signal": "custom_exp"}},
            # Display options
            {"type": "slider", "name": "time_range", "label": "Time Range", "min": 1.0, "max": 10.0, "step": 0.5, "default": 5.0, "unit": "s", "group": "Display"},
            {"type": "checkbox", "name": "show_ratio", "label": "Show Ratio Plot", "default": True, "group": "Display"},
            {"type": "checkbox", "name": "show_splane", "label": "Show S-Plane", "default": True, "group": "Display"},
            # Mode
            {"type": "select", "name": "mode", "label": "Mode", "options": [
                {"value": "explore", "label": "Explore"},
                {"value": "quiz", "label": "Quiz"},
            ], "default": "explore", "group": "Mode"},
            {"type": "button", "name": "new_quiz", "label": "New Question", "group": "Mode", "visible_when": {"mode": "quiz"}},
        ],
        "default_params": {
            "system_preset": "first_order",
            "num_coeffs": "1",
            "den_coeffs": "1, 2",
            "test_signal": "exp_neg",
            "custom_s_real": -1.0,
            "custom_s_imag": 0.0,
            "time_range": 5.0,
            "show_ratio": True,
            "show_splane": True,
            "mode": "explore",
        },
        "plots": [
            {"id": "time_domain", "title": "Input x(t) vs Output y(t)", "description": "Input and output signals overlaid. For eigenfunctions, output is a scaled version of input."},
            {"id": "ratio_plot", "title": "Ratio y(t)/x(t)", "description": "Constant for eigenfunctions (= eigenvalue), varies for non-eigenfunctions."},
            {"id": "s_plane", "title": "S-Plane: Poles, Zeros & Vectors", "description": "Pole-zero map with vectors to evaluation point s."},
        ],
    },

    # =========================================================================
    # VECTOR DIAGRAM FREQUENCY RESPONSE BUILDER
    # =========================================================================
    {
        "id": "vector_freq_response",
        "name": "Vector Diagram Frequency Response",
        "description": "Build frequency response curves from vector diagrams. Type any transfer function or pick a preset, then watch animated vectors from poles and zeros to the j\u03c9 axis trace out magnitude and phase.",
        "category": "Transforms",
        "thumbnail": "📐",
        "tags": [
            "frequency response", "vector diagram", "poles", "zeros",
            "magnitude", "phase", "s-plane", "eigenfunction",
            "transfer function", "vectors", "construction",
        ],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            # System Configuration
            {"type": "select", "name": "preset", "label": "System Preset", "options": [
                {"value": "single_pole", "label": "Single Real Pole: 3/(s + 3)"},
                {"value": "single_zero", "label": "Single Real Zero: (s + 2)"},
                {"value": "pole_zero_pair", "label": "Pole-Zero Pair: 3(s+2)/(s+4)"},
                {"value": "conjugate_poles", "label": "Conjugate Poles: 10/(s\u00b2+2s+10)"},
                {"value": "complex_system", "label": "Complex: 10(s+1)/(s\u00b2+2s+10)"},
                {"value": "custom", "label": "Custom Expression"},
            ], "default": "single_pole", "group": "System"},

            # Transfer function coefficients (visible for custom)
            {"type": "expression", "name": "num_coeffs", "label": "Numerator N(s)", "default": "1",
             "placeholder": "e.g. 1, 1 for (s+1)", "group": "Transfer Function",
             "visible_when": {"preset": ["custom"]}},
            {"type": "expression", "name": "den_coeffs", "label": "Denominator D(s)", "default": "1, 3",
             "placeholder": "e.g. 1, 2, 10 for (s\u00b2+2s+10)", "group": "Transfer Function",
             "visible_when": {"preset": ["custom"]}},

            # Gain
            {"type": "slider", "name": "gain", "label": "Gain K", "min": 0.1, "max": 50.0, "step": 0.1, "default": 3.0, "group": "System"},

            # Display
            {"type": "slider", "name": "omega_max", "label": "Frequency Range \u00b1\u03c9", "min": 1.0, "max": 30.0, "step": 0.5, "default": 8.0, "unit": "rad/s", "group": "Display"},
            {"type": "checkbox", "name": "show_individual", "label": "Show Individual Contributions", "default": False, "group": "Display"},
        ],
        "default_params": {
            "preset": "single_pole",
            "num_coeffs": "1",
            "den_coeffs": "1, 3",
            "gain": 3.0,
            "omega_max": 8.0,
            "show_individual": False,
        },
        "plots": [
            {"id": "s_plane", "title": "s-Plane: Poles & Zeros", "description": "Full-width s-plane showing pole/zero locations and animated vectors to j\u03c9"},
            {"id": "magnitude_response", "title": "|H(j\u03c9)| Magnitude", "description": "Magnitude of frequency response, traced out as \u03c9 sweeps"},
            {"id": "phase_response", "title": "\u2220H(j\u03c9) Phase", "description": "Phase of frequency response, traced out as \u03c9 sweeps"},
        ],
    },

    # =========================================================================
    # AUDIO FREQUENCY RESPONSE PLAYGROUND
    # =========================================================================
    {
        "id": "audio_freq_response",
        "name": "Filter Design Tool",
        "description": "Design analog filters by placing poles and zeros on the s-plane or typing a transfer function expression. Instantly see magnitude response, phase response, and time-domain behavior. Drag to reposition, use presets for common filter types, or enter H(s) directly for higher-order systems.",
        "category": "Signal Processing",
        "thumbnail": "\U0001f39b\ufe0f",
        "tags": [
            "frequency response", "poles", "zeros", "filter", "audio",
            "bode", "magnitude", "phase", "transfer function",
            "lowpass", "highpass", "bandpass", "notch", "resonant",
        ],
        "has_simulator": True,
        "sticky_controls": True,
        "controls": [
            {"type": "select", "name": "signal_type", "label": "Test Signal", "options": [
                {"value": "multi_tone", "label": "Multi-Tone (3 freq)"},
                {"value": "sine", "label": "Sine Wave"},
                {"value": "chirp", "label": "Chirp (Sweep)"},
                {"value": "square", "label": "Square Wave"},
                {"value": "white_noise", "label": "White Noise"},
            ], "default": "multi_tone", "group": "Signal"},
            {"type": "slider", "name": "signal_freq", "label": "Signal Frequency", "min": 20, "max": 2000, "step": 10, "default": 440, "unit": "Hz", "group": "Signal",
             "visible_when": {"signal_type": ["sine", "square"]}},
            {"type": "checkbox", "name": "show_db_scale", "label": "Magnitude in dB", "default": True, "group": "Display"},
            {"type": "checkbox", "name": "show_phase", "label": "Show Phase Response", "default": True, "group": "Display"},
            {"type": "slider", "name": "gain_K", "label": "System Gain (K)", "min": 0.1, "max": 10.0, "step": 0.1, "default": 1.0, "unit": "", "group": "Gain"},
        ],
        "default_params": {
            "signal_type": "multi_tone",
            "signal_freq": 440,
            "show_db_scale": True,
            "show_phase": True,
            "gain_K": 1.0,
        },
        "plots": [
            {"id": "s_plane", "title": "S-Plane Pole-Zero Map", "description": "Interactive s-plane showing poles (\u00d7) and zeros (\u25cb). Click to place, right-click to remove. Left half-plane is the stable region."},
            {"id": "magnitude_response", "title": "Magnitude Response |H(j\u03c9)|", "description": "Bode magnitude plot showing how the filter attenuates or amplifies each frequency."},
            {"id": "phase_response", "title": "Phase Response \u2220H(j\u03c9)", "description": "Phase shift introduced by the filter at each frequency."},
            {"id": "time_domain", "title": "Time Domain: Input vs Output", "description": "Test signal before and after filtering."},
            {"id": "spectrum", "title": "Frequency Spectrum", "description": "FFT magnitude of input and output signals showing spectral content changes."},
        ],
    },

    # =========================================================================
    # DELAY EFFECT: THE DOMINO OF INSTABILITY
    # =========================================================================
    {
        "id": "delay_instability",
        "name": "Delay Effect: The Domino of Instability",
        "description": "See how adding sensor delay destroys a perfect dead-beat controller. Three robots race toward a wall: no delay settles instantly, 1-step delay oscillates forever, 2-step delay crashes.",
        "category": "Control Systems",
        "thumbnail": "\u23f1\ufe0f",
        "tags": ["delay", "instability", "feedback", "control", "poles", "dead-beat", "wallFinder", "latency"],
        "has_simulator": True,
        "controls": [
            {"type": "slider", "name": "kt_product", "label": "KT Product", "min": -2.0, "max": -0.1, "step": 0.05, "default": -1.0, "unit": "", "group": "Controller"},
            {"type": "slider", "name": "initial_distance", "label": "Initial Distance", "min": 1.5, "max": 5.0, "step": 0.1, "default": 2.0, "unit": "m", "group": "Setup"},
            {"type": "slider", "name": "target_distance", "label": "Target Distance", "min": 0.5, "max": 3.0, "step": 0.1, "default": 1.0, "unit": "m", "group": "Setup"},
            {"type": "slider", "name": "num_steps", "label": "Time Steps", "min": 10, "max": 40, "step": 1, "default": 25, "unit": "", "group": "Setup"},
            {"type": "select", "name": "playback_speed", "label": "Playback Speed", "options": [
                {"value": "slow", "label": "Slow"},
                {"value": "normal", "label": "Normal"},
                {"value": "fast", "label": "Fast"},
            ], "default": "normal", "group": "Animation"},
        ],
        "default_params": {
            "kt_product": -1.0,
            "initial_distance": 2.0,
            "target_distance": 1.0,
            "num_steps": 25,
            "playback_speed": "normal",
        },
        "plots": [
            {"id": "position_timeline", "title": "Robot Position vs Time Step", "description": "Distance to wall over time for all three delay cases"},
            {"id": "pole_zero_map", "title": "Pole-Zero Map (z-plane)", "description": "Closed-loop poles showing stability for each delay configuration"},
        ],
    },


    # =========================================================================
    # STATE SPACE ANALYZER
    # =========================================================================
    {
        "id": "state_space_analyzer",
        "name": "State Space Analyzer",
        "description": (
            "Full state-space analysis workbench: enter systems via transfer function, direct A/B/C/D matrices, "
            "or nonlinear equations.  Computes eigenvalues, step/impulse response, Bode plots, "
            "controllability, observability, and step-by-step derivations."
        ),
        "category": "Control Systems",
        "thumbnail": "🔢",
        "tags": [
            "state space", "matrices", "linearization", "jacobian",
            "transfer function", "equilibrium", "stability", "eigenvalues",
            "controllable", "observable", "nonlinear", "control",
            "bode", "impulse", "step response", "frequency response",
        ],
        "has_simulator": True,
        "controls": [
            # --- System Selection ---
            {
                "type": "select",
                "name": "system_type",
                "label": "System Type",
                "options": [
                    {"value": "linear_tf", "label": "Linear Transfer Function"},
                    {"value": "mimo_tf", "label": "MIMO Transfer Function"},
                    {"value": "state_space", "label": "State-Space Matrices (A,B,C,D)"},
                    {"value": "nonlinear", "label": "Nonlinear System"},
                ],
                "default": "linear_tf",
                "group": "System",
                "description": "Choose input mode: TF polynomials, MIMO TF matrix, direct matrices, or nonlinear ODEs.",
            },
            {
                "type": "select",
                "name": "preset",
                "label": "Preset System",
                "options": [
                    {"value": "rc_lowpass", "label": "RC Low-Pass [1/(s+1)]"},
                    {"value": "mass_spring", "label": "Mass-Spring [1/(s²+2s+1)]"},
                    {"value": "dc_motor", "label": "DC Motor Position [1/(s²+s)]"},
                    {"value": "unstable", "label": "Unstable [1/(s²-1)]"},
                    {"value": "pendulum", "label": "Simple Pendulum (n=2)"},
                    {"value": "van_der_pol", "label": "Van der Pol (n=2)"},
                    {"value": "duffing", "label": "Duffing (n=2)"},
                    {"value": "inverted_pendulum", "label": "Inverted Pendulum on Cart (n=4)"},
                    {"value": "coupled_tanks", "label": "Coupled Tanks MIMO (n=2, m=2)"},
                    {"value": "lotka_volterra", "label": "Lotka-Volterra (autonomous, n=2)"},
                    {"value": "custom", "label": "Custom Expression"},
                ],
                "default": "rc_lowpass",
                "group": "System",
                "description": "Select a preset or choose Custom to enter your own.",
                "visible_when": {"system_type": ["linear_tf", "nonlinear"]},
            },
            # --- Linear TF Controls ---
            {
                "type": "expression",
                "name": "tf_numerator",
                "label": "Numerator Coefficients",
                "default": "1",
                "group": "Linear System",
                "description": "Polynomial coefficients, highest power first. E.g. '1, 2' for s+2.",
                "visible_when": {"system_type": "linear_tf"},
            },
            {
                "type": "expression",
                "name": "tf_denominator",
                "label": "Denominator Coefficients",
                "default": "1, 1",
                "group": "Linear System",
                "description": "Polynomial coefficients, highest power first. E.g. '1, 3, 2' for s²+3s+2.",
                "visible_when": {"system_type": "linear_tf"},
            },
            {
                "type": "select",
                "name": "canonical_form",
                "label": "Canonical Form",
                "options": [
                    {"value": "controllable", "label": "Controllable Canonical"},
                    {"value": "observable", "label": "Observable Canonical"},
                    {"value": "modal", "label": "Modal (Diagonal)"},
                    {"value": "jordan", "label": "Jordan Normal Form"},
                ],
                "default": "controllable",
                "group": "Linear System",
                "description": "Controllable: all states reachable from input. Observable: all states affect output. Modal/Jordan: diagonal/Jordan block form.",
                "visible_when": {"system_type": "linear_tf"},
            },
            {
                "type": "checkbox",
                "name": "apply_minreal",
                "label": "Apply Minimal Realization",
                "default": False,
                "group": "Linear System",
                "description": "Cancel common pole-zero factors before converting to state space.",
                "visible_when": {"system_type": "linear_tf"},
            },
            # --- MIMO TF Controls ---
            {
                "type": "select",
                "name": "mimo_preset",
                "label": "MIMO Preset",
                "options": [
                    {"value": "mimo_coupled_spring", "label": "Coupled Mass-Spring-Damper (2×2)"},
                    {"value": "mimo_dc_motor", "label": "DC Motor + Flex Load (1×2 MISO)"},
                    {"value": "mimo_custom", "label": "Custom MIMO TF"},
                ],
                "default": "mimo_coupled_spring",
                "group": "MIMO Transfer Function",
                "description": "Select a MIMO preset or enter a custom transfer function matrix.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "select",
                "name": "mimo_outputs",
                "label": "Number of Outputs (p)",
                "options": [
                    {"value": 1, "label": "1"},
                    {"value": 2, "label": "2"},
                    {"value": 3, "label": "3"},
                    {"value": 4, "label": "4"},
                ],
                "default": 2,
                "group": "MIMO Transfer Function",
                "description": "Number of outputs in the transfer function matrix G(s).",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "select",
                "name": "mimo_inputs",
                "label": "Number of Inputs (m)",
                "options": [
                    {"value": 1, "label": "1"},
                    {"value": 2, "label": "2"},
                    {"value": 3, "label": "3"},
                    {"value": 4, "label": "4"},
                ],
                "default": 2,
                "group": "MIMO Transfer Function",
                "description": "Number of inputs in the transfer function matrix G(s).",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_11_num",
                "label": "G₁₁ Numerator",
                "default": "1",
                "group": "MIMO Transfer Function",
                "description": "G(s)[1,1] numerator coefficients (highest power first).",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_11_den",
                "label": "G₁₁ Denominator",
                "default": "1, 1",
                "group": "MIMO Transfer Function",
                "description": "G(s)[1,1] denominator coefficients (highest power first).",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_12_num",
                "label": "G₁₂ Numerator",
                "default": "0",
                "group": "MIMO Transfer Function",
                "description": "G(s)[1,2] numerator coefficients.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_12_den",
                "label": "G₁₂ Denominator",
                "default": "1",
                "group": "MIMO Transfer Function",
                "description": "G(s)[1,2] denominator coefficients.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_21_num",
                "label": "G₂₁ Numerator",
                "default": "0",
                "group": "MIMO Transfer Function",
                "description": "G(s)[2,1] numerator coefficients.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_21_den",
                "label": "G₂₁ Denominator",
                "default": "1",
                "group": "MIMO Transfer Function",
                "description": "G(s)[2,1] denominator coefficients.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_22_num",
                "label": "G₂₂ Numerator",
                "default": "1",
                "group": "MIMO Transfer Function",
                "description": "G(s)[2,2] numerator coefficients.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            {
                "type": "expression",
                "name": "mimo_tf_22_den",
                "label": "G₂₂ Denominator",
                "default": "1, 2",
                "group": "MIMO Transfer Function",
                "description": "G(s)[2,2] denominator coefficients.",
                "visible_when": {"system_type": "mimo_tf"},
            },
            # --- Direct State-Space Controls ---
            {
                "type": "expression",
                "name": "matrix_a",
                "label": "A Matrix",
                "default": "0, 1; -2, -3",
                "group": "State-Space Matrices",
                "description": "System matrix.  Rows separated by ';', values by ','.  E.g. '0, 1; -2, -3'.",
                "visible_when": {"system_type": "state_space"},
            },
            {
                "type": "expression",
                "name": "matrix_b",
                "label": "B Matrix",
                "default": "0; 1",
                "group": "State-Space Matrices",
                "description": "Input matrix (column vector).  E.g. '0; 1'.",
                "visible_when": {"system_type": "state_space"},
            },
            {
                "type": "expression",
                "name": "matrix_c",
                "label": "C Matrix",
                "default": "1, 0",
                "group": "State-Space Matrices",
                "description": "Output matrix (row vector).  E.g. '1, 0'.",
                "visible_when": {"system_type": "state_space"},
            },
            {
                "type": "expression",
                "name": "matrix_d",
                "label": "D Matrix",
                "default": "0",
                "group": "State-Space Matrices",
                "description": "Feedthrough scalar/matrix.  E.g. '0'.",
                "visible_when": {"system_type": "state_space"},
            },
            # --- Nonlinear System Controls ---
            {
                "type": "select",
                "name": "nl_states",
                "label": "Number of States (n)",
                "options": [
                    {"value": 1, "label": "1"},
                    {"value": 2, "label": "2"},
                    {"value": 3, "label": "3"},
                    {"value": 4, "label": "4"},
                    {"value": 5, "label": "5"},
                    {"value": 6, "label": "6"},
                ],
                "default": 2,
                "group": "Nonlinear System",
                "description": "Number of state variables x₁ … xₙ.",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "select",
                "name": "nl_inputs",
                "label": "Number of Inputs (m)",
                "options": [
                    {"value": 0, "label": "0 (autonomous)"},
                    {"value": 1, "label": "1"},
                    {"value": 2, "label": "2"},
                    {"value": 3, "label": "3"},
                    {"value": 4, "label": "4"},
                ],
                "default": 1,
                "group": "Nonlinear System",
                "description": "Number of scalar inputs u₁ … uₘ (0 for autonomous systems).",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "select",
                "name": "nl_outputs",
                "label": "Number of Outputs (p)",
                "options": [
                    {"value": 1, "label": "1"},
                    {"value": 2, "label": "2"},
                    {"value": 3, "label": "3"},
                    {"value": 4, "label": "4"},
                ],
                "default": 1,
                "group": "Nonlinear System",
                "description": "Number of scalar outputs y₁ … yₚ.",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "expression",
                "name": "nl_f1",
                "label": "ẋ₁ = f₁(x₁, x₂, u)",
                "default": "x2",
                "group": "Nonlinear System",
                "description": "First state equation. Use x1, x2, …, u1, u2, …, sin, cos, exp, sqrt.",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "expression",
                "name": "nl_f2",
                "label": "ẋ₂ = f₂(x₁, x₂, u₁)",
                "default": "-sin(x1) - 0.5*x2 + u1",
                "group": "Nonlinear System",
                "description": "Second state equation. Use x1, x2, …, u1, u2, …, sin, cos, exp, sqrt.",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "expression",
                "name": "nl_f3",
                "label": "ẋ₃ = f₃(x₁, x₂, x₃, u)",
                "default": "0",
                "group": "Nonlinear System",
                "description": "Third state equation (used when n ≥ 3).",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "expression",
                "name": "nl_f4",
                "label": "ẋ₄ = f₄(x₁, …, x₄, u)",
                "default": "0",
                "group": "Nonlinear System",
                "description": "Fourth state equation (used when n ≥ 4).",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "expression",
                "name": "nl_h1",
                "label": "y₁ = h₁(x₁, x₂, …)",
                "default": "x1",
                "group": "Nonlinear System",
                "description": "First output equation (used to compute C/D matrices via Jacobian).",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "expression",
                "name": "nl_h2",
                "label": "y₂ = h₂(x₁, x₂, …)",
                "default": "x2",
                "group": "Nonlinear System",
                "description": "Second output equation (used when p ≥ 2).",
                "visible_when": {"system_type": "nonlinear"},
            },
            {
                "type": "slider",
                "name": "eq_point_idx",
                "label": "Equilibrium Point Index",
                "min": 0,
                "max": 4,
                "step": 1,
                "default": 0,
                "group": "Nonlinear System",
                "description": "Select which equilibrium point to linearize around (0-indexed).",
                "visible_when": {"system_type": "nonlinear"},
            },
            # --- Action ---
            {
                "type": "button",
                "name": "compute",
                "label": "Compute System",
                "group": "Actions",
                "description": "Re-compute state-space analysis with current inputs.",
            },
        ],
        "default_params": {
            "system_type": "linear_tf",
            "preset": "rc_lowpass",
            "tf_numerator": "1",
            "tf_denominator": "1, 1",
            "canonical_form": "controllable",
            "apply_minreal": False,
            "mimo_preset": "mimo_coupled_spring",
            "mimo_outputs": 2,
            "mimo_inputs": 2,
            "mimo_tf_11_num": "1",
            "mimo_tf_11_den": "1, 1",
            "mimo_tf_12_num": "0",
            "mimo_tf_12_den": "1",
            "mimo_tf_21_num": "0",
            "mimo_tf_21_den": "1",
            "mimo_tf_22_num": "1",
            "mimo_tf_22_den": "1, 2",
            "matrix_a": "0, 1; -2, -3",
            "matrix_b": "0; 1",
            "matrix_c": "1, 0",
            "matrix_d": "0",
            "nl_states": 2,
            "nl_inputs": 1,
            "nl_outputs": 1,
            "nl_f1": "x2",
            "nl_f2": "-sin(x1) - 0.5*x2 + u1",
            "nl_f3": "0",
            "nl_f4": "0",
            "nl_h1": "x1",
            "nl_h2": "x2",
            "eq_point_idx": 0,
        },
        "plots": [
            {
                "id": "eigenvalue_map",
                "title": "Eigenvalue Map",
                "description": "Poles of the system in the complex plane.  Left of j\u03c9 axis = stable.",
            },
            {
                "id": "step_response",
                "title": "Step Response",
                "description": "Unit step response y(t).  Shows settling, overshoot, steady-state.",
            },
            {
                "id": "impulse_response",
                "title": "Impulse Response",
                "description": "Impulse response h(t).  The system\u2019s time-domain fingerprint.",
            },
            {
                "id": "bode_magnitude",
                "title": "Bode Magnitude",
                "description": "Frequency response magnitude |H(j\u03c9)| in dB vs log frequency.",
            },
            {
                "id": "bode_phase",
                "title": "Bode Phase",
                "description": "Frequency response phase \u2220H(j\u03c9) in degrees vs log frequency.",
            },
            {
                "id": "phase_portrait",
                "title": "Phase Portrait",
                "description": "Trajectories around selected equilibrium (nonlinear only).",
            },
            {
                "id": "mimo_step_grid",
                "title": "MIMO Step Response Grid",
                "description": "p×m grid of step responses Yᵢ(t) to input Uⱼ(t) for MIMO systems.",
            },
            {
                "id": "sv_plot",
                "title": "Singular Value Plot",
                "description": "Frequency-domain singular values σ̄(G(jω)) and σ(G(jω)) — MIMO gain bounds.",
            },
        ],
    },
    {
        "id": "signal_flow_scope",
        "name": "Signal Scope",
        "description": "Interactive signal analysis tool — import diagrams or load presets, apply input signals (impulse, step, sinusoid, square, chirp, noise…), and probe any node to visualize signal propagation. Full-screen SFG canvas with dynamic plots.",
        "category": "Control Systems",
        "thumbnail": "📡",
        "tags": ["signal flow", "scope", "probe", "block diagram", "transfer function", "impulse response", "step response", "tool"],
        "has_simulator": True,
        "controls": [
            {
                "type": "select",
                "name": "input_type",
                "label": "Input Signal",
                "options": [
                    {"label": "Impulse", "value": "impulse"},
                    {"label": "Step", "value": "step"},
                    {"label": "Sinusoid", "value": "sinusoid"},
                    {"label": "Ramp", "value": "ramp"},
                    {"label": "Square Wave", "value": "square"},
                    {"label": "Sawtooth", "value": "sawtooth"},
                    {"label": "Triangle", "value": "triangle"},
                    {"label": "Chirp", "value": "chirp"},
                    {"label": "White Noise", "value": "white_noise"},
                ],
                "default": "impulse",
                "group": "Input",
            },
            {
                "type": "slider",
                "name": "input_freq",
                "label": "Frequency",
                "min": 0.01,
                "max": 50,
                "step": 0.01,
                "default": 1.0,
                "unit": "Hz",
                "group": "Input",
            },
            {
                "type": "slider",
                "name": "input_amplitude",
                "label": "Amplitude",
                "min": 0.1,
                "max": 10,
                "step": 0.1,
                "default": 5.0,
                "group": "Input",
            },
            {
                "type": "slider",
                "name": "num_samples",
                "label": "Samples",
                "min": 20,
                "max": 500,
                "step": 10,
                "default": 100,
                "group": "Signal",
            },
            {
                "type": "slider",
                "name": "duty_cycle",
                "label": "Duty Cycle",
                "min": 0.1,
                "max": 0.9,
                "step": 0.05,
                "default": 0.5,
                "group": "Input",
            },
            {
                "type": "slider",
                "name": "chirp_end_freq",
                "label": "End Frequency",
                "min": 1.0,
                "max": 100,
                "step": 1,
                "default": 20.0,
                "unit": "Hz",
                "group": "Input",
            },
        ],
        "default_params": {
            "input_type": "impulse",
            "input_freq": 1.0,
            "input_amplitude": 5.0,
            "num_samples": 100,
            "duty_cycle": 0.5,
            "chirp_end_freq": 20.0,
        },
        "plots": [
            {
                "id": "scope",
                "title": "Signal Scope",
                "description": "Probed signals overlaid on a shared time axis",
            },
            {
                "id": "input_signal",
                "title": "Input Signal",
                "description": "The input excitation signal applied to the system",
            },
        ],
    },
    # =========================================================================
    # ROOT LOCUS ANALYZER
    # =========================================================================
    {
        "id": "root_locus",
        "name": "Root Locus Analyzer",
        "description": "Visualize how closed-loop poles migrate in the s-plane as gain K varies. Full textbook Evans root locus with breakaway points, asymptotes, jω crossings, departure/arrival angles, step response, and gain/phase margins.",
        "category": "Control Systems",
        "thumbnail": "🎯",
        "tags": ["root locus", "control", "stability", "poles", "zeros", "gain", "feedback", "Evans", "s-plane"],
        "has_simulator": True,
        "controls": [
            {"type": "expression", "name": "num_coeffs", "label": "Numerator N(s)", "default": "1", "group": "Transfer Function", "description": "Comma-separated coefficients, highest power first (e.g. '1, 2' for s+2)"},
            {"type": "expression", "name": "den_coeffs", "label": "Denominator D(s)", "default": "1, 5, 4, 0", "group": "Transfer Function", "description": "Comma-separated coefficients, highest power first (e.g. '1, 5, 4, 0' for s³+5s²+4s)"},
            {"type": "select", "name": "preset", "label": "Preset System", "default": "third_order", "group": "Transfer Function", "options": [
                {"value": "custom", "label": "Custom"},
                {"value": "two_real_poles", "label": "Two Real Poles"},
                {"value": "integrator_pole", "label": "Integrator + Pole"},
                {"value": "with_zero", "label": "With Zero (Break-in)"},
                {"value": "double_integrator", "label": "Double Integrator"},
                {"value": "complex_poles", "label": "Complex Poles"},
                {"value": "third_order", "label": "Third Order (Asymptotes)"},
                {"value": "lead_compensated", "label": "Lead Compensated"},
                {"value": "non_minimum_phase", "label": "Non-minimum Phase"},
                {"value": "conditionally_stable", "label": "Conditionally Stable"},
                {"value": "fourth_order", "label": "Fourth Order"},
            ]},
            {"type": "slider", "name": "gain_K", "label": "Gain K", "min": 0, "max": 1000, "step": 0.01, "default": 1.0, "group": "Gain"},
            {"type": "slider", "name": "k_max", "label": "K Maximum", "min": 1, "max": 1000, "step": 1, "default": 100, "group": "Gain"},
            {"type": "checkbox", "name": "negative_k", "label": "Complementary (K < 0)", "default": False, "group": "Gain"},
            {"type": "checkbox", "name": "show_damping_lines", "label": "Damping Ratio Lines", "default": True, "group": "Overlays"},
            {"type": "checkbox", "name": "show_wn_circles", "label": "Natural Freq Circles", "default": False, "group": "Overlays"},
            {"type": "checkbox", "name": "show_asymptotes", "label": "Asymptotes", "default": True, "group": "Overlays"},
            {"type": "checkbox", "name": "show_annotations", "label": "Special Points", "default": True, "group": "Overlays"},
        ],
        "default_params": {
            "num_coeffs": "1",
            "den_coeffs": "1, 5, 4, 0",
            "preset": "third_order",
            "gain_K": 1.0,
            "k_max": 100,
            "negative_k": False,
            "show_damping_lines": True,
            "show_wn_circles": False,
            "show_asymptotes": True,
            "show_annotations": True,
        },
        "plots": [
            {"id": "root_locus", "title": "Root Locus", "description": "S-plane root locus showing pole trajectories as K varies"},
            {"id": "step_response", "title": "Step Response", "description": "Closed-loop step response at selected gain K"},
            {"id": "performance_vs_k", "title": "Performance vs Gain", "description": "Damping ratio and natural frequency vs K"},
        ],
    },
    # =========================================================================
    # NYQUIST-BODE COMPARISON
    # =========================================================================
    {
        "id": "nyquist_bode_comparison",
        "name": "Nyquist-Bode Comparison",
        "description": "Compare Nyquist and Bode plots side-by-side for the same transfer function. Visualize gain margin, phase margin, and stability with synchronized frequency highlighting.",
        "category": "Control Systems",
        "thumbnail": "🔄",
        "tags": ["nyquist", "bode", "frequency response", "stability", "gain margin", "phase margin", "control"],
        "has_simulator": True,
        "controls": [
            {
                "type": "select",
                "name": "preset",
                "label": "Transfer Function",
                "options": [
                    {"value": "first_order", "label": "1st Order: K/(s+a)"},
                    {"value": "second_order", "label": "2nd Order: Kω₀²/(s²+2ζω₀s+ω₀²)"},
                    {"value": "lead_lag", "label": "Lead/Lag: K(s+z)/(s+p)"},
                    {"value": "two_real_poles", "label": "Two Poles: K/((s+a)(s+b))"},
                    {"value": "integrator_pole", "label": "Integrator: K/(s(s+a))"},
                    {"value": "marginally_stable", "label": "Marginally Stable: K/(s(s+1)(s+2))"},
                    {"value": "custom", "label": "Custom Coefficients"},
                ],
                "default": "second_order",
                "group": "Transfer Function",
            },
            {"type": "slider", "name": "gain_K", "label": "Gain K", "min": 0.1, "max": 50.0, "step": 0.1, "default": 1.0, "group": "Parameters"},
            {"type": "slider", "name": "omega_0", "label": "Natural Freq ω₀", "min": 0.5, "max": 50.0, "step": 0.5, "default": 5.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": "second_order"}},
            {"type": "slider", "name": "zeta", "label": "Damping ζ", "min": 0.05, "max": 2.0, "step": 0.01, "default": 0.5, "group": "Parameters", "visible_when": {"preset": "second_order"}},
            {"type": "slider", "name": "pole_a", "label": "Pole a", "min": 0.1, "max": 20.0, "step": 0.1, "default": 2.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": ["first_order", "two_real_poles", "integrator_pole"]}},
            {"type": "slider", "name": "pole_b", "label": "Pole b", "min": 0.1, "max": 20.0, "step": 0.1, "default": 5.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": "two_real_poles"}},
            {"type": "slider", "name": "zero_z", "label": "Zero z", "min": 0.1, "max": 20.0, "step": 0.1, "default": 1.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": "lead_lag"}},
            {"type": "slider", "name": "pole_p", "label": "Pole p", "min": 0.1, "max": 20.0, "step": 0.1, "default": 10.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": "lead_lag"}},
            {"type": "expression", "name": "custom_num", "label": "Numerator coeffs (high→low)", "default": "1", "group": "Custom TF", "visible_when": {"preset": "custom"}},
            {"type": "expression", "name": "custom_den", "label": "Denominator coeffs (high→low)", "default": "1, 1", "group": "Custom TF", "visible_when": {"preset": "custom"}},
            {"type": "slider", "name": "freq_min_exp", "label": "Min Freq (10^x)", "min": -3, "max": 0, "step": 0.1, "default": -2, "group": "Frequency Range"},
            {"type": "slider", "name": "freq_max_exp", "label": "Max Freq (10^x)", "min": 1, "max": 4, "step": 0.1, "default": 3, "group": "Frequency Range"},
        ],
        "default_params": {
            "preset": "second_order",
            "gain_K": 1.0,
            "omega_0": 5.0,
            "zeta": 0.5,
            "pole_a": 2.0,
            "pole_b": 5.0,
            "zero_z": 1.0,
            "pole_p": 10.0,
            "custom_num": "1",
            "custom_den": "1, 1",
            "freq_min_exp": -2,
            "freq_max_exp": 3,
        },
        "plots": [
            {"id": "bode_magnitude", "title": "Bode Magnitude", "description": "|H(jω)| in dB vs frequency"},
            {"id": "bode_phase", "title": "Bode Phase", "description": "∠H(jω) in degrees vs frequency"},
            {"id": "nyquist", "title": "Nyquist Plot", "description": "Im vs Re of H(jω) as ω sweeps"},
            {"id": "pole_zero", "title": "Pole-Zero Map", "description": "Poles and zeros in the s-plane"},
        ],
    },
    # =========================================================================
    # ROUTH-HURWITZ STABILITY CRITERION
    # =========================================================================
    {
        "id": "routh_hurwitz",
        "name": "Routh-Hurwitz Stability Criterion",
        "description": "Build the Routh array step-by-step for any characteristic polynomial. Visualize sign changes, identify RHP poles, handle special cases (zero pivot, all-zero row), and explore stability ranges with parametric gain K.",
        "category": "Control Systems",
        "thumbnail": "📊",
        "tags": ["routh", "hurwitz", "stability", "characteristic polynomial", "sign changes", "control systems", "poles"],
        "has_simulator": True,
        "controls": [
            {
                "type": "select",
                "name": "preset",
                "label": "Preset Polynomial",
                "options": [
                    {"value": "custom", "label": "Custom"},
                    {"value": "stable_3rd", "label": "Stable 3rd Order"},
                    {"value": "unstable_3rd", "label": "Unstable 3rd Order"},
                    {"value": "marginal_3rd", "label": "Marginal Stability"},
                    {"value": "stable_4th", "label": "Stable 4th Order"},
                    {"value": "parametric", "label": "Parametric (K-dependent)"},
                    {"value": "zero_row", "label": "Special: All-Zero Row"},
                    {"value": "zero_pivot", "label": "Special: Zero in First Column"},
                ],
                "default": "stable_3rd",
                "group": "Polynomial",
            },
            {
                "type": "expression",
                "name": "poly_coeffs",
                "label": "Coefficients (highest power first)",
                "default": "1, 6, 11, 6",
                "group": "Polynomial",
            },
            {
                "type": "checkbox",
                "name": "use_parametric_k",
                "label": "Enable Parametric K",
                "default": False,
                "group": "Parametric Analysis",
            },
            {
                "type": "slider",
                "name": "gain_k",
                "label": "Gain K",
                "min": 0,
                "max": 200,
                "step": 0.1,
                "default": 1.0,
                "group": "Parametric Analysis",
                "visible_when": {"use_parametric_k": True},
            },
            {
                "type": "slider",
                "name": "k_max",
                "label": "K Range Maximum",
                "min": 10,
                "max": 1000,
                "step": 10,
                "default": 100,
                "group": "Parametric Analysis",
                "visible_when": {"use_parametric_k": True},
            },
        ],
        "default_params": {
            "preset": "stable_3rd",
            "poly_coeffs": "1, 6, 11, 6",
            "use_parametric_k": False,
            "gain_k": 1.0,
            "k_max": 100,
        },
        "plots": [
            {"id": "pole_zero_map", "title": "Pole Locations", "description": "S-plane showing roots of the characteristic polynomial"},
            {"id": "k_stability_map", "title": "RHP Poles vs K", "description": "Number of right-half-plane poles as gain K varies"},
        ],
    },
    # =========================================================================
    # NYQUIST STABILITY CRITERION
    # =========================================================================
    {
        "id": "nyquist_stability",
        "name": "Nyquist Stability Criterion",
        "description": "Visualize the Nyquist stability criterion with D-contour mapping, encirclement counting, and the N=Z\u2212P relationship. Explore how gain affects closed-loop stability through preset systems including conditionally stable and time-delay cases.",
        "category": "Control Systems",
        "thumbnail": "🔄",
        "tags": ["nyquist", "stability", "encirclement", "criterion", "feedback", "control", "transfer function", "D-contour"],
        "has_simulator": True,
        "controls": [
            {
                "type": "select",
                "name": "preset",
                "label": "System Preset",
                "options": [
                    {"value": "stable_simple", "label": "Stable: K/(s+1)(s+2)"},
                    {"value": "stable_second_order", "label": "2nd Order: K\u03c9\u2080\u00b2/(s\u00b2+2\u03b6\u03c9\u2080s+\u03c9\u2080\u00b2)"},
                    {"value": "unstable_third_order", "label": "Type-1: K/(s(s+1)(s+2))"},
                    {"value": "conditionally_stable", "label": "Conditional: K(s\u00b2+2s+4)/(s(s+4)(s+6)(s\u00b2+1.4s+1))"},
                    {"value": "rhp_pole_stable", "label": "RHP Pole: K(s+3)/((s\u22121)(s+2))"},
                    {"value": "double_integrator", "label": "Double Integrator: K/s\u00b2"},
                    {"value": "time_delay", "label": "Time Delay: Ke^(\u2212sT)/(s+a) [Pad\u00e9]"},
                    {"value": "non_minimum_phase", "label": "NMP: K(s\u22122)/((s+1)(s+b))"},
                    {"value": "custom", "label": "Custom Coefficients"},
                ],
                "default": "stable_simple",
                "group": "System",
            },
            {"type": "slider", "name": "gain_K", "label": "Gain K", "min": 0.1, "max": 100.0, "step": 0.1, "default": 1.0, "group": "Parameters"},
            {"type": "slider", "name": "omega_0", "label": "Natural Freq \u03c9\u2080", "min": 0.5, "max": 50.0, "step": 0.5, "default": 5.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": "stable_second_order"}},
            {"type": "slider", "name": "zeta", "label": "Damping \u03b6", "min": 0.05, "max": 2.0, "step": 0.01, "default": 0.5, "group": "Parameters", "visible_when": {"preset": "stable_second_order"}},
            {"type": "slider", "name": "pole_a", "label": "Pole a", "min": 0.1, "max": 20.0, "step": 0.1, "default": 1.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": ["stable_simple", "unstable_third_order", "time_delay"]}},
            {"type": "slider", "name": "pole_b", "label": "Pole b", "min": 0.1, "max": 20.0, "step": 0.1, "default": 2.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": ["stable_simple", "unstable_third_order", "rhp_pole_stable", "non_minimum_phase"]}},
            {"type": "slider", "name": "zero_z", "label": "Zero z", "min": 0.1, "max": 20.0, "step": 0.1, "default": 3.0, "unit": "rad/s", "group": "Parameters", "visible_when": {"preset": "rhp_pole_stable"}},
            {"type": "slider", "name": "delay_T", "label": "Delay T", "min": 0.01, "max": 5.0, "step": 0.01, "default": 0.5, "unit": "s", "group": "Parameters", "visible_when": {"preset": "time_delay"}},
            {"type": "expression", "name": "custom_num", "label": "Numerator coeffs (high\u2192low)", "default": "1", "group": "Custom TF", "visible_when": {"preset": "custom"}},
            {"type": "expression", "name": "custom_den", "label": "Denominator coeffs (high\u2192low)", "default": "1, 3, 2", "group": "Custom TF", "visible_when": {"preset": "custom"}},
            {"type": "slider", "name": "freq_min_exp", "label": "Min Freq (10^x)", "min": -3, "max": 0, "step": 0.1, "default": -2, "group": "Frequency Range"},
            {"type": "slider", "name": "freq_max_exp", "label": "Max Freq (10^x)", "min": 1, "max": 4, "step": 0.1, "default": 3, "group": "Frequency Range"},
        ],
        "default_params": {
            "preset": "stable_simple",
            "gain_K": 1.0,
            "omega_0": 5.0,
            "zeta": 0.5,
            "pole_a": 1.0,
            "pole_b": 2.0,
            "zero_z": 3.0,
            "delay_T": 0.5,
            "custom_num": "1",
            "custom_den": "1, 3, 2",
            "freq_min_exp": -2,
            "freq_max_exp": 3,
        },
        "plots": [
            {"id": "nyquist_plot", "title": "Nyquist Plot", "description": "L(j\u03c9) mapped from D-contour with encirclement analysis"},
            {"id": "d_contour_plot", "title": "D-Contour (S-Plane)", "description": "Nyquist contour path with OL poles and zeros"},
            {"id": "cl_pole_map", "title": "Closed-Loop Poles", "description": "Roots of 1+KL(s)=0 confirming stability via Z count"},
        ],
    },
    # =========================================================================
    # CONTROLLER TUNING LAB
    # =========================================================================
    {
        "id": "controller_tuning_lab",
        "name": "Controller Tuning Lab",
        "description": "Design and tune PID, Lead-Lag, and modern state-space controllers (LQR, LQG, pole placement) for various plants. Compare tuning methods including Ziegler-Nichols, Cohen-Coon, Lambda, IMC, and ITAE optimal.",
        "category": "Control Systems",
        "thumbnail": "🎛️",
        "tags": ["PID", "tuning", "Ziegler-Nichols", "control", "step response", "Bode", "stability", "LQR", "LQG", "Kalman filter", "pole placement", "state feedback", "optimal control"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "plant_preset", "label": "Plant Type",
             "options": [
                 {"value": "first_order", "label": "1st Order: K/(τs+1)"},
                 {"value": "second_order", "label": "2nd Order: Kω²/(s²+2ζωs+ω²)"},
                 {"value": "integrator", "label": "Integrator: K/s"},
                 {"value": "double_integrator", "label": "Double Integrator: K/s²"},
                 {"value": "fopdt", "label": "1st Order + Delay: Ke^(-Ls)/(τs+1)"},
                 {"value": "dc_motor", "label": "DC Motor: K/(s(Js+b))"},
                 {"value": "unstable", "label": "Unstable: K/(s-a)"},
                 {"value": "custom", "label": "Custom TF (enter coefficients)"},
             ],
             "default": "first_order", "group": "Plant"},
            {"type": "slider", "name": "plant_gain", "label": "Plant Gain K",
             "min": 0.1, "max": 20, "step": 0.1, "default": 1.0, "group": "Plant"},
            {"type": "slider", "name": "plant_tau", "label": "Time Constant τ",
             "min": 0.1, "max": 10, "step": 0.1, "default": 1.0, "unit": "s", "group": "Plant",
             "visible_when": {"plant_preset": ["first_order", "fopdt"]}},
            {"type": "slider", "name": "plant_zeta", "label": "Damping Ratio ζ",
             "min": 0.05, "max": 2.0, "step": 0.01, "default": 0.5, "group": "Plant",
             "visible_when": {"plant_preset": "second_order"}},
            {"type": "slider", "name": "plant_omega", "label": "Natural Freq ωn",
             "min": 0.5, "max": 20, "step": 0.5, "default": 5.0, "unit": "rad/s", "group": "Plant",
             "visible_when": {"plant_preset": "second_order"}},
            {"type": "slider", "name": "plant_delay", "label": "Time Delay L",
             "min": 0.01, "max": 5.0, "step": 0.01, "default": 0.5, "unit": "s", "group": "Plant",
             "visible_when": {"plant_preset": "fopdt"}},
            {"type": "slider", "name": "plant_J", "label": "Inertia J",
             "min": 0.01, "max": 2.0, "step": 0.01, "default": 0.1, "unit": "kg·m²", "group": "Plant",
             "visible_when": {"plant_preset": "dc_motor"}},
            {"type": "slider", "name": "plant_b", "label": "Friction b",
             "min": 0.01, "max": 2.0, "step": 0.01, "default": 0.5, "unit": "N·m·s", "group": "Plant",
             "visible_when": {"plant_preset": "dc_motor"}},
            {"type": "slider", "name": "plant_a", "label": "Unstable Pole a",
             "min": 0.1, "max": 10, "step": 0.1, "default": 1.0, "group": "Plant",
             "visible_when": {"plant_preset": "unstable"}},
            {"type": "expression", "name": "custom_num", "label": "Numerator Coefficients",
             "default": "1", "group": "Plant",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "custom_den", "label": "Denominator Coefficients",
             "default": "1, 1", "group": "Plant",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "select", "name": "controller_type", "label": "Controller Type",
             "options": [
                 {"value": "P", "label": "P (Proportional)"},
                 {"value": "PI", "label": "PI (Proportional-Integral)"},
                 {"value": "PD", "label": "PD (Proportional-Derivative)"},
                 {"value": "PID", "label": "PID (Full)"},
                 {"value": "lead_lag", "label": "Lead-Lag Compensator"},
                 {"value": "state_feedback", "label": "State Feedback (manual K)"},
                 {"value": "pole_placement", "label": "Pole Placement"},
                 {"value": "lqr", "label": "LQR (Optimal)"},
                 {"value": "lqg", "label": "LQG (LQR + Kalman Filter)"},
             ],
             "default": "PID", "group": "Controller"},
            {"type": "slider", "name": "Kp", "label": "Proportional Gain Kp",
             "min": 0, "max": 100, "step": 0.01, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": ["P", "PI", "PD", "PID"]}},
            {"type": "slider", "name": "Ki", "label": "Integral Gain Ki",
             "min": 0, "max": 100, "step": 0.01, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": ["PI", "PID"]}},
            {"type": "slider", "name": "Kd", "label": "Derivative Gain Kd",
             "min": 0, "max": 100, "step": 0.01, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": ["PD", "PID"]}},
            {"type": "slider", "name": "deriv_filter_N", "label": "Derivative Filter N",
             "min": 1, "max": 200, "step": 1, "default": 20, "group": "Controller",
             "visible_when": {"controller_type": ["PD", "PID"]}},
            {"type": "slider", "name": "lead_lag_Kc", "label": "Compensator Gain Kc",
             "min": 0.01, "max": 50, "step": 0.01, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": "lead_lag"}},
            {"type": "slider", "name": "lead_lag_zero", "label": "Zero Location z",
             "min": 0.1, "max": 50, "step": 0.1, "default": 2.0, "group": "Controller",
             "visible_when": {"controller_type": "lead_lag"}},
            {"type": "slider", "name": "lead_lag_pole", "label": "Pole Location p",
             "min": 0.1, "max": 50, "step": 0.1, "default": 10.0, "group": "Controller",
             "visible_when": {"controller_type": "lead_lag"}},
            # State feedback gains
            {"type": "slider", "name": "sf_k1", "label": "K\u2081 (state 1)",
             "min": -50, "max": 50, "step": 0.1, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": "state_feedback"}},
            {"type": "slider", "name": "sf_k2", "label": "K\u2082 (state 2)",
             "min": -50, "max": 50, "step": 0.1, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": "state_feedback"}},
            {"type": "slider", "name": "sf_k3", "label": "K\u2083 (state 3)",
             "min": -50, "max": 50, "step": 0.1, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": "state_feedback"}},
            {"type": "slider", "name": "sf_k4", "label": "K\u2084 (state 4)",
             "min": -50, "max": 50, "step": 0.1, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": "state_feedback"}},
            # Pole placement
            {"type": "slider", "name": "pp_pole1_real", "label": "Pole 1 Real",
             "min": -20, "max": 0, "step": 0.1, "default": -2.0, "group": "Controller",
             "visible_when": {"controller_type": "pole_placement"}},
            {"type": "slider", "name": "pp_pole1_imag", "label": "Pole 1 Imag",
             "min": -20, "max": 20, "step": 0.1, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": "pole_placement"}},
            {"type": "slider", "name": "pp_pole2_real", "label": "Pole 2 Real",
             "min": -20, "max": 0, "step": 0.1, "default": -3.0, "group": "Controller",
             "visible_when": {"controller_type": "pole_placement"}},
            {"type": "slider", "name": "pp_pole2_imag", "label": "Pole 2 Imag",
             "min": -20, "max": 20, "step": 0.1, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": "pole_placement"}},
            {"type": "slider", "name": "pp_pole3_real", "label": "Pole 3 Real",
             "min": -20, "max": 0, "step": 0.1, "default": -5.0, "group": "Controller",
             "visible_when": {"controller_type": "pole_placement"}},
            {"type": "slider", "name": "pp_pole3_imag", "label": "Pole 3 Imag",
             "min": -20, "max": 20, "step": 0.1, "default": 0.0, "group": "Controller",
             "visible_when": {"controller_type": "pole_placement"}},
            # LQR / LQG control weights
            {"type": "slider", "name": "lqr_q1", "label": "Q\u2081 (state 1 cost)",
             "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": ["lqr", "lqg"]}},
            {"type": "slider", "name": "lqr_q2", "label": "Q\u2082 (state 2 cost)",
             "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": ["lqr", "lqg"]}},
            {"type": "slider", "name": "lqr_r", "label": "R (control effort cost)",
             "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": ["lqr", "lqg"]}},
            # LQG Kalman filter noise weights
            {"type": "slider", "name": "lqg_qw1", "label": "Qw\u2081 (process noise state 1)",
             "min": 0.001, "max": 100, "step": 0.001, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": "lqg"}},
            {"type": "slider", "name": "lqg_qw2", "label": "Qw\u2082 (process noise state 2)",
             "min": 0.001, "max": 100, "step": 0.001, "default": 1.0, "group": "Controller",
             "visible_when": {"controller_type": "lqg"}},
            {"type": "slider", "name": "lqg_rv", "label": "Rv (measurement noise)",
             "min": 0.001, "max": 100, "step": 0.001, "default": 0.1, "group": "Controller",
             "visible_when": {"controller_type": "lqg"}},
            {"type": "select", "name": "tuning_method", "label": "Tuning Method",
             "options": [
                 {"value": "manual", "label": "Manual (use sliders)"},
                 {"value": "zn_open", "label": "Ziegler-Nichols (Open-Loop)"},
                 {"value": "zn_closed", "label": "Ziegler-Nichols (Closed-Loop)"},
                 {"value": "cohen_coon", "label": "Cohen-Coon"},
                 {"value": "lambda_tuning", "label": "Lambda Tuning"},
                 {"value": "imc", "label": "IMC Tuning"},
                 {"value": "itae_optimal", "label": "ITAE Optimal (Numerical)"},
                 {"value": "de_optimal", "label": "Differential Evolution (Global)"},
                 {"value": "es_adaptive", "label": "Evolution Strategies (Adaptive)"},
                 {"value": "ppo_rl", "label": "Actor-Critic RL (A2C)"},
             ],
             "default": "manual", "group": "Tuning",
             "visible_when": {"controller_type": ["P", "PI", "PD", "PID"]}},
            {"type": "slider", "name": "lambda_cl_tau", "label": "Desired CL Time Constant λ",
             "min": 0.1, "max": 10, "step": 0.1, "default": 1.0, "unit": "s", "group": "Tuning",
             "visible_when": {"tuning_method": "lambda_tuning"}},
            {"type": "button", "name": "apply_tuning", "label": "Apply Auto-Tune", "group": "Tuning",
             "visible_when": {"tuning_method": ["zn_open", "zn_closed", "cohen_coon",
                                                 "lambda_tuning", "imc", "itae_optimal",
                                                 "de_optimal", "es_adaptive", "ppo_rl"]}},
            {"type": "slider", "name": "es_generations", "label": "ES Generations",
             "min": 50, "max": 500, "step": 50, "default": 200, "group": "Tuning",
             "visible_when": {"tuning_method": "es_adaptive"}},
            {"type": "button", "name": "es_train", "label": "Train ES Policy", "group": "Tuning",
             "visible_when": {"tuning_method": "es_adaptive"}},
            {"type": "slider", "name": "rl_timesteps", "label": "A2C Episodes",
             "min": 1000, "max": 20000, "step": 1000, "default": 5000, "group": "Tuning",
             "visible_when": {"tuning_method": "ppo_rl"}},
            {"type": "button", "name": "ppo_train", "label": "Train A2C Agent", "group": "Tuning",
             "visible_when": {"tuning_method": "ppo_rl"}},
            {"type": "slider", "name": "sim_duration", "label": "Simulation Duration",
             "min": 1, "max": 30, "step": 0.5, "default": 10, "unit": "s", "group": "Display"},
            {"type": "button", "name": "save_reference", "label": "Save as Reference", "group": "Display"},
            {"type": "button", "name": "clear_references", "label": "Clear All References", "group": "Display"},
        ],
        "default_params": {
            "plant_preset": "first_order",
            "plant_gain": 1.0,
            "plant_tau": 1.0,
            "plant_zeta": 0.5,
            "plant_omega": 5.0,
            "plant_delay": 0.5,
            "plant_J": 0.1,
            "plant_b": 0.5,
            "plant_a": 1.0,
            "custom_num": "1",
            "custom_den": "1, 1",
            "controller_type": "PID",
            "Kp": 1.0,
            "Ki": 0.0,
            "Kd": 0.0,
            "deriv_filter_N": 20,
            "lead_lag_Kc": 1.0,
            "lead_lag_zero": 2.0,
            "lead_lag_pole": 10.0,
            "tuning_method": "manual",
            "lambda_cl_tau": 1.0,
            "sf_k1": 1.0,
            "sf_k2": 0.0,
            "sf_k3": 0.0,
            "sf_k4": 0.0,
            "pp_pole1_real": -2.0,
            "pp_pole1_imag": 0.0,
            "pp_pole2_real": -3.0,
            "pp_pole2_imag": 0.0,
            "pp_pole3_real": -5.0,
            "pp_pole3_imag": 0.0,
            "lqr_q1": 1.0,
            "lqr_q2": 1.0,
            "lqr_r": 1.0,
            "es_generations": 200,
            "rl_timesteps": 5000,
            "sim_duration": 10,
        },
        "plots": [
            {"id": "step_response", "title": "Closed-Loop Step Response", "description": "Unit step response with annotations"},
            {"id": "bode_magnitude", "title": "Open-Loop Bode: Magnitude", "description": "Magnitude plot with GM marker"},
            {"id": "bode_phase", "title": "Open-Loop Bode: Phase", "description": "Phase plot with PM marker"},
            {"id": "pole_zero_map", "title": "Closed-Loop Pole-Zero Map", "description": "Poles/zeros in s-plane"},
            {"id": "control_effort", "title": "Control Effort u(t)", "description": "Controller output signal"},
            {"id": "error_signal", "title": "Error Signal e(t)", "description": "Tracking error"},
            {"id": "nyquist", "title": "Nyquist Plot", "description": "Open-loop Nyquist contour"},
        ],
    },

    # =========================================================================
    # LEAD-LAG COMPENSATOR DESIGNER
    # =========================================================================
    {
        "id": "lead_lag_designer",
        "name": "Lead-Lag Compensator Designer",
        "description": "Design lead and lag compensators using the textbook \u03b1/\u03c9m parameterization. See individual phase contributions, Bode/Nichols/step analysis, and tune for desired phase/gain margins.",
        "category": "Control Systems",
        "thumbnail": "\u2699\ufe0f",
        "tags": ["lead", "lag", "compensator", "Bode", "Nichols", "phase margin", "gain margin", "frequency domain"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "plant_preset", "label": "Plant Type",
             "options": [
                 {"value": "first_order", "label": "1st Order: K/(s+1)"},
                 {"value": "type1", "label": "Type 1: K/[s(s+1)]"},
                 {"value": "second_order", "label": "2nd Order: K\u03c9n\u00b2/(s\u00b2+2\u03b6\u03c9ns+\u03c9n\u00b2)"},
                 {"value": "type1_two_poles", "label": "Type 1+2P: K/[s(s+1)(0.5s+1)]"},
                 {"value": "dc_motor", "label": "DC Motor: K/[s(s+5)]"},
                 {"value": "custom", "label": "Custom TF"},
             ],
             "default": "type1", "group": "Plant"},
            {"type": "slider", "name": "plant_K", "label": "Plant Gain K",
             "min": 0.1, "max": 50, "step": 0.1, "default": 1.0, "group": "Plant",
             "visible_when": {"plant_preset": ["first_order", "type1", "second_order", "type1_two_poles", "dc_motor"]}},
            {"type": "slider", "name": "plant_wn", "label": "Natural Freq \u03c9n",
             "min": 0.5, "max": 20, "step": 0.1, "default": 4.0, "unit": "rad/s", "group": "Plant",
             "visible_when": {"plant_preset": "second_order"}},
            {"type": "slider", "name": "plant_zeta", "label": "Damping \u03b6",
             "min": 0.05, "max": 2.0, "step": 0.01, "default": 0.5, "group": "Plant",
             "visible_when": {"plant_preset": "second_order"}},
            {"type": "expression", "name": "custom_num", "label": "Numerator Coefficients",
             "default": "1", "group": "Plant",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "custom_den", "label": "Denominator Coefficients",
             "default": "1, 1, 0", "group": "Plant",
             "visible_when": {"plant_preset": "custom"}},
            # Lead
            {"type": "checkbox", "name": "lead_enable", "label": "Enable Lead Section",
             "default": True, "group": "Lead Compensator"},
            {"type": "slider", "name": "lead_alpha", "label": "\u03b1 (smaller = more phase)",
             "min": 0.02, "max": 0.98, "step": 0.01, "default": 0.1, "group": "Lead Compensator",
             "visible_when": {"lead_enable": True}},
            {"type": "slider", "name": "lead_wm", "label": "\u03c9m (max-phase freq)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "unit": "rad/s", "group": "Lead Compensator",
             "visible_when": {"lead_enable": True}},
            # Lag
            {"type": "checkbox", "name": "lag_enable", "label": "Enable Lag Section",
             "default": False, "group": "Lag Compensator"},
            {"type": "slider", "name": "lag_beta", "label": "\u03b2 (smaller = more LF boost)",
             "min": 0.02, "max": 0.98, "step": 0.01, "default": 0.1, "group": "Lag Compensator",
             "visible_when": {"lag_enable": True}},
            {"type": "slider", "name": "lag_wm", "label": "\u03c9m (center freq)",
             "min": 0.001, "max": 10, "step": 0.001, "default": 0.1, "unit": "rad/s", "group": "Lag Compensator",
             "visible_when": {"lag_enable": True}},
            # Design
            {"type": "slider", "name": "gain_Kc", "label": "Compensator Gain Kc",
             "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "Design"},
            {"type": "slider", "name": "pm_target", "label": "PM Target",
             "min": 0, "max": 90, "step": 1, "default": 45, "unit": "\u00b0", "group": "Design"},
            {"type": "checkbox", "name": "show_components", "label": "Show Plant & Comp Traces",
             "default": True, "group": "Design"},
        ],
        "default_params": {
            "plant_preset": "type1",
            "plant_K": 1.0,
            "plant_wn": 4.0,
            "plant_zeta": 0.5,
            "custom_num": "1",
            "custom_den": "1, 1, 0",
            "lead_enable": True,
            "lead_alpha": 0.1,
            "lead_wm": 10.0,
            "lag_enable": False,
            "lag_beta": 0.1,
            "lag_wm": 0.1,
            "gain_Kc": 1.0,
            "pm_target": 45,
            "show_components": True,
        },
        "plots": [
            {"id": "bode_magnitude", "title": "Bode: Magnitude", "description": "Plant, compensator, and open-loop magnitude"},
            {"id": "bode_phase", "title": "Bode: Phase", "description": "Phase with PM annotation and target line"},
            {"id": "step_response", "title": "Closed-Loop Step Response", "description": "Unit step response with metrics"},
            {"id": "pole_zero_map", "title": "Pole-Zero Map", "description": "OL and CL poles/zeros"},
            {"id": "compensator_phase", "title": "Compensator Phase Breakdown", "description": "Lead and lag phase contributions"},
            {"id": "nichols_chart", "title": "Nichols Chart", "description": "Open-loop gain vs phase"},
        ],
    },

    # =========================================================================
    # STEADY-STATE ERROR ANALYZER
    # =========================================================================
    {
        "id": "steady_state_error",
        "name": "Steady-State Error Analyzer",
        "description": "Full steady-state error analysis: system type classification, error constants (Kp, Kv, Ka), gain/phase margins, sensitivity functions, non-unity feedback H(s), disturbance rejection, and all-inputs comparison mode.",
        "category": "Control Systems",
        "thumbnail": "\U0001f3af",
        "tags": ["steady-state error", "system type", "error constants", "Kp", "Kv", "Ka", "final value theorem", "tracking", "gain", "sensitivity", "margins", "disturbance", "Bode"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "plant_preset", "label": "Plant Preset", "options": [
                {"value": "type0_first", "label": "Type 0 \u2014 K/(s+2)"},
                {"value": "type0_second", "label": "Type 0 \u2014 K/((s+1)(s+3))"},
                {"value": "type1_standard", "label": "Type 1 \u2014 K/(s(s+5))"},
                {"value": "type1_two_pole", "label": "Type 1 \u2014 K/(s(s+1)(s+4))"},
                {"value": "type2_standard", "label": "Type 2 \u2014 K/(s\u00b2(s+10))"},
                {"value": "type2_complex", "label": "Type 2 \u2014 K/(s\u00b2(s+2)(s+5))"},
                {"value": "type3", "label": "Type 3 \u2014 K/(s\u00b3(s+4))"},
                {"value": "dc_motor_pos", "label": "DC Motor Position"},
                {"value": "antenna_track", "label": "Antenna Tracking"},
                {"value": "thermal", "label": "Thermal System"},
                {"value": "cruise_control", "label": "Cruise Control"},
                {"value": "custom", "label": "Custom G(s)"},
            ], "default": "type1_standard", "group": "Plant"},
            {"type": "expression", "name": "plant_num", "label": "Numerator coefficients", "default": "1", "group": "Plant", "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "plant_den", "label": "Denominator coefficients", "default": "1, 5, 0", "group": "Plant", "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "gain_K", "label": "Gain K", "min": 0.1, "max": 200, "step": 0.1, "default": 10.0, "group": "Gain"},
            {"type": "select", "name": "input_type", "label": "Input Signal", "options": [
                {"value": "step", "label": "Step \u2014 r(t) = Au(t)"},
                {"value": "ramp", "label": "Ramp \u2014 r(t) = Atu(t)"},
                {"value": "parabolic", "label": "Parabolic \u2014 r(t) = \u00bdAt\u00b2u(t)"},
                {"value": "all", "label": "All Inputs (Comparison)"},
            ], "default": "step", "group": "Input"},
            {"type": "slider", "name": "input_magnitude", "label": "Magnitude A", "min": 0.1, "max": 10, "step": 0.1, "default": 1.0, "group": "Input"},
            {"type": "select", "name": "feedback_type", "label": "Feedback Path", "options": [
                {"value": "unity", "label": "Unity: H(s) = 1"},
                {"value": "custom", "label": "Custom H(s)"},
            ], "default": "unity", "group": "Feedback"},
            {"type": "expression", "name": "feedback_num", "label": "H(s) numerator", "default": "1", "group": "Feedback", "visible_when": {"feedback_type": "custom"}},
            {"type": "expression", "name": "feedback_den", "label": "H(s) denominator", "default": "1, 0.1", "group": "Feedback", "visible_when": {"feedback_type": "custom"}},
            {"type": "select", "name": "disturbance_mode", "label": "Disturbance", "options": [
                {"value": "none", "label": "No Disturbance"},
                {"value": "input", "label": "Input Disturbance (before plant)"},
                {"value": "output", "label": "Output Disturbance (after plant)"},
            ], "default": "none", "group": "Disturbance"},
            {"type": "slider", "name": "disturbance_magnitude", "label": "Disturbance Magnitude", "min": 0.0, "max": 5.0, "step": 0.1, "default": 1.0, "group": "Disturbance", "visible_when": {"disturbance_mode": ["input", "output"]}},
        ],
        "default_params": {
            "plant_preset": "type1_standard",
            "plant_num": "1",
            "plant_den": "1, 5, 0",
            "gain_K": 10.0,
            "input_type": "step",
            "input_magnitude": 1.0,
            "feedback_type": "unity",
            "feedback_num": "1",
            "feedback_den": "1, 0.1",
            "disturbance_mode": "none",
            "disturbance_magnitude": 1.0,
        },
        "plots": [
            {"id": "time_response", "title": "System Response", "description": "Output y(t) tracking reference r(t) — single or all-inputs comparison"},
            {"id": "error_signal", "title": "Error Signal", "description": "Error e(t) = r(t) - y(t) converging to ess"},
            {"id": "bode_ol", "title": "Open-Loop Bode", "description": "L(s) = G(s)H(s) magnitude & phase with GM/PM markers"},
            {"id": "ess_vs_gain", "title": "Error vs Gain", "description": "Steady-state error as function of gain K with stability regions"},
            {"id": "sensitivity", "title": "Sensitivity Functions", "description": "S(jw) and T(jw) — the fundamental design tradeoff"},
            {"id": "pole_zero_map", "title": "Pole-Zero Map", "description": "Open-loop and closed-loop poles and zeros"},
        ],
    },
    # =========================================================================
    # NONLINEAR PHASE PORTRAIT ANALYZER
    # =========================================================================
    {
        "id": "phase_portrait",
        "name": "Nonlinear Phase Portrait Analyzer",
        "description": "Explore 2D nonlinear dynamical systems through vector fields, trajectories, and equilibrium classification. Click to place initial conditions and watch trajectories evolve. Jacobian eigenvalue analysis classifies each equilibrium as node, spiral, saddle, or center.",
        "category": "Control Systems",
        "thumbnail": "🌀",
        "tags": ["nonlinear", "phase portrait", "equilibrium", "Jacobian", "Khalil", "dynamical systems", "vector field", "trajectory", "stability"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "preset", "label": "System Preset", "options": [
                {"value": "simple_pendulum", "label": "Simple Pendulum (damped)"},
                {"value": "van_der_pol", "label": "Van der Pol Oscillator"},
                {"value": "lotka_volterra", "label": "Lotka-Volterra"},
                {"value": "duffing", "label": "Duffing (unforced)"},
                {"value": "limit_cycle", "label": "Limit Cycle"},
                {"value": "custom", "label": "Custom Equations"},
            ], "default": "simple_pendulum", "group": "System"},
            {"type": "expression", "name": "f_expr", "label": "ẋ₁ = f(x₁, x₂)", "default": "x2", "group": "System"},
            {"type": "expression", "name": "g_expr", "label": "ẋ₂ = g(x₁, x₂)", "default": "-sin(x1) - 0.5*x2", "group": "System"},
            {"type": "slider", "name": "mu", "label": "μ (nonlinearity)", "min": 0.0, "max": 5.0, "step": 0.1, "default": 1.0, "group": "Parameters", "visible_when": {"preset": "van_der_pol"}},
            {"type": "slider", "name": "alpha", "label": "α (prey growth)", "min": 0.1, "max": 3.0, "step": 0.1, "default": 1.0, "group": "Parameters", "visible_when": {"preset": "lotka_volterra"}},
            {"type": "slider", "name": "beta", "label": "β (predation)", "min": 0.1, "max": 2.0, "step": 0.1, "default": 0.5, "group": "Parameters", "visible_when": {"preset": "lotka_volterra"}},
            {"type": "slider", "name": "gamma", "label": "γ (predator death)", "min": 0.1, "max": 2.0, "step": 0.1, "default": 0.5, "group": "Parameters", "visible_when": {"preset": "lotka_volterra"}},
            {"type": "slider", "name": "delta_lv", "label": "δ (predator growth)", "min": 0.1, "max": 2.0, "step": 0.1, "default": 0.2, "group": "Parameters", "visible_when": {"preset": "lotka_volterra"}},
            {"type": "slider", "name": "delta_duffing", "label": "δ (damping)", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0.3, "group": "Parameters", "visible_when": {"preset": "duffing"}},
            {"type": "slider", "name": "grid_density", "label": "Grid Density", "min": 10, "max": 30, "step": 1, "default": 20, "group": "View"},
            {"type": "slider", "name": "trajectory_time", "label": "Trajectory Duration", "min": 5, "max": 60, "step": 1, "default": 20, "unit": "s", "group": "View"},
            {"type": "slider", "name": "x_min", "label": "x₁ Min", "min": -20, "max": 0, "step": 0.5, "default": -8, "group": "View"},
            {"type": "slider", "name": "x_max", "label": "x₁ Max", "min": 0, "max": 20, "step": 0.5, "default": 8, "group": "View"},
            {"type": "slider", "name": "y_min", "label": "x₂ Min", "min": -20, "max": 0, "step": 0.5, "default": -4, "group": "View"},
            {"type": "slider", "name": "y_max", "label": "x₂ Max", "min": 0, "max": 20, "step": 0.5, "default": 4, "group": "View"},
        ],
        "default_params": {
            "preset": "simple_pendulum",
            "f_expr": "x2",
            "g_expr": "-sin(x1) - 0.5*x2",
            "mu": 1.0,
            "alpha": 1.0, "beta": 0.5, "gamma": 0.5, "delta_lv": 0.2,
            "delta_duffing": 0.3,
            "grid_density": 20, "trajectory_time": 20,
            "x_min": -8, "x_max": 8, "y_min": -4, "y_max": 4,
        },
        "plots": [
            {"id": "phase_portrait", "title": "Phase Portrait", "description": "Vector field, trajectories, and classified equilibria in the x₁-x₂ plane"},
            {"id": "time_series", "title": "Time Response", "description": "x₁(t) and x₂(t) for the most recent trajectory"},
        ],
    },
    # =========================================================================
    # NONLINEAR CONTROL LAB
    # =========================================================================
    {
        "id": "nonlinear_control_lab",
        "name": "Nonlinear Control Lab",
        "description": "Linearize nonlinear plants at equilibria, design LQR/pole-placement controllers, and validate with side-by-side linear vs nonlinear simulation.",
        "category": "Control Systems",
        "thumbnail": "🔬",
        "tags": ["nonlinear", "linearization", "Jacobian", "LQR", "pole placement",
                 "region of attraction", "state feedback", "equilibrium"],
        "has_simulator": True,
        "controls": [
            {"type": "select", "name": "plant_preset", "label": "Plant", "options": [
                {"value": "inverted_pendulum", "label": "Inverted Pendulum on Cart"},
                {"value": "ball_and_beam", "label": "Ball and Beam"},
                {"value": "coupled_tanks", "label": "Coupled Tanks (MIMO)"},
                {"value": "van_der_pol", "label": "Van der Pol + Input"},
                {"value": "custom", "label": "Custom ODE"},
            ], "default": "inverted_pendulum", "group": "Plant"},
            # Only the pendulum has more than one equilibrium; the other presets
            # have one, so "Equilibrium 2/3" were inert or duplicates (BUG-301)
            {"type": "select", "name": "equilibrium_idx", "label": "Equilibrium", "options": [
                {"value": "0", "label": "Upright (\u03b8 = \u03c0)"},
                {"value": "1", "label": "Hanging (\u03b8 = 0)"},
            ], "default": "0", "group": "Plant", "visible_when": {"plant_preset": "inverted_pendulum"}},
            {"type": "select", "name": "controller_method", "label": "Controller", "options": [
                {"value": "lqr", "label": "LQR (Linear Quadratic Regulator)"},
                {"value": "pole_placement", "label": "Pole Placement"},
            ], "default": "lqr", "group": "Controller"},

            # LQR weights
            {"type": "slider", "name": "lqr_q1", "label": "Q₁₁", "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller_method": "lqr"}},
            {"type": "slider", "name": "lqr_q2", "label": "Q₂₂", "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller_method": "lqr"}},
            {"type": "slider", "name": "lqr_q3", "label": "Q₃₃", "min": 0.01, "max": 100, "step": 0.01, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller_method": "lqr", "plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},
            {"type": "slider", "name": "lqr_q4", "label": "Q₄₄", "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller_method": "lqr", "plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},
            {"type": "slider", "name": "lqr_r1", "label": "R₁₁", "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller_method": "lqr"}},
            {"type": "slider", "name": "lqr_r2", "label": "R₂₂ (MIMO)", "min": 0.01, "max": 100, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller_method": "lqr", "plant_preset": ["coupled_tanks", "custom"]}},

            # Pole placement
            {"type": "slider", "name": "pole_real_1", "label": "Pole 1 Real", "min": -20, "max": 0, "step": 0.1, "default": -2.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement"}},
            {"type": "slider", "name": "pole_imag_1", "label": "Pole 1 Imag", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement"}},
            {"type": "slider", "name": "pole_real_2", "label": "Pole 2 Real", "min": -20, "max": 0, "step": 0.1, "default": -3.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement"}},
            {"type": "slider", "name": "pole_imag_2", "label": "Pole 2 Imag", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement"}},
            {"type": "slider", "name": "pole_real_3", "label": "Pole 3 Real", "min": -20, "max": 0, "step": 0.1, "default": -4.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement", "plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},
            {"type": "slider", "name": "pole_imag_3", "label": "Pole 3 Imag", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement", "plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},
            {"type": "slider", "name": "pole_real_4", "label": "Pole 4 Real", "min": -20, "max": 0, "step": 0.1, "default": -5.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement", "plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},
            {"type": "slider", "name": "pole_imag_4", "label": "Pole 4 Imag", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Desired Poles",
             "visible_when": {"controller_method": "pole_placement", "plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},

            # Initial condition offsets
            {"type": "slider", "name": "ic_offset_1", "label": "IC offset x₁", "min": -5, "max": 5, "step": 0.1, "default": 0.0, "group": "Initial Condition"},
            {"type": "slider", "name": "ic_offset_2", "label": "IC offset x₂", "min": -5, "max": 5, "step": 0.1, "default": 0.1, "group": "Initial Condition"},
            {"type": "slider", "name": "ic_offset_3", "label": "IC offset x₃", "min": -5, "max": 5, "step": 0.1, "default": 0.2, "group": "Initial Condition", "visible_when": {"plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},
            {"type": "slider", "name": "ic_offset_4", "label": "IC offset x₄", "min": -5, "max": 5, "step": 0.1, "default": 0.0, "group": "Initial Condition", "visible_when": {"plant_preset": ["inverted_pendulum", "ball_and_beam", "custom"]}},

            # Simulation
            {"type": "slider", "name": "sim_time", "label": "Sim Time", "min": 1, "max": 30, "step": 0.5, "default": 10.0, "unit": "s", "group": "Simulation"},
            {"type": "checkbox", "name": "show_linear", "label": "Show Linear Prediction", "default": True, "group": "Display"},
            {"type": "checkbox", "name": "show_vector_field", "label": "Show Vector Field", "default": True, "group": "Display"},
            {"type": "checkbox", "name": "show_streamlines", "label": "Show Streamlines", "default": True, "group": "Display"},
            {"type": "select", "name": "projection_x", "label": "Phase X-axis", "options": [
                {"value": "0", "label": "State 1"}, {"value": "1", "label": "State 2"},
                {"value": "2", "label": "State 3"}, {"value": "3", "label": "State 4"},
            ], "default": "0", "group": "Display"},
            {"type": "select", "name": "projection_y", "label": "Phase Y-axis", "options": [
                {"value": "0", "label": "State 1"}, {"value": "1", "label": "State 2"},
                {"value": "2", "label": "State 3"}, {"value": "3", "label": "State 4"},
            ], "default": "2", "group": "Display"},
            {"type": "button", "name": "compute_roa", "label": "Compute Region of Attraction", "group": "Analysis"},

            # Custom ODE
            {"type": "select", "name": "n_states_custom", "label": "States", "options": [
                {"value": "2", "label": "2 states"}, {"value": "3", "label": "3 states"}, {"value": "4", "label": "4 states"},
            ], "default": "2", "group": "Custom ODE", "visible_when": {"plant_preset": "custom"}},
            {"type": "select", "name": "n_inputs_custom", "label": "Inputs", "options": [
                {"value": "1", "label": "1 input"}, {"value": "2", "label": "2 inputs"},
            ], "default": "1", "group": "Custom ODE", "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "f1_expr", "label": "ẋ₁ =", "default": "x2", "group": "Custom ODE",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "f2_expr", "label": "ẋ₂ =", "default": "-sin(x1) - 0.5*x2 + u1", "group": "Custom ODE",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "f3_expr", "label": "ẋ₃ =", "default": "x4", "group": "Custom ODE",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "expression", "name": "f4_expr", "label": "ẋ₄ =", "default": "-x3 + u1", "group": "Custom ODE",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "eq_x1", "label": "x₁*", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Custom Equilibrium",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "eq_x2", "label": "x₂*", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Custom Equilibrium",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "eq_x3", "label": "x₃*", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Custom Equilibrium",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "eq_x4", "label": "x₄*", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Custom Equilibrium",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "eq_u1", "label": "u₁*", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Custom Equilibrium",
             "visible_when": {"plant_preset": "custom"}},
            {"type": "slider", "name": "eq_u2", "label": "u₂*", "min": -10, "max": 10, "step": 0.1, "default": 0.0, "group": "Custom Equilibrium",
             "visible_when": {"plant_preset": "custom"}},
        ],
        "default_params": {
            "plant_preset": "inverted_pendulum", "equilibrium_idx": "0",
            "controller_method": "lqr",
            "lqr_q1": 1.0, "lqr_q2": 1.0, "lqr_q3": 10.0, "lqr_q4": 1.0,
            "lqr_r1": 1.0, "lqr_r2": 1.0,
            "pole_real_1": -2.0, "pole_imag_1": 0.0,
            "pole_real_2": -3.0, "pole_imag_2": 0.0,
            "pole_real_3": -4.0, "pole_imag_3": 0.0,
            "pole_real_4": -5.0, "pole_imag_4": 0.0,
            "ic_offset_1": 0.0, "ic_offset_2": 0.1,
            "ic_offset_3": 0.2, "ic_offset_4": 0.0,
            "sim_time": 10.0, "projection_x": "0", "projection_y": "2",
            "show_linear": True, "show_vector_field": True, "show_streamlines": True,
            "n_states_custom": "2", "n_inputs_custom": "1",
            "f1_expr": "x2", "f2_expr": "-sin(x1) - 0.5*x2 + u1",
            "f3_expr": "x4", "f4_expr": "-x3 + u1",
            "eq_x1": 0.0, "eq_x2": 0.0, "eq_x3": 0.0, "eq_x4": 0.0,
            "eq_u1": 0.0, "eq_u2": 0.0,
        },
        "plots": [
            {"id": "time_response", "title": "Time Response", "description": "State trajectories: solid=nonlinear, dashed=linear prediction"},
            {"id": "control_effort", "title": "Control Effort", "description": "Control input u(t) for both linear and nonlinear simulations"},
            {"id": "eigenvalue_map", "title": "Eigenvalue Map", "description": "OL and CL eigenvalues on the complex plane"},
            {"id": "roa_heatmap", "title": "Region of Attraction", "description": "Grid-based convergence analysis (computed on demand)"},
        ],
    },
    # ═══════════════════════════════════════════════════════════════════════
    # MIMO State-Space Design Studio
    # ═══════════════════════════════════════════════════════════════════════
    {
        "id": "mimo_design_studio",
        "name": "MIMO State-Space Design Studio",
        "description": (
            "Design and analyze multi-input multi-output (MIMO) state-space systems. "
            "Enter arbitrary A, B, C, D matrices or select from real-world presets "
            "(aircraft dynamics, coupled oscillators, flexible motor). Compute "
            "controllability/observability, design MIMO controllers via pole placement, "
            "LQR, or LQG, and visualize the full response matrix."
        ),
        "category": "Control Systems",
        "thumbnail": "\U0001f39b\ufe0f",
        "tags": [
            "MIMO", "state space", "multivariable", "pole placement", "LQR",
            "LQG", "Kalman filter", "controllability", "observability",
            "Riccati", "eigenvalues", "modern control", "optimal control",
        ],
        "has_simulator": True,
        "controls": [
            # ── System ──
            {
                "type": "select", "name": "preset", "label": "System Preset",
                "options": [
                    {"value": "aircraft_lateral", "label": "Aircraft Lateral Dynamics (4\u00d72\u00d72)"},
                    {"value": "coupled_spring_mass", "label": "Coupled Mass-Spring-Damper (4\u00d72\u00d72)"},
                    {"value": "dc_motor_flex", "label": "DC Motor + Flexible Load (4\u00d71\u00d72)"},
                    {"value": "custom", "label": "Custom Matrices"},
                ],
                "default": "aircraft_lateral", "group": "System",
                "description": "Select a real-world MIMO system or enter custom matrices.",
            },
            # ── Matrices ──
            {
                "type": "expression", "name": "matrix_a", "label": "A Matrix (rows ; separated)",
                "default": "-0.322, 0.064, 0.0364, -0.9917; 0, -0.465, 0.0121, 0; -0.015, -0.624, -0.275, 0; 0, 0.018, 0.318, 0",
                "group": "Matrices",
                "description": "n\u00d7n state matrix. Rows separated by semicolons, values by commas.",
            },
            {
                "type": "expression", "name": "matrix_b", "label": "B Matrix",
                "default": "0, 0.0064; -0.161, 0.0028; 0, -0.264; 0, 0",
                "group": "Matrices",
                "description": "n\u00d7m input matrix.",
            },
            {
                "type": "expression", "name": "matrix_c", "label": "C Matrix",
                "default": "1, 0, 0, 0; 0, 0, 0, 1",
                "group": "Matrices",
                "description": "p\u00d7n output matrix.",
            },
            {
                "type": "expression", "name": "matrix_d", "label": "D Matrix",
                "default": "0, 0; 0, 0",
                "group": "Matrices",
                "description": "p\u00d7m feedthrough matrix (usually zeros).",
            },
            # ── Controller Design ──
            {
                "type": "select", "name": "design_mode", "label": "Design Mode",
                "options": [
                    {"value": "analysis", "label": "Analysis Only"},
                    {"value": "pole_placement", "label": "Pole Placement"},
                    {"value": "lqr", "label": "LQR (Optimal)"},
                    {"value": "lqg", "label": "LQG (LQR + Kalman Filter)"},
                ],
                "default": "analysis", "group": "Controller Design",
                "description": "Analysis mode shows open-loop behavior. Design modes compute feedback controllers.",
            },
            {
                "type": "expression", "name": "desired_poles", "label": "Desired CL Poles",
                "default": "-1, -2, -3+1j, -3-1j",
                "group": "Controller Design",
                "description": "Comma-separated desired closed-loop poles. Complex poles need conjugate pairs.",
                "visible_when": {"design_mode": "pole_placement"},
            },
            {
                "type": "expression", "name": "q_diag", "label": "Q Diagonal (state cost)",
                "default": "1, 1, 1, 1",
                "group": "Controller Design",
                "description": "Diagonal entries of Q matrix (one per state). Higher values penalize that state deviation more.",
                "visible_when": {"design_mode": ["lqr", "lqg"]},
            },
            {
                "type": "expression", "name": "r_diag", "label": "R Diagonal (input cost)",
                "default": "1, 1",
                "group": "Controller Design",
                "description": "Diagonal entries of R matrix (one per input). Higher values penalize control effort more.",
                "visible_when": {"design_mode": ["lqr", "lqg"]},
            },
            # ── Estimator (LQG) ──
            {
                "type": "expression", "name": "qw_diag", "label": "Qw Diagonal (process noise)",
                "default": "0.1, 0.1, 0.1, 0.1",
                "group": "Estimator (LQG)",
                "description": "Process noise covariance diagonal. Higher = less trust in model.",
                "visible_when": {"design_mode": "lqg"},
            },
            {
                "type": "expression", "name": "rv_diag", "label": "Rv Diagonal (sensor noise)",
                "default": "1, 1",
                "group": "Estimator (LQG)",
                "description": "Measurement noise covariance diagonal. Higher = less trust in sensors.",
                "visible_when": {"design_mode": "lqg"},
            },
            # ── Compute button ──
            {
                "type": "button", "name": "compute_controller", "label": "Compute Controller",
                "group": "Controller Design",
                "visible_when": {"design_mode": ["pole_placement", "lqr", "lqg"]},
            },
            # ── Simulation settings ──
            {
                "type": "slider", "name": "time_span", "label": "Time Span",
                "min": 1, "max": 50, "step": 1, "default": 10, "unit": "s",
                "group": "Simulation",
            },
        ],
        "default_params": {
            "preset": "aircraft_lateral",
            "matrix_a": "-0.322, 0.064, 0.0364, -0.9917; 0, -0.465, 0.0121, 0; -0.015, -0.624, -0.275, 0; 0, 0.018, 0.318, 0",
            "matrix_b": "0, 0.0064; -0.161, 0.0028; 0, -0.264; 0, 0",
            "matrix_c": "1, 0, 0, 0; 0, 0, 0, 1",
            "matrix_d": "0, 0; 0, 0",
            "design_mode": "analysis",
            "desired_poles": "-1, -2, -3+1j, -3-1j",
            "q_diag": "1, 1, 1, 1",
            "r_diag": "1, 1",
            "qw_diag": "0.1, 0.1, 0.1, 0.1",
            "rv_diag": "1, 1",
            "time_span": 10,
        },
        "plots": [
            {"id": "step_response_grid", "title": "MIMO Step Response", "description": "Step response matrix \u2014 each subplot shows one output's response to one input's unit step"},
            {"id": "impulse_response_grid", "title": "MIMO Impulse Response", "description": "Impulse response matrix \u2014 same grid layout as step response"},
            {"id": "eigenvalue_plot", "title": "Eigenvalue Map", "description": "Open-loop (\u00d7) and closed-loop (\u25cf) eigenvalues in the s-plane"},
        ],
    },

    # =========================================================================
    # INVERTED PENDULUM 3D — Physics Lab with Swappable Controllers
    # =========================================================================
    {
        "id": "inverted_pendulum_3d",
        "name": "Inverted Pendulum 3D",
        "description": (
            "3D visualization of a cart-pendulum system with swappable controllers. "
            "Watch the physics unfold in real-time Three.js 3D as you switch between "
            "No Control, PID, LQR, Pole Placement, and LQG. Full nonlinear dynamics "
            "with RK45 integration, analysis plots, and controller design parameters."
        ),
        "category": "Control Systems",
        "thumbnail": "\U0001f3ae",
        "tags": [
            "3D", "inverted pendulum", "cart-pole", "PID", "LQR",
            "pole placement", "LQG", "Kalman filter", "nonlinear",
            "state feedback", "physics", "Three.js", "animation",
        ],
        "has_simulator": True,
        "controls": [
            # Plant
            {"type": "slider", "name": "cart_mass", "label": "Cart Mass M",
             "min": 0.5, "max": 5.0, "step": 0.1, "default": 1.0, "unit": "kg",
             "group": "Plant"},
            {"type": "slider", "name": "pend_mass", "label": "Pendulum Mass m",
             "min": 0.05, "max": 1.0, "step": 0.05, "default": 0.2, "unit": "kg",
             "group": "Plant"},
            {"type": "slider", "name": "pend_length", "label": "Pendulum Length l",
             "min": 0.2, "max": 1.5, "step": 0.1, "default": 0.5, "unit": "m",
             "group": "Plant"},
            {"type": "slider", "name": "initial_angle", "label": "Initial Angle from Upright",
             "min": -30, "max": 30, "step": 1, "default": 10, "unit": "deg",
             "group": "Plant"},
            # Controller selection
            {"type": "select", "name": "controller", "label": "Controller",
             "options": [
                 {"value": "none", "label": "No Control"},
                 {"value": "pid", "label": "PID"},
                 {"value": "zn_closed", "label": "Auto-Tune (Fast)"},
                 {"value": "itae_optimal", "label": "Auto-Tune (ITAE)"},
                 {"value": "lqr", "label": "LQR (Optimal)"},
                 {"value": "pole_placement", "label": "Pole Placement"},
                 {"value": "lqg", "label": "LQG (Observer)"},
             ],
             "default": "lqr", "group": "Controller"},
            # PID
            {"type": "slider", "name": "pid_Kp", "label": "Kp", "min": 0, "max": 200,
             "step": 1, "default": 100, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid_Ki", "label": "Ki", "min": 0, "max": 50,
             "step": 0.5, "default": 10, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid_Kd", "label": "Kd", "min": 0, "max": 50,
             "step": 0.5, "default": 20, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            # LQR
            {"type": "slider", "name": "lqr_q_x", "label": "Q₁₁ (cart pos weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_q_theta", "label": "Q₃₃ (angle weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_r", "label": "R (effort cost)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 0.1, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            # Pole Placement
            {"type": "slider", "name": "pp_real", "label": "Dominant pole real part",
             "min": -10, "max": -0.5, "step": 0.1, "default": -3.0, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            {"type": "slider", "name": "pp_spread", "label": "Pole spread factor",
             "min": 1.0, "max": 3.0, "step": 0.1, "default": 1.5, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            # LQG
            {"type": "slider", "name": "lqg_q_x", "label": "Q₁₁ (cart pos weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 1.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_q_theta", "label": "Q₃₃ (angle weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_r", "label": "R (effort cost)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 0.1, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_process_noise", "label": "Kalman Q (process σ²)", "description": "Kalman-filter design weight: the process-noise variance the observer assumes. No noise is added to the simulated plant.",
             "min": 0.001, "max": 1.0, "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_sensor_noise", "label": "Kalman R (sensor σ²)", "description": "Kalman-filter design weight: the sensor-noise variance the observer assumes. No noise is added to the simulated measurements.",
             "min": 0.001, "max": 1.0, "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
        ],
        "default_params": {
            "cart_mass": 1.0, "pend_mass": 0.2, "pend_length": 0.5,
            "initial_angle": 10, "controller": "lqr",
            "pid_Kp": 100, "pid_Ki": 10, "pid_Kd": 20,
            "lqr_q_x": 1.0, "lqr_q_theta": 10.0, "lqr_r": 0.1,
            "pp_real": -3.0, "pp_spread": 1.5,
            "lqg_q_x": 1.0, "lqg_q_theta": 10.0, "lqg_r": 0.1,
            "lqg_process_noise": 0.01, "lqg_sensor_noise": 0.01,
        },
        "plots": [
            {"id": "angle", "title": "Pendulum Angle", "description": "Deviation from upright position over time"},
            {"id": "cart_pos", "title": "Cart Position", "description": "Cart horizontal displacement"},
            {"id": "control", "title": "Control Force", "description": "Applied force from controller"},
            {"id": "phase", "title": "Phase Portrait", "description": "θ vs θ̇ trajectory in state space"},
            {"id": "poles", "title": "Pole Map", "description": "Open-loop and closed-loop pole locations"},
        ],
    },

    # =========================================================================
    # BALL & BEAM 3D — Physics Lab with Swappable Controllers
    # =========================================================================
    {
        "id": "ball_beam_3d",
        "name": "Ball & Beam 3D",
        "description": (
            "3D visualization of a ball rolling on a tilting beam with swappable controllers. "
            "Watch the physics unfold in real-time Three.js 3D as you switch between "
            "No Control, PID, LQR, Pole Placement, and LQG. Full nonlinear dynamics "
            "with RK45 integration, analysis plots, and controller design parameters."
        ),
        "category": "Control Systems",
        "thumbnail": "\U0001f3b1",
        "tags": [
            "3D", "ball and beam", "balancing", "PID", "LQR",
            "pole placement", "LQG", "Kalman filter", "nonlinear",
            "state feedback", "physics", "Three.js", "animation",
        ],
        "has_simulator": True,
        "controls": [
            # Plant
            {"type": "slider", "name": "beam_length", "label": "Beam Length",
             "min": 0.5, "max": 2.0, "step": 0.1, "default": 1.0, "unit": "m",
             "group": "Plant"},
            {"type": "slider", "name": "ball_mass", "label": "Ball Mass m",
             "min": 0.05, "max": 0.5, "step": 0.01, "default": 0.1, "unit": "kg",
             "group": "Plant"},
            {"type": "slider", "name": "ball_radius", "label": "Ball Radius",
             "min": 0.01, "max": 0.05, "step": 0.005, "default": 0.015, "unit": "m",
             "group": "Plant"},
            {"type": "slider", "name": "initial_ball_pos", "label": "Initial Ball Position",
             "min": -0.4, "max": 0.4, "step": 0.01, "default": 0.2, "unit": "m",
             "group": "Plant"},
            # Controller selection
            {"type": "select", "name": "controller", "label": "Controller",
             "options": [
                 {"value": "none", "label": "No Control"},
                 {"value": "pid", "label": "PID"},
                 {"value": "zn_closed", "label": "Auto-Tune (Fast)"},
                 {"value": "itae_optimal", "label": "Auto-Tune (ITAE)"},
                 {"value": "lqr", "label": "LQR (Optimal)"},
                 {"value": "pole_placement", "label": "Pole Placement"},
                 {"value": "lqg", "label": "LQG (Observer)"},
             ],
             "default": "lqr", "group": "Controller"},
            # PID
            {"type": "slider", "name": "pid_Kp", "label": "Kp", "min": 0, "max": 50,
             "step": 0.5, "default": 15, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid_Ki", "label": "Ki", "min": 0, "max": 20,
             "step": 0.5, "default": 2, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid_Kd", "label": "Kd", "min": 0, "max": 20,
             "step": 0.5, "default": 8, "group": "PID Gains",
             "visible_when": {"controller": "pid"}},
            # LQR
            {"type": "slider", "name": "lqr_q_r", "label": "Q\u2081\u2081 (ball pos weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_q_alpha", "label": "Q\u2083\u2083 (beam angle weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_r", "label": "R (effort cost)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 0.1, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            # Pole Placement
            {"type": "slider", "name": "pp_real", "label": "Dominant pole real part",
             "min": -10, "max": -0.5, "step": 0.1, "default": -2.0, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            {"type": "slider", "name": "pp_spread", "label": "Pole spread factor",
             "min": 1.0, "max": 3.0, "step": 0.1, "default": 1.5, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            # LQG
            {"type": "slider", "name": "lqg_q_r", "label": "Q\u2081\u2081 (ball pos weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_q_alpha", "label": "Q\u2083\u2083 (beam angle weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 1.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_r", "label": "R (effort cost)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 0.1, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_process_noise", "label": "Kalman Q (process \u03c3\u00b2)", "description": "Kalman-filter design weight: the process-noise variance the observer assumes. No noise is added to the simulated plant.",
             "min": 0.001, "max": 1.0, "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_sensor_noise", "label": "Kalman R (sensor \u03c3\u00b2)", "description": "Kalman-filter design weight: the sensor-noise variance the observer assumes. No noise is added to the simulated measurements.",
             "min": 0.001, "max": 1.0, "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
        ],
        "default_params": {
            "beam_length": 1.0, "ball_mass": 0.1, "ball_radius": 0.015,
            "initial_ball_pos": 0.2, "controller": "lqr",
            "pid_Kp": 15, "pid_Ki": 2, "pid_Kd": 8,
            "lqr_q_r": 10.0, "lqr_q_alpha": 1.0, "lqr_r": 0.1,
            "pp_real": -2.0, "pp_spread": 1.5,
            "lqg_q_r": 10.0, "lqg_q_alpha": 1.0, "lqg_r": 0.1,
            "lqg_process_noise": 0.01, "lqg_sensor_noise": 0.01,
        },
        "plots": [
            {"id": "ball_pos", "title": "Ball Position", "description": "Ball displacement along beam over time"},
            {"id": "beam_angle", "title": "Beam Angle", "description": "Beam tilt angle over time"},
            {"id": "control", "title": "Control Torque", "description": "Applied torque from controller"},
            {"id": "phase", "title": "Phase Portrait", "description": "r vs r-dot trajectory in state space"},
            {"id": "poles", "title": "Pole Map", "description": "Open-loop and closed-loop pole locations"},
        ],
    },

    # =========================================================================
    # COUPLED TANKS 3D — MIMO Physics Lab with Swappable Controllers
    # =========================================================================
    {
        "id": "coupled_tanks_3d",
        "name": "Coupled Tanks 3D",
        "description": (
            "3D visualization of a coupled-tank MIMO system with swappable controllers. "
            "Two tanks connected by a pipe \u2014 Tank 1 drains into Tank 2. Watch water levels "
            "animate in real-time Three.js 3D as you switch between No Control, Dual PID, "
            "LQR, Pole Placement, and LQG. Full nonlinear dynamics with RK45 integration."
        ),
        "category": "Control Systems",
        "thumbnail": "\U0001f4a7",
        "tags": [
            "3D", "coupled tanks", "MIMO", "dual PID", "LQR",
            "pole placement", "LQG", "Kalman filter", "nonlinear",
            "state feedback", "physics", "Three.js", "animation",
            "water level", "process control",
        ],
        "has_simulator": True,
        "controls": [
            # Plant
            {"type": "slider", "name": "tank_area", "label": "Tank Cross-Section A",
             "min": 0.5, "max": 2.0, "step": 0.1, "default": 1.0, "unit": "m\u00b2",
             "group": "Plant"},
            {"type": "slider", "name": "orifice_area", "label": "Orifice Area a",
             "min": 0.1, "max": 0.5, "step": 0.01, "default": 0.2, "unit": "m\u00b2",
             "group": "Plant"},
            {"type": "slider", "name": "initial_h1", "label": "Initial h\u2081",
             "min": 0.2, "max": 2.0, "step": 0.05, "default": 0.5, "unit": "m",
             "group": "Plant"},
            {"type": "slider", "name": "initial_h2", "label": "Initial h\u2082",
             "min": 0.1, "max": 2.0, "step": 0.05, "default": 0.3, "unit": "m",
             "group": "Plant"},
            {"type": "slider", "name": "pump_capacity", "label": "Pump Capacity (U_MAX)",
             "min": 0.5, "max": 10.0, "step": 0.1, "default": 5.0, "unit": "m\u00b3/s",
             "group": "Plant"},
            {"type": "slider", "name": "disturbance", "label": "Tank 1 Leak Rate",
             "min": 0.0, "max": 2.0, "step": 0.01, "default": 0.0, "unit": "m\u00b3/s",
             "group": "Plant"},
            # Setpoints
            {"type": "slider", "name": "h1_ref", "label": "h\u2081 Reference",
             "min": 0.2, "max": 2.5, "step": 0.05, "default": 0.5, "unit": "m",
             "group": "Setpoints"},
            {"type": "slider", "name": "h2_ref", "label": "h\u2082 Reference",
             "min": 0.2, "max": 2.5, "step": 0.05, "default": 1.0, "unit": "m",
             "group": "Setpoints"},
            # Controller selection
            {"type": "select", "name": "controller", "label": "Controller",
             "options": [
                 {"value": "none", "label": "No Control"},
                 {"value": "pid", "label": "Dual PID"},
                 {"value": "lqr", "label": "LQR (Optimal)"},
                 {"value": "pole_placement", "label": "Pole Placement"},
                 {"value": "lqg", "label": "LQG (Observer)"},
             ],
             "default": "lqr", "group": "Controller"},
            # PID Loop 1
            {"type": "slider", "name": "pid1_Kp", "label": "PID\u2081 Kp", "min": 0, "max": 20,
             "step": 0.1, "default": 5.0, "group": "PID Gains (h\u2081\u2192q\u2081)",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid1_Ki", "label": "PID\u2081 Ki", "min": 0, "max": 10,
             "step": 0.1, "default": 2.0, "group": "PID Gains (h\u2081\u2192q\u2081)",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid1_Kd", "label": "PID\u2081 Kd", "min": 0, "max": 10,
             "step": 0.1, "default": 1.0, "group": "PID Gains (h\u2081\u2192q\u2081)",
             "visible_when": {"controller": "pid"}},
            # PID Loop 2
            {"type": "slider", "name": "pid2_Kp", "label": "PID\u2082 Kp", "min": 0, "max": 20,
             "step": 0.1, "default": 5.0, "group": "PID Gains (h\u2082\u2192q\u2082)",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid2_Ki", "label": "PID\u2082 Ki", "min": 0, "max": 10,
             "step": 0.1, "default": 2.0, "group": "PID Gains (h\u2082\u2192q\u2082)",
             "visible_when": {"controller": "pid"}},
            {"type": "slider", "name": "pid2_Kd", "label": "PID\u2082 Kd", "min": 0, "max": 10,
             "step": 0.1, "default": 1.0, "group": "PID Gains (h\u2082\u2192q\u2082)",
             "visible_when": {"controller": "pid"}},
            # LQR
            {"type": "slider", "name": "lqr_q_h1", "label": "Q\u2081\u2081 (h\u2081 weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_q_h2", "label": "Q\u2082\u2082 (h\u2082 weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_r1", "label": "R\u2081\u2081 (q\u2081 effort)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            {"type": "slider", "name": "lqr_r2", "label": "R\u2082\u2082 (q\u2082 effort)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 1.0, "group": "LQR Weights",
             "visible_when": {"controller": "lqr"}},
            # Pole Placement
            {"type": "slider", "name": "pp_real", "label": "Dominant pole real part",
             "min": -5, "max": -0.2, "step": 0.1, "default": -1.5, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            {"type": "slider", "name": "pp_spread", "label": "Pole spread factor",
             "min": 1.0, "max": 3.0, "step": 0.1, "default": 1.5, "group": "Pole Placement",
             "visible_when": {"controller": "pole_placement"}},
            # LQG
            {"type": "slider", "name": "lqg_q_h1", "label": "Q\u2081\u2081 (h\u2081 weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_q_h2", "label": "Q\u2082\u2082 (h\u2082 weight)",
             "min": 0.1, "max": 100, "step": 0.1, "default": 10.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_r1", "label": "R\u2081\u2081 (q\u2081 effort)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 1.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_r2", "label": "R\u2082\u2082 (q\u2082 effort)",
             "min": 0.01, "max": 10, "step": 0.01, "default": 1.0, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_process_noise", "label": "Kalman Q (process \u03c3\u00b2)", "description": "Kalman-filter design weight: the process-noise variance the observer assumes. No noise is added to the simulated plant.",
             "min": 0.001, "max": 1.0, "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
            {"type": "slider", "name": "lqg_sensor_noise", "label": "Kalman R (sensor \u03c3\u00b2)", "description": "Kalman-filter design weight: the sensor-noise variance the observer assumes. No noise is added to the simulated measurements.",
             "min": 0.001, "max": 1.0, "step": 0.001, "default": 0.01, "group": "LQG Design",
             "visible_when": {"controller": "lqg"}},
        ],
        "default_params": {
            "tank_area": 1.0, "orifice_area": 0.2,
            "pump_capacity": 5.0, "disturbance": 0.0,
            "h1_ref": 0.5, "h2_ref": 1.0,
            "initial_h1": 0.5, "initial_h2": 0.3, "controller": "lqr",
            "pid1_Kp": 5.0, "pid1_Ki": 2.0, "pid1_Kd": 1.0,
            "pid2_Kp": 5.0, "pid2_Ki": 2.0, "pid2_Kd": 1.0,
            "lqr_q_h1": 10.0, "lqr_q_h2": 10.0, "lqr_r1": 1.0, "lqr_r2": 1.0,
            "pp_real": -1.5, "pp_spread": 1.5,
            "lqg_q_h1": 10.0, "lqg_q_h2": 10.0, "lqg_r1": 1.0, "lqg_r2": 1.0,
            "lqg_process_noise": 0.01, "lqg_sensor_noise": 0.01,
        },
        "plots": [
            {"id": "levels", "title": "Tank Water Levels", "description": "h1 and h2 water levels over time with reference lines"},
            {"id": "control", "title": "Pump Flow Rates", "description": "Control inputs q1 and q2 from each pump"},
            {"id": "phase", "title": "Phase Portrait", "description": "h1 vs h2 trajectory in state space"},
            {"id": "poles", "title": "Pole Map", "description": "Open-loop and closed-loop pole locations"},
        ],
    },
]


def get_all_simulations():
    """Return all simulations with category and section info."""
    result = []
    for sim in SIMULATION_CATALOG:
        sim_copy = sim.copy()
        sim_copy["category_info"] = CATEGORIES.get(sim["category"], {})
        section_key, section_order = SECTION_MAP.get(sim["id"], ("signals", 99))
        sim_copy["section"] = section_key
        sim_copy["section_order"] = section_order
        sim_copy["section_info"] = SECTIONS.get(section_key, {})
        result.append(sim_copy)
    return result


def get_sections():
    """Return all sections with metadata."""
    return SECTIONS


def get_simulation_by_id(sim_id: str):
    """Return a single simulation by ID."""
    for sim in SIMULATION_CATALOG:
        if sim["id"] == sim_id:
            sim_copy = sim.copy()
            sim_copy["category_info"] = CATEGORIES.get(sim["category"], {})
            return sim_copy
    return None


def get_categories():
    """Return all categories with their metadata."""
    return CATEGORIES


def get_simulations_by_category(category: str):
    """Return simulations filtered by category."""
    result = []
    for sim in SIMULATION_CATALOG:
        if sim["category"] == category:
            sim_copy = sim.copy()
            sim_copy["category_info"] = CATEGORIES.get(sim["category"], {})
            result.append(sim_copy)
    return result


def get_simulation_controls(sim_id: str):
    """Return controls for a specific simulation."""
    sim = get_simulation_by_id(sim_id)
    if sim:
        return sim.get("controls", [])
    return []


def get_simulation_defaults(sim_id: str):
    """Return default parameters for a specific simulation."""
    sim = get_simulation_by_id(sim_id)
    if sim:
        return sim.get("default_params", {})
    return {}
