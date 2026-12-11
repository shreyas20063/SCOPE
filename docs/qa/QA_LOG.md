# SCOPE QA log: browser pass + textbook reskin (branch `qa-reskin`)

Resume point for any session picking this up: read **Method** and **Conventions**,
then continue with the first sim whose status is `not started` / `in progress`.

## Scope and setup

- Branch `qa-reskin` = `textbook` (BUG-087..099) + `main` merged (CT/DT pole
  conversion, initial conditions). Merge conflicts in `ct_dt_poles`,
  `dt_ct_comparator`, `dt_difference_equation`, `ode_laplace_solver` were
  resolved by taking main's version whole (Shreyas's call, 2026-12-10).
- The catalog has **57** simulations (`backend/simulations/catalog.py`,
  `SIMULATOR_REGISTRY` agrees). The "69" figure came from counting every
  `"id": "..."` line, which also matches plot/option ids.
- Bug numbers continue at **BUG-168** (BUG-100..167 are already used in
  `.claude/bugs.md` by main's CT/DT and ODE work). Shreyas's call.
- Backend suite on the merged branch: 1059 passed (2 SPA-fallback tests need a
  built `frontend/dist`; they pass once it exists).
- MATLAB benchmark baseline (before any QA fix): 25 benchmarks, **99/99 metrics
  pass** (`docs/qa/benchmarks/*.baseline.json`).

## Method

- Servers from `.claude/launch.json` (uvicorn :8000, vite :3001); the app is
  driven through the built-in browser: real clicks, drags, typing, select
  changes. The backend API is never the test method.
- Per sim: every slider at min / mid / max, every select option, every checkbox
  and button (reset, presets, play/pause, step), expression inputs with valid
  and invalid input, edge values (0, negative, very large, empty). Check plots
  update and match the control, spot-check the maths by hand, no console errors,
  no failed requests, no NaN / blank plots / stuck spinners. Layout at desktop
  width and at 375 px. Hub flows where the sim produces/consumes.
- Screenshots: `docs/qa/screens/` (`before/` = pre-reskin, `after/` = end of QA — same headless-Chrome capture, 1440×1000, 12 s virtual time; `<sim_id>-*.png` for bugs).

## Conventions

- Severity order: **wrong maths > crash/blank > broken control > visual**.
- One commit per bug: `fix(<sim_id>): ... (BUG-1xx)`; re-verified in the
  browser with the same steps after the fix.
- Fix changes numerical output -> run `validation/run_scope_benchmarks.py` before
  and after and record the result here.
- Design decisions / large refactors -> "Needs decision" list, move on.

## Status

| # | sim | name | category | status | bugs | notes |
|---|-----|------|----------|--------|------|-------|
| 1 | `rc_lowpass_filter` | RC Lowpass Filter | Circuits | fixed | BUG-168 | fc, f/fc, tanh ripple checked by hand; mobile ok |
| 2 | `aliasing_quantization` | Aliasing & Quantization | Signal Processing | fixed | BUG-169, BUG-170, BUG-171 | SNR 6.0 dB/bit, dither 3 dB, image MSE = Δ²/12 / Δ²/6 checked; playback ok; image tab ~5 s per update |
| 3 | `amplifier_topologies` | Amplifier Topologies | Circuits | pass |  | G=KF0/(1+βKF0), dead-zone fraction (2/π)asin(Vt/KA), compensated dead zone checked; shared info-card restyle |
| 4 | `convolution_simulator` | Convolution Simulator | Signal Processing | fixed | BUG-172, BUG-173, BUG-174 | y(t₀) hand-checked on all 5 CT presets + [1,2,1]*[1,1]; ~0.1–0.5 % quadrature error (not filed); invalid/empty expressions handled; mobile ok |
| 5 | `ct_dt_poles` | CT/DT Poles Conversion | Transforms | pass |  | FE/BE/Tustin/ZOH poles, s_eq = ln z/T (incl. ln(−2)/3), marginal/unstable ratings, 3 scenarios checked; mobile ok |
| 6 | `dc_motor` | DC Motor Feedback Control | Control Systems | fixed | BUG-175, BUG-176 | H(s), poles, 1/β, 4.32 % overshoot (ζ=0.707) checked; Hub push/panel ok; mobile ok |
| 7 | `feedback_system_analysis` | Feedback System Analysis | Circuits | fixed | BUG-177, BUG-178 | CL gain/BW/rise time hand-checked at default and two corners; mobile ok |
| 8 | `fourier_phase_vs_magnitude` | Fourier Analysis: Phase Vs Magnitude | Transforms | fixed | BUG-179, BUG-180, BUG-181, BUG-310 | Parseval symmetry of hybrid correlations verified (0.5991 = 0.5991 is correct); audio round trip SNR 100 dB; 3 inner tabs ok; mobile ok; 1 needs decision |
| 9 | `fourier_series` | Fourier Series | Transforms | pass |  | a_k = 4/(πk) and 8/(π²k²) checked; Gibbs peak 1.1798 = (2/π)Si(π); extremes ok; component gradient re-themed; mobile ok |
| 10 | `furuta_pendulum` | Furuta Pendulum | Control Systems | fixed | BUG-182, BUG-183, BUG-184, BUG-309 | All 7 controllers; every slider at min/max (no NaN; trends: R↑ → peak torque 5.00→2.29 Nm; sensor noise↑ → slower observer Ts 0.58→0.66 s); playback pause/scrub/rewind/speed; 3D on a paper ground; mobile scrollWidth = viewport at 320/375/768 (sims 1–10 + home re-checked) |
| 11 | `lens_optics` | Lens Optics | Optics | fixed | BUG-185, BUG-186, BUG-187, BUG-188, BUG-189, BUG-190 | f/#, NA, Airy radius 1.22λN, Rayleigh 1.22λ/D checked; MTF = circular-aperture theory to 3 dp, cutoff 1/(λN); Strehl, FWHM, EE50/EE80 exact from the OTF (closed-form Airy + brute-force oracles); all 4 patterns, every slider min/max, atmosphere on/off: no NaN; 3 viewer tabs legible (contrast linter 0); scrollWidth = viewport at 320/375/768 on all tabs |
| 12 | `modulation_techniques` | Modulation Techniques | Signal Processing | fixed | BUG-191, BUG-192, BUG-193 | All 3 modes, every select option, sliders at min/max: no NaN. Recovered-vs-message correlation 0.997-1.000 wherever the band is physically separable (incl. 20-25 kHz carriers and 5 x 30 kHz FDM, now oversampled); distortion only where physics says so: envelope at DC 0 (over-modulation), DSB at 1 kHz (fc < W), FDM spacing 5 kHz (< 2W), PM kp 10 (deviation > carrier). Carson BW 2(Δf+W). Contrast linter 0; audio players carry WAV data; scrollWidth = viewport at 320/375/768 |
| 13 | `second_order_system` | Second-Order System Response | Control Systems | fixed | BUG-194, BUG-195, BUG-196 | Poles vs np.roots at every branch; ζ = 1/(2Q); ω_r, M_r textbook; phase = theory to 0.01° (−90° at ω₀); −3 dB bandwidth by root-finding; Q slider 0/35/50/100 and ω₀ 1/10/100: no NaN; Push to Hub exports 100/(s²+10s+100), poles −5 ± 8.66j, stable; contrast linter 0; scrollWidth = viewport at 320/375/768. Benchmarks CS01/CS02/CS01b unchanged (0 of 12,568 values) |
| 14 | `block_diagram_builder` | Block Diagram Builder | Control Systems | fixed | BUG-197, BUG-198, BUG-199, BUG-200, BUG-201 | All 8 presets give the textbook TFs (accumulator z/(z-1) marginal; 2nd-order DT poles 0.9/0.7; CT 1/(s+2); MIMO entries). Parse TF: factored/z^-1/A forms correct; malformed, improper, non-causal rejected with messages. Add block, undo/redo (incl. across CT/DT switch), clear, SFG/Diagram, zoom, gain edit (valid; invalid reverts), exports (SVG/PNG inspected, not saved), Export to Signal Scope writes sfs_diagram. Contrast linter 0; scrollWidth = viewport at 320/375/768 |
| 15 | `signal_operations` | Signal Operations Explorer | Signal Processing | fixed | BUG-202 | All 10 base signals, every slider min/max, reverse, DC, even/odd: no NaN, every control changes output. 7 presets: plotted g(t) = A·f(a(±t − t₀)) + DC to ≤ 5e-4 (interpolation); formula text matches. Energy of 1 Hz sine over 10 s = 5. Contrast 0 after fix; scrollWidth = viewport at 320/375/768 |
| 16 | `feedback_convergence` | Feedback & Convergence Explorer | Signal Processing | fixed | BUG-203 | All presets and p0/N/envelope/boundary controls: no NaN; y[n] = p0^n; S[n] closed form after fix; convergent badge Σ → 1/(1−p0). Diagram animation (◀ ▶ ▶▏ ↺) and panel playback (‹Step / Step›, Reset) drive the same counter. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 17 | `sampling_reconstruction` | Sampling & Reconstruction | Signal Processing | fixed | BUG-204 | All 6 presets, sliders min/max, all 5 checkboxes: no NaN. ZOH / linear / sinc reconstruction formulas; spectral copies at k·fs; strict Nyquist with critical state after fix. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 18 | `mass_spring_system` | Spring Mass Damper System | Control Systems | fixed | BUG-205, BUG-206 | ω_n = √(k/m), ζ = b/(2√(km)); passive step/impulse = scipy TF responses after fix; energy conserved after the input; all inputs, every slider incl. input frequency and all controller gains (PID/LQR/pole placement/LQG) at min/max: no NaN; 2D/3D toggle; contrast 0; scrollWidth = viewport at 320/375/768 |
| 19 | `dt_difference_equation` | DT Difference Equation Solver | Signal Processing | fixed | BUG-207 | y[n] = scipy lfilter to 9e-16 for 4 equations × 3 inputs × y[−1] ∈ {0, 2, −1.5}; zero-input 2·0.9^(n+1) and zero-state 1−0.9^(n+1) exact, sum = total; all selects, y[−1] slider ±5, decomposition toggle: no NaN; viewer Reset/Restart/Back/Next/Play and panel ‹Step/Step›/Rewind; contrast 0; scrollWidth = viewport at 320/375/768 |
| 20 | `polynomial_multiplication` | Polynomial Multiplication | Signal Processing | pass |  | Poles a, b ±0.95, terms 3/10, both view modes: no NaN. Anti-diagonal sums = np.convolve; closed form (a^(n+1)−b^(n+1))/(a−b) and (n+1)aⁿ at a = b checked; truncation for n ≥ N shown against the exact curve. Diagonal animation fwd/back/reset fills cₙ per diagonal. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 21 | `operator_algebra` | Operator Algebra Visualizer | Signal Processing | fixed | BUG-208, BUG-209 | All 8 presets; products/powers/polynomials expand correctly (h[n] = coefficients); unknown names, division, unbalanced parentheses, negative/fractional/too-large exponents rejected with messages; IR length 5/40: no NaN. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 22 | `pole_behavior` | Pole Behavior Explorer | Signal Processing | pass |  | y[n] = p0ⁿ incl. 0⁰ = 1; p0 ±2, N 10/50 (2^49 shown, auto-ranged), envelope; stability labels (|p0| < 1 stable, = 1 marginal, > 1 unstable). Quiz: number-line guess marks actual vs guess, Next Question loads a new pole. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 23 | `cyclic_path_detector` | Cyclic Path Detector | Signal Processing | fixed | BUG-210, BUG-211, BUG-212 | All 7 presets: h[n] and operator labels checked against H(R) solved from each drawn graph; cycle counts 0/1/0/1/0/1/2 match the DFS; highlight toggle colours/uncolours the loops; IR steps 5/30. Quiz: 6 questions answered, feedback + New Question work, cycles hidden until answered. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 24 | `cascade_parallel` | Cascade & Parallel Decomposition | Signal Processing | fixed | BUG-213, BUG-214, BUG-215 | a1 ±2, a2 ±1: no NaN; real distinct / complex / repeated (±p) / unstable / p2 = 0 cases. Direct, cascade, parallel h[n] and mode sums agree; every displayed step equation evaluated against H(z) by test. Stepper: Next Step/Reset (card) and Decompose/Reset Steps (panel) drive the same step 0–4. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 25 | `fundamental_modes` | Fundamental Modes Superposition | Signal Processing | fixed | BUG-216 | Order 2/3/4, poles ±1.5, weights ±5, samples 5/50: no NaN. Half-life ln 0.5/ln|p| checked (6.58, 1.94); p = 0 → 0, |p| = 1 Marginal, |p| > 1 Unstable, p < 0 alternating. Reconstruct: Reveal Answer → entering it gives RMS 0.0000 EXCELLENT; New Challenge hides the answer; difficulty hard → order 4. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 26 | `dt_ct_comparator` | DT ↔ CT Comparator | Signal Processing | pass |  | p ±2, samples 5/30, duration 1/8, envelope: no NaN. Values vs hand: e⁴ = 54.6, e⁶ = 403.4, 1.5¹⁹ = 2217, 2¹⁹ = 5.24e5. Boundaries: p = 0 DT stable (δ[n]) / CT marginal; p = ±1 DT marginal. Quiz hides badges and growth notes before answering; 4 answers marked Correct via the key, Next Question works. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 27 | `impulse_construction` | Unit Impulse Construction | Signal Processing | pass |  | ε 0.01/1, all three views, ideal-limit toggle: no NaN. Height 1/(2ε) (50 at ε = 0.01); running integral → 1; analytic pulse⊗e^{pt} formula re-derived by hand (both pieces match); peak 0.987 vs analytic 0.990 (grid). Contrast view ∫w = 0 vs u(t). Contrast 0 in every view; scrollWidth = viewport at 320/375/768 |
| 28 | `ct_impulse_response` | CT Impulse Response Builder | Signal Processing | fixed | BUG-217, BUG-218, BUG-219 | p ±5, max terms 1/20, both toggles (with terms built): no NaN. Terms via (pt)ᵏ/k! recurrence; p = 2 with 20 terms max err 9.0e-6; p = −2 with 10 terms err ≈ 99 is genuine (e⁻⁸ from 10 Taylor terms). Add/Remove/Reset (viewer, terms only) and panel Add/Remove/Reset Terms agree; 11th add blocked at max. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 29 | `complex_poles_modes` | Complex Poles & Sinusoidal Modes | Control Systems | fixed | BUG-220, BUG-221, BUG-222 | K 1/100, M 0.1/5, b 0/10, Taylor 1/15, window 1/20: no NaN. Undamped/underdamped/critical (K 25, b 10, ζ = 1)/overdamped (−1.127, −8.873) poles and h(t) forms checked vs Ogata; ω_d = √75 = 8.66, 1/(Mω_d) = 0.1155. Taylor curve = Maclaurin partial sum (test). 3D helix renders (scatter3d/WebGL); Push to Hub → Hub Synced. Contrast 0; scrollWidth = viewport at 320/375/768 after the hub push |
| 30 | `z_transform_properties` | Z-Transform Properties Lab | Transforms | fixed | BUG-223, BUG-224, BUG-225 | All 6 signals × both slots, a ±0.95, 4 properties, α/β ±3, samples 10/40: no NaN. Library transforms and pole/zero sets checked against independent rational forms (test); result ROCs (max radius; delay note). Convolution animation [1,2,1]∗[1,2,1] = 1,4,6,…; Step/Back/Reset; 39 = 2N−1 steps. Result pole-zero set is dead code → needs decision. Contrast 0 in all 4 views; scrollWidth = viewport at 320/375/768 |
| 31 | `z_transform_roc` | Z Transform & ROC Explorer | Transforms | fixed | BUG-226, BUG-227, BUG-228, BUG-229, BUG-230, BUG-231 | All 6 families, ROC choices, pole ±1.5, samples 10/60, convergence toggle/terms: no NaN. Inverse z-transform checked against an lfilter oracle independent of residuez (polynomial division; time reversal for anti-causal) incl. repeated poles and improper H(z); convergence target = H(e^{jπ/4}) and partial sums reach it for right- and left-sided sequences; annular ROC never contains a pole. Push to Hub present. Contrast 0 for every family; scrollWidth = viewport at 320/375/768 |
| 32 | `inverse_z_transform` | Inverse Z Transform Solver | Transforms | fixed | BUG-232, BUG-233, BUG-234, BUG-235, BUG-236, BUG-237 | All presets × causal/anti-causal/custom ROC, 3 methods, quiz, samples 10/60: no NaN. Method A vs an independent lfilter/polynomial-division oracle and vs Methods B/C; every displayed D(z), H(z) and h[n] formula evaluated numerically (tests). Step nav from viewer and panel agree; per-pole ROC toggles change h[n]; ROC shading verified with SVG isPointInFill. Quiz: residues hidden until checked; correct answers marked. Contrast 0 in all views; scrollWidth = viewport at 320/375/768 |
| 33 | `dt_system_representations` | DT System Representation Navigator | Signal Processing | fixed | BUG-238, BUG-239, BUG-240, BUG-241, BUG-242 | All 7 presets incl. custom b/a, IR samples 8/30, explore/challenge: no NaN. Displayed H(R)/H(z) evaluated against b/a, h[n] vs lfilter, DF-II text vs diagram gains/delays (tests); stability flags incl. marginal accumulator; second-order poles |p| = 0.8. Conversion arrows open their step panels; challenge Reveal/New Challenge work. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 34 | `laplace_roc` | Laplace Transform & s-Plane ROC Explorer | Transforms | fixed | BUG-243, BUG-244, BUG-245, BUG-246, BUG-247 | All 6 families, ROC choices, poles ±5, T 1/10, points 200/2000, convergence σ: no NaN. x(t) vs scipy.signal.impulse (state space; anti-causal via X(−s)) incl. repeated poles; titles evaluated against the plotted x(t); controls visible exactly where they change the system; strip/annulus never contains a pole; convergence verdicts at σ = 0 / −2 for ROC Re(s) > −1. Benchmarks 25/25, 0 of 12,568 differ. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 35 | `ivt_fvt_visualizer` | Initial & Final Value Theorem | Transforms | fixed | BUG-248, BUG-249, BUG-250 | 3 signals × failure mode × log₁₀ s −2…2: no NaN. IVT/FVT limit cards equal x(0⁺)/x(∞) where valid; FVT marked FAILS with reason for e^t and cos 3t; numerical area = analytic sX(s) to < 5e-5 across the slider range (test); outside the ROC the card/title say 'diverges'. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 36 | `laplace_properties` | Laplace Properties Lab | Transforms | fixed | BUG-251 | 6 signals × 2 slots, α 0.1/5, 7 properties, a/b ±3: no NaN. Library poles/zeros = roots of X(s); drawn result poles/zeros (freq-shift, d/dt with origin cancellation, ∫ with origin cancellation) correct; time results vs analytic: ∫e^(−t) and u∗e^(−t) ≈ 1−e^(−t) (≤ 1 % on the grid), t·e^(−t), e^(−t)cos 2t, delay, d/dt u = δ spike. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 37 | `ode_laplace_solver` | ODE Solver via Laplace Transform | Transforms | pass |  | 7 presets × 4 inputs × zero/non-zero ICs: y(t) equals an independent oracle (derivative-property IC terms + scipy.signal.impulse) to 5e-15 — kept as backend/tests/test_ode_laplace_solver_oracle.py (mutation: dropping ICs fails 28/56). Steps 0–5 nav, decomposition (y_zi, y_zs, total), classical comparison, time range, improper custom → δ(t) + e^(−t)u(t). Contrast 0; scrollWidth = viewport at 320/375/768 |
| 38 | `resonance_anatomy` | Resonance Anatomy Explorer | Control Systems | fixed | BUG-252 | K 1/100, M 0.1/5, B 0/20, window 1/20: no NaN. ω₀ = √(K/M), ω_d = √(ω₀² − σ²), ω_peak = √(ω₀² − 2σ²), ζ checked at default; regimes: undamped (now ∞ peak), ζ = 0.71 no peak, critical double pole −5, overdamped −10 ± √75. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 39 | `eigenfunction_tester` | Eigenfunction Tester Lab | Transforms | fixed | BUG-253 | All 7 systems × 9 test signals, custom s, time range, ratio/s-plane toggles, quiz: no NaN. Verdict = (s not a pole) ∧ Re(s) > max Re(p) for explore, plots and quiz key (test); pole cases flagged; H(−1) = 1/91 for the hub-pushed 1/(s²+10s+100). Quiz: answer feedback and New Question work; explanations match the verdict. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 40 | `vector_freq_response` | Vector Diagram Frequency Response | Transforms | fixed | BUG-254, BUG-255, BUG-256, BUG-257 | 5 presets + custom, K 0.1/50, ±ω 1/30, contributions toggle: no NaN. |H(jω)|/∠H vs hand (3/(s²+10s+100) at ω = −8: 0.034, +1.148 rad); phase continuous for every preset; contributions add |jω − pᵢ| / −∠(jω − pᵢ). Expression box: Apply/Enter now reach the backend; textbook forms parsed, malformed rejected with a message. Animation ⏪ ▶/⏸ ⏩ step and hold ω. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 41 | `audio_freq_response` | Filter Design Tool | Signal Processing | fixed | BUG-258, BUG-259, BUG-260, BUG-261 | 5 test signals, dB/phase toggles, K 0.1/10: no NaN. Square now band-limited (only odd harmonics, test + UI spectrum); multi-tone/chirp/noise within 8 kHz Nyquist (no oversampling needed). H(s) box via shared parser (valid forms → right poles/zeros/K; malformed rejected). s-plane: click places conjugate pole pair / real zero, click marker removes pair, Clear All. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 42 | `delay_instability` | Delay Effect: The Domino of Instability | Control Systems | fixed | BUG-262 | KT −2…−0.1, distances, steps 10/40, speeds: no NaN. Characteristic equations z^(d+1) − z^d − KT re-derived from the update law; poles/badges match |z|max at KT = −1, −0.5, −0.3, −0.1, −2 (dead-beat, marginal, crash at step 3). Animation ▶/◀/Play/Reset now work through the HTTP route. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 43 | `state_space_analyzer` | State Space Analyzer | Control Systems | fixed | BUG-263, BUG-264, BUG-265, BUG-266 | Linear TF presets × 4 canonical forms: realized H(s), eigenvalues, step and Bode vs scipy (all ≤ 1e-6 after fixes); direct SS, nonlinear (linearized) and MIMO modes compute; MIMO step grid matches scipy.signal.step; all 5 tabs render (14 KaTeX blocks, no errors). Benchmarks 25/25, 0 differ. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 44 | `signal_flow_scope` | Signal Scope | Control Systems | fixed | BUG-267 | BDB → Signal Scope round trip: Second-Order DT exported from Block Diagram Builder auto-imports on mount (edges 1.6·z⁻¹, −0.63·z⁻²) and via Import ('Imported from local export!'); impulse output 5·h[n] = 5, 8, 9.65, 10.4 and step → 5·H(1) = 166.67 match the recursion. All 9 input signals: no NaN. Probe All (6/6, 8 plots), Overlay (1 plot, 8 traces), presets load. Default x + 0.9 z⁻¹ y: RMS/mean stats checked. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 45 | `root_locus` | Root Locus Analyzer | Control Systems | fixed | BUG-209, BUG-268, BUG-269, BUG-270, BUG-271, BUG-272 | All 11 presets: stability ranges vs brute-force closed-loop roots (incl. beyond K max); third order: breakaway −0.465 (K 0.879), jω ±2 at K 20, centroid −5/3, Routh table, CL poles/ζ/ωn, GM 26.0 dB / PM 72.9° at K 1. Expression box via shared parser; Import BDB round trip from Block Diagram Builder; animation ▶/⏸/↺ (rAF shim in the hidden pane). Benchmarks 25/25 (RL01 unchanged), MATLAB comparison passes. Contrast 0; scrollWidth = viewport at 320/375/768 |
| 46 | `nyquist_bode_comparison` | Nyquist-Bode Comparison | Control Systems | fixed | BUG-273, BUG-274, BUG-275, BUG-276, BUG-277, BUG-278, BUG-279, BUG-284, BUG-313 | GM/PM/ω_gc/ω_pc vs python-control margin on 20 cases (Type 0/1/2, lead, NMP, OL-unstable, resonant, Ogata conditional) via shared core/freq_margins (PM wrapped to (−180°, 180°], ω = 0 crossing when L(0) < 0); verdict vs closed-loop roots; BW/M_r independent of window; every control live; hover sync, ▶/⏸/⏪/⏩/scrubber; contrast 0; widths 320/375/768 clean |
| 47 | `routh_hurwitz` | Routh-Hurwitz Stability Criterion | Control Systems | fixed | BUG-280, BUG-281, BUG-314, BUG-315 | Routh RHP count = np.roots on 3,027 random polynomials and 4,000 integer ones with jω roots (ε-method limitation logged); all 7 presets' verdicts; parametric critical K = 8 (marginal at 8, 2 RHP at 9); every control live; benchmarks CS03/CS04/CS04b unchanged (0 of 12,568 differ, MATLAB comparison passes); contrast 0 (label flagged only against its own marker line); widths 320/375/768 clean |
| 48 | `nyquist_stability` | Nyquist Stability Criterion | Control Systems | fixed | BUG-282, BUG-283, BUG-284, BUG-285, BUG-286, BUG-287, BUG-288 | Verdict = closed-loop roots for every preset × 15 gains; N = Z − P with the numerical winding count agreeing except where the curve passes through −1 (double integrator, marginal); GM/PM vs python-control on all presets (unstable multi-crossing loops: see needs-decision); conditional preset S/U/S at K 10/40/80 in the UI; NMP K < b/2; ▶/⏸/⏪/⏩/scrubber; contrast 0; widths 320/375/768 clean |
| 49 | `controller_tuning_lab` | Controller Tuning Lab | Control Systems | fixed | BUG-289, BUG-290, BUG-291 | Margins vs python-control on 7 plants × 6 controllers (0 of 42 differ after fix); every control live (N inert only while Kd = 0); Apply Auto-Tune for ZN open/closed, Cohen-Coon, Lambda, IMC against hand-computed FOPDT values (ZN closed Ku 3.8, Pu 1.71 s = delay-loop critical point); ITAE/DE/ES/PPO return gains without error; pole placement K = [0, −19] = (s+2)(s+3) by hand; LQR/LQG gains; references save/save/clear; benchmarks CD01/CD02/CS07/CS08/AT01 bit-identical; contrast 0; widths clean. Order-dependent inert sliders → needs-decision |
| 50 | `lead_lag_designer` | Lead-Lag Compensator Designer | Control Systems | fixed | BUG-292, BUG-293 | Margins vs python-control on 64 plant × lead × lag × K cases; lead geometry α 0.1, ωm 10 → φmax 54.9°, zero 3.16, pole 31.62, +20 dB; lag β 0.2, ωm 0.05 → −41.8°, 0.11/0.0224 rad/s, +13.98 dB; every control live (lag sliders once enabled); Bode/Nichols phase anchored; LL01 benchmark bit-identical; contrast 0; widths clean |
| 51 | `steady_state_error` | Steady-State Error Analyzer | Control Systems | fixed | BUG-294, BUG-295, BUG-296 | Kp/Kv/Ka and e_ss vs closed form (Type 0 Kp 5, e 1/6; Type 1 Kv 2; Type 2 Ka 0.2, unstable → N/A); margins vs python-control on 11 presets × 5 gains; non-unity H: plotted actuating error matches the FVT panel; disturbance + custom H controls live; every control live; benchmarks CS05/CS06 unchanged; contrast 0; widths clean |
| 52 | `phase_portrait` | Nonlinear Phase Portrait Analyzer | Control Systems | fixed | BUG-297, BUG-298, BUG-299, BUG-300 | Equilibria + Jacobian/eigenvalue classification for all 5 presets vs hand linearisation (pendulum, Van der Pol, Lotka–Volterra centre, Duffing, limit cycle); click-to-add ICs with the real mouse, remove one, Clear All; equilibrium detail panel; malformed custom expression rejected inline; every control live; contrast 0; widths 320/375/768 clean |
| 53 | `nonlinear_control_lab` | Nonlinear Control Lab | Control Systems | fixed | BUG-301, BUG-302, BUG-303, BUG-311, BUG-312 | A/B vs finite differences and K vs CARE for all presets; pole placement hits the requested poles exactly (incl. MIMO tanks); custom ODE linearised, non-equilibrium flagged; ROA computes (14 s) without error; every control live (canvas checked by pixel hash); contrast 0; widths 320/375/768 — the helper's 445 px reading at 320/375 is the canvas ResizeObserver lag, a real 375 px emulation fits (canvas 341 in 343). Zero vector field in position–position projections → needs-decision |
| 54 | `mimo_design_studio` | MIMO State-Space Design Studio | Control Systems | fixed | BUG-304, BUG-305 | Controllability/observability ranks vs numpy; pole placement exact; LQR K and LQG Kalman L vs CARE / dual CARE (0 error) on all 3 presets; designs work across preset switches; Time Span live; malformed / mis-sized matrices give inline errors and recover; Response, Pole-Zero, Properties, Controller, Diagram tabs render without NaN; benchmarks unchanged; contrast 0; widths clean |
| 55 | `inverted_pendulum_3d` | Inverted Pendulum 3D | Control Systems | pass |  | Equations of motion re-derived (Lagrangian, point mass, θ from hanging) and match; LQR K = CARE; pole placement exact; none falls, PID/LQR/PP/LQG/ZN/ITAE all stabilise from 10°; every control live incl. per-controller sliders; ⏸/↺/speed/▶ transport; Three.js canvas renders; contrast 0; widths clean |
| 56 | `ball_beam_3d` | Ball & Beam 3D | Control Systems | fixed | BUG-306, BUG-307 | Rolling-ball dynamics (5/7) and beam inertia tested; LQR/PP/LQG/ZN/ITAE balance the ball from 0.2 m (PID cannot, inherently — 4th-order loop); every control live incl. per-controller sliders; 3D: ball rests on the beam at any radius, caps follow length (screenshot); contrast 0; widths clean. Ball integrated past the beam end → needs-decision |
| 57 | `coupled_tanks_3d` | Coupled Tanks 3D | Control Systems | fixed | BUG-308 | Torricelli dynamics and equilibrium flows by hand (q₁ 0.626, q₂ 0.259 for 0.5/1.0); every controller reaches feasible references, leak compensated; unreachable references now explained (q₂ < 0, capacity); every control live incl. per-controller sliders; contrast 0; widths clean |

## Shared layer (reskin)

- [x] Tokens (`styles/scope-tokens.css`), legacy variables remapped (`App.css`), fonts (`index.html`)
- [x] Single paper theme (toggle and `D` shortcut removed)
- [x] Legacy colour codemod (CSS -> tokens, JSX literals) and shadow flattening (`docs/qa/tools/`)
- [x] Shared Plotly theme (`components/ThemedPlot.jsx`, `theme/plotTheme.js`); all 36 Plotly imports routed through it
- [x] Top nav, footer, home page (contents), sim header, ControlPanel, PlotDisplay
- [x] Launch animations: home intro removed; sim intro -> paper loading cover
- [x] No monospace (2026-12-11, user request): JetBrains Mono replaced by EB Garamond (`--font-data`, lining tabular figures, `font-size-adjust: 0.46`) in 377 CSS rules, 93 JSX/canvas/SVG literals, the Plotly theme and `kbd/code/pre`; stray `Inter`/system-sans stacks too. Tracked uppercase labels (130 rules) became italic sentence case at 1.3× size; status words authored in capitals sentence-cased. Sweep of all 57 sims: every visible text node in EB Garamond / Fraunces / KaTeX, no horizontal overflow.

## Bugs

(BUG-168 onward. Template: sim · steps · expected · actual · severity · screenshot · fix commit · re-verified.)

### BUG-168 · `rc_lowpass_filter` · Input Frequency slider had no visible effect below 20 Hz

- **Severity:** broken control
- **Steps:** open RC Lowpass Filter → drag *Input Frequency* to 1 Hz (anything in 1–20 Hz).
- **Expected:** the time plot shows the square wave and its filtered output.
- **Actual:** the time window was fixed at 50 ms (`TIME_WINDOW_SECONDS = 0.05`), less than half a period below 20 Hz, so every frequency in 1–20 Hz drew the same flat "step".
- **Screenshot:** `screens/rc_lowpass_filter-BUG-168-before.png`, `screens/rc_lowpass_filter-BUG-168-after.png`
- **Fix:** the window spans 5 input periods (unchanged 50 ms at the default 100 Hz). RK4 diverges once h/RC > ~2.8, which the longer windows reach (1 Hz with RC = 0.1 ms gives h/RC = 50), so the integrator is now the exact sampled solution for input linear between samples (unconditionally stable; agrees with the old RK4 to ~1e-7 V at the defaults). Oracle tests: `backend/tests/test_rc_lowpass_time_window.py` (step, ramp, tanh ripple, stability; mutation-checked).
- **Benchmarks:** SP01/SP02 read only the Bode trace; full run unchanged (0 of 12,568 values differ, 99/99 vs MATLAB).
- **Re-verified:** 1 Hz now shows five periods over 0–5000 ms; 1 Hz with RC = 0.1 ms stays within ±5 V; 300 Hz with RC = 10 ms ripple 0.81 V (tanh formula 0.83 V at steady state).

### BUG-169 · `aliasing_quantization` · Aliasing verdict used a hard-coded 3520 Hz and ignored the anti-aliasing filter

- **Severity:** wrong maths (Nyquist verdict)
- **Steps:** Audio Aliasing tab → Downsampling Factor 4, 5 or 6 → badge reads "Safe"; tick *Anti-Aliasing Filter* at factor 10 → badge still reads "Aliasing Risk".
- **Expected:** the verdict follows fs_new > 2·(signal bandwidth), and reports the filter's effect when it is on.
- **Actual:** `aliasing_risk = new_sr < 2*3520` ("highest frequency in our audio"). 3520 Hz is the top partial of the *synthetic fallback* clip; the real `audio_sample.wav` that loads has content to ≈6.4 kHz (−40 dB), so factors 4–6 alias while the badge said Safe. The flag also ignored the AA filter.
- **Screenshot:** `screens/aliasing_quantization-BUG-169-before.png`, `…-after.png`
- **Fix:** bandwidth measured once from the loaded clip (highest frequency within 40 dB of the Welch PSD peak, the same judgement the dB spectrum plot invites against its new-Nyquist line); metadata `aliasing_risk` = exceeds Nyquist and filter off, `aliasing_prevented` = exceeds Nyquist and filter on; the banner shows "Signal bandwidth ≈ 6,363 Hz" and the badge reads Aliasing / Anti-aliased / Safe. Tests: `backend/tests/test_aliasing_verdict.py`.
- **Benchmarks:** unchanged (0 of 12,568 values; 99/99 vs MATLAB). Note: SP03 does not exercise this sim at all, see Needs decision.
- **Re-verified:** ×4 AA off → "Aliasing"; AA on → "Anti-aliased"; ×1–×3 → "Safe".

### BUG-170 · `aliasing_quantization` · "N-bit" audio quantizer had 2^N + 1 levels; 1 bit gave SNR = 0.0 dB

- **Severity:** wrong maths
- **Steps:** Audio Quantization tab → Bit Depth 1 → banner "1 bits, Levels: 2, SNR 0.0 dB".
- **Expected:** a 1-bit quantizer has 2 levels (±0.5) and a negative SNR for this quiet clip.
- **Actual:** `_uniform_quantize` (documented as "mid-rise") computed `round(x/Δ)·Δ`, a mid-tread rule with 2^N + 1 levels: 1 bit = {−1, 0, +1}, so the quiet audio rounded to all zeros, error = signal, SNR exactly 0 dB. Dither and Robert's shared the defect; the staircase plot drew the same wrong levels. (The image quantizer was already correct.)
- **Screenshot:** `screens/aliasing_quantization-BUG-170-before.png`, `…-after.png`
- **Fix:** one true N-bit mid-rise core (cells clipped to 2^N, outputs at the cell centres ±Δ/2 … ±(1−Δ/2)) shared by standard, non-subtractive and subtractive dither. New SNRs match the noise models: Robert's 1-bit −9.68 dB = 10·log10(P/(Δ²/12)); non-subtractive dither ≈3 dB worse (Δ²/6). Tests: `backend/tests/test_quantizer_levels.py` (fail 25/26 on the old code).
- **Benchmarks:** unchanged (no benchmark reads quantization).
- **Re-verified:** 1 bit → 2 levels, SNR −13.1 dB; 4/8/16 bits → 8.2 / 32.4 / 80.6 dB (6.0 dB per bit).

### BUG-171 · `aliasing_quantization` · Mode tabs clipped on phones (Image Quantization half hidden)

- **Severity:** visual
- **Steps:** 375 px wide → open the sim.
- **Expected:** all three mode tabs visible.
- **Actual:** the tab bar was 400 px inside a 343 px `overflow-x: hidden` container; "Image Quantization" was cut off.
- **Fix:** textbook mono tabs (tangerine underline) that wrap; light-mode pill overrides removed.
- **Re-verified:** at 375 px the three tabs wrap onto two rows, none clipped.

### BUG-172 · `convolution_simulator` · Info panel showed h(t) = exp(−t)·u(t) for every preset and never the current value

- **Severity:** wrong maths (displayed formula)
- **Steps:** open the sim (default preset *Rect + Triangle*) → the "Convolution" panel reads x(t) = rect(t), h(t) = exp(−t)·u(t); the plot strip below says h(t) = tri(t).
- **Expected:** the panel shows the signals being convolved and y(t₀).
- **Actual:** `ConvolutionInfoPanel` read `metadata.signal_x_expr`, `signal_h_expr` and `current_y_value`, which the backend never sends (it sends `x_expr`, `h_expr`, `current_value`), so it always fell back to rect / exp and hid the value.
- **Screenshot:** `screens/convolution_simulator-BUG-172-before.png`, `…-after.png`
- **Fix:** read the keys the backend sends (`frontend/src/components/SimulationViewer.jsx`).
- **Re-verified:** Rect + Triangle → "h(t) tri(t)", "y(0.0) … ≈ 0.7505" (hand: ∫ from −½ to ½ of (1−|τ|) dτ = 0.75).

### BUG-173 · `convolution_simulator` (shared `signal_parser`) · sinc(t) was sin(t)/t, and sinc(t−1) was mis-shifted

- **Severity:** wrong maths
- **Steps:** preset *Sinc + Rect*, t₀ = 1 → y(1) = 1.6077. Or Custom Expressions, x(t) = sinc(t−1).
- **Expected (O&W §4.2, sinc(t) = sin(πt)/(πt)):** y(1) = ∫₀² sinc(τ)dτ = Si(2π)/π = 0.4514; sinc(t−1) peaks at t = 1.
- **Actual:** the parser rewrote `sinc(x)` as `np.sinc(x/np.pi)` under the comment "normalized sinc", but `np.sinc` is already normalized, so the result was the unnormalized sin(x)/x (y(1) = Si(2) = 1.6054); and with no parentheses `sinc(t-1)` became `np.sinc(t - 1/π)`. The preset's rect(t/2) "window" spanning ±1 (the main lobe of the normalized sinc) confirms the intent.
- **Screenshot:** `screens/convolution_simulator-BUG-173-before.png`, `…-after.png`
- **Fix:** `sinc(x) → np.sinc(x)` (`backend/simulations/signal_parser.py`, also used by `phase_portrait`). Tests: `backend/tests/test_signal_parser_sinc.py` (fail on the old parser).
- **Benchmarks:** unchanged (0 of 12,568; no benchmark uses sinc).
- **Re-verified:** y(1) = 0.4539 (0.5 % quadrature error vs 0.4514); y(0) = 2·Si(π)/π = 1.1790 exactly.

### BUG-174 · `convolution_simulator` · "Reset to Defaults" kept Custom Expressions, mode and preset

- **Severity:** broken control
- **Steps:** Input Source → Custom Expressions, type expressions → *Reset to Defaults*.
- **Expected:** every control back to its default (Continuous, Demo Presets, Rect + Triangle).
- **Actual:** the playback **Reset** button and the panel's **Reset to Defaults** both called the backend `reset()`, which this sim had overridden to preserve mode and signals (right for the playback button, wrong for the panel), against `BaseSimulator.reset`'s contract.
- **Fix:** `reset()` restores defaults; the playback button is now a separate `rewind` action (label *Rewind*) that keeps the signals and returns to t₀ = 0. Tests: `backend/tests/test_convolution_reset.py`.
- **Re-verified:** Rewind keeps Sinc + Rect and sets t₀ = 0 (y(0) = 1.1790); Reset to Defaults → Rect + Triangle, y(0) = 0.7505.

### BUG-175 · `dc_motor` · Step-response window fixed at 5 s: slow loops never seen settling

- **Severity:** broken control
- **Steps:** First-Order, α = 0.5, β = 0.2, γ = 0.5 (closed-loop pole −0.05, τ = 20 s); or Second-Order α = 0.1, β = 1, γ = 0.1, p = 30 (poles −0.01, −29.99).
- **Expected:** the step response rises to its steady state 1/β.
- **Actual:** `SIMULATION_TIME = 5.0` ("fixed as in PyQt5"), so the plot showed 22 % (first case) or 5 % (second) of the rise; at the slowest corner (τ = 10⁴ s) a flat line under a steady-state marker the curve never approached.
- **Screenshot:** `screens/dc_motor-BUG-175-before.png`, `…-after.png`
- **Fix:** window = max(5 s, 6/σ_min), σ_min the slowest closed-loop pole's |Re| (all poles are in the open LHP for positive α, β, γ, p); defaults keep exactly 5 s. Tests: `backend/tests/test_dc_motor_step_window.py` (closed form for first order; within 1 % of 1/β at the window end; fail on the old code).
- **Benchmarks:** no benchmark reads dc_motor; full run unchanged.
- **Re-verified:** pole −0.05 → window 120 s, y(120) = 4.988 of 5.

### BUG-176 · `dc_motor` (+5 more: ball_beam_3d, coupled_tanks_3d, furuta_pendulum, inverted_pendulum_3d, mass_spring_system) · "Hub data not compatible" warning whenever the Hub holds a system

- **Severity:** broken control (spurious error on a cross-sim flow)
- **Steps:** DC Motor → *Push to Hub* → reload the page (or open any of the five others).
- **Expected:** producer-only sims never import and stay silent.
- **Actual:** these six document `from_hub_data` as "Producer-only" and always return False, but never set `HUB_PRODUCER_ONLY`, so on mount they tried to import, were rejected, and showed the warning, even for the sim's own export (BUG-091 flagged six other sims and missed these).
- **Fix:** `HUB_PRODUCER_ONLY = True` on the six; invariant test `backend/tests/test_hub_producer_only_flags.py` (any sim documenting producer-only must be flagged; fails 6× on the old code).
- **Re-verified:** with the Hub holding dc_motor's system, dc_motor and mass_spring_system load with no banner. Hub panel contents checked: G(s) = 0.25/(s + 0.05) = αγ/(s + αβγ), A = −0.05, B = 1, C = 0.25.

### BUG-177 · `feedback_system_analysis` (+7 sims, 16 sliders) · Slider readout rounded to 2 decimals: β = 0.0041 read "0.00"

- **Severity:** broken control (wrong value readout)
- **Steps:** open Feedback System Analysis → the β slider reads **0.00** while the analysis panel uses β = 0.0041.
- **Expected:** the readout shows the slider's value at its own step size.
- **Actual:** `ControlPanel` always used `toFixed(2)`. Affected: every slider with a step below 0.01: feedback_system_analysis β (1e-4); LQG noise sliders in furuta_pendulum, mass_spring_system, inverted_pendulum_3d, ball_beam_3d, coupled_tanks_3d; controller_tuning_lab lqg_qw1/qw2/rv; lead_lag_designer lag_wm; ball_beam_3d ball_radius (0.015 m read "0.02").
- **Screenshot:** `screens/feedback_system_analysis-BUG-177-before.png`, `…-after.png`
- **Fix:** readout decimals = the step's decimals, never fewer than two (coarse sliders unchanged).
- **Re-verified:** β reads 0.0041 / 0.0000 / 0.0100 at default / min / max; other sliders keep 2 decimals.

### BUG-178 · `feedback_system_analysis` · Step-response plot: the closed-loop curve was an invisible flat line

- **Severity:** broken control (β had no visible effect on the plot)
- **Steps:** any β > 0, e.g. β = 0.01 → scroll to *Step Response*.
- **Expected:** both responses visible: feedback trades gain (K₀ → K₀/(1+βK₀)) for speed (α → α(1+βK₀)).
- **Actual:** both curves shared one linear volt axis (0–250 kV) and a 0–2 s linear time axis: the closed loop (≈100 V, rise ≈27 µs) was a flat line on the floor.
- **Screenshot:** `screens/feedback_system_analysis-BUG-178-before.png`, `…-after.png`
- **Fix:** log time axis from 0.05·τ_CL to 8·τ_OL; open loop on the left volt axis, closed loop on a right volt axis (each coloured like its trace). Also `PlotDisplay` now accepts `{text, font}` axis-title objects (an object title used to render as nothing). Tests: `backend/tests/test_feedback_step_plot.py` (fail on the old plot).
- **Benchmarks:** CI01 reads only metadata (unchanged); full run 0 of 12,568 values changed.
- **Re-verified:** β = 0.01 → CL rises at ~10 µs to 99.95 V (right axis), OL at ~25 ms to 200 kV (left). Corners K₀ 5e5 / α 200 / A 2 → CL 99.98, 1.00 M rad/s, 2.20 µs, 199.96 V; K₀ 1e4 / α 10 / A 0.1 → 99.01, 1.01 k rad/s, 2.18 ms, 9.90 V (hand-checked).

### BUG-179 · `fourier_phase_vs_magnitude` · An untouched FFT → IFFT round trip reported MSE 0.0089, SSIM 0.958

- **Severity:** wrong maths (quality metrics)
- **Steps:** Image Analysis, both modes *Original* → Image 1 Quality: MSE 0.008868, Corr 1.0000, SSIM 0.9580.
- **Expected:** the identity round trip is perfect: MSE 0, Corr 1, SSIM 1.
- **Actual:** reconstructions are min-max normalized to [0, 1] for display, but the metrics compared them with the *unnormalized* originals, so an affine rescale counted as error (perfect correlation with non-zero MSE gives it away).
- **Screenshot:** `screens/fourier_phase_vs_magnitude-BUG-179-before.png`, `…-after.png`
- **Fix:** metrics compare against the originals normalized the same way. Tests: `backend/tests/test_fourier_phase_image_metrics.py` (round trip perfect; uniform magnitude degrades; hybrid correlations equal by Parseval, which is why both hybrids read 0.5991, a correct result).
- **Re-verified:** Original → MSE 0.000000, Corr 1.0000, SSIM 1.0000; Uniform Magnitude/Phase → degraded (e.g. MSE 0.062, SSIM 0.38).

### BUG-180 · `fourier_phase_vs_magnitude` · Audio options mislabelled: "Sine (440 Hz)", "Sawtooth (180 Hz)" are both 220 Hz

- **Severity:** wrong maths (stated frequency)
- **Steps:** Analysis Mode → Audio → open the Audio 1 / Audio 2 lists; play or read the plots (both "Sine (440 Hz)" and "Square (220 Hz)" show ≈220 Hz).
- **Expected:** labels match the signals.
- **Actual:** the generator deliberately builds every signal on one 220 Hz base so the spectra overlap for the hybrid demo, but the labels said 440 Hz and 180 Hz.
- **Fix:** labels "Sine + harmonics (220 Hz)", "Square (220 Hz)", "Sawtooth (220 Hz)", "Beat (220 Hz, 3 Hz AM)" (catalog and simulator schema). Test: `backend/tests/test_fourier_phase_audio_labels.py` measures each signal's FFT peak against its label.

### BUG-181 · `fourier_phase_vs_magnitude` · Uniform Magnitude / Uniform Phase sliders shown in audio mode, where nothing reads them

- **Severity:** broken control
- **Steps:** Analysis Mode → Audio → the panel still shows *Uniform Values* sliders; moving them changes nothing.
- **Fix:** `visible_when: {"analysis_mode": "image"}`. Test: `backend/tests/test_fourier_phase_controls.py`.
- **Screenshot:** `screens/fourier_phase_vs_magnitude-BUG-180-181-before.png`, `…-after.png`
- **Re-verified:** audio mode shows Analysis Mode, Audio 1, Audio 2 only.

### BUG-182 · `furuta_pendulum` (+ball_beam_3d, inverted_pendulum_3d) · "Auto-Tune (Fast)" was the same 12.5 s search as "Auto-Tune (ITAE)"

- **Severity:** broken control
- **Steps:** Controller → *Auto-Tune (Fast)* → the panel shows UPDATING… for ~12 s, then results identical to *Auto-Tune (ITAE)*.
- **Expected:** two different tuners; "Fast" quick.
- **Actual:** both option values (`zn_closed`, `itae_optimal`) ran the same `auto_tune_lqr_itae` Nelder-Mead search (~100 nonlinear 20 s simulations for the Furuta pendulum: 12.5 s per change).
- **Fix:** `auto_tune_lqr_itae(refine=…)`: Fast returns the best of its five starting LQR weightings (Furuta scored over a 5 s horizon like the other plants), ITAE keeps the full search unchanged. Furuta Fast 12.5 s → 2.3 s (stable, Ts 0.29 s); ITAE unchanged (Ts 0.27 s). Tests: `backend/tests/test_auto_tune_fast.py` (Fast never calls the optimizer; fail on the old code).
- **Benchmarks:** `core/controllers.py` changed (default `refine=True` keeps the old path); full run 25/25, 99/99 vs MATLAB, 0 of 12,568 values changed.

### BUG-183 · `furuta_pendulum` (+ inverted_pendulum_3d, ball_beam_3d, coupled_tanks_3d, mass_spring_system) · No WebGL blanks the whole simulation

- **Severity:** crash/blank
- **Steps:** Open `/simulation/furuta_pendulum` in a browser without WebGL (hardware acceleration off, locked-down lab PC, headless Chrome).
- **Expected:** the 3D view degrades; the info panel, plots and controls keep working.
- **Actual:** `new THREE.WebGLRenderer()` throws "Error creating WebGL context"; the error climbs to the plots-section ErrorBoundary and the entire left column (info panel, 3D view, all three plots) is replaced by "Something went wrong". Screens: `screens/BUG-183-before.png`.
- **Fix:** `Scene3DBoundary` wraps each of the five Three.js scene mounts; `ErrorBoundary` gained an optional `fallback` prop (default unchanged). Without WebGL only the 3D card shows a "3D view unavailable" notice; everything else renders (`screens/BUG-183-after.png`). With WebGL the canvas renders as before (in-app browser check).

### BUG-184 · shared header (all sims) · On phones the page scrolls sideways and Share is off-screen

- **Severity:** visual (reskin regression)
- **Steps:** Open any simulation at ≤ 640 px width (375 px phone); e.g. `/simulation/furuta_pendulum` or `/simulation/rc_lowpass_filter`.
- **Expected:** breadcrumb and actions on one row inside the screen.
- **Actual:** page is 459 px wide in a 375 px viewport; Share sits at x = 415 (off-screen), Push to Hub floats mid-row. The reskin made `.sim-head__bar` `nowrap` on mobile, but the legacy ≤ 768 px rule still stretched `.header-actions` to `width: 100%` with `space-between`, so the block started after the breadcrumb and ran 84 px past the edge. Also the "← Contents" label sat at the top of its 44 px touch box, 13 px above the buttons' centre line. Screens: `screens/BUG-184-before.png`.
- **Fix:** `.sim-head__bar .header-actions { width: auto; nowrap; flex-end }` in the mobile block; `.back-button` inline-flex + centred. Page width = viewport at 320, 375 and 768 px; desktop unchanged (`screens/BUG-184-after.png`).

### BUG-185 · `lens_optics` · Strehl ratio wrong with atmospheric seeing; "Diffraction-limited" at Strehl 0.37

- **Severity:** wrong maths
- **Steps:** Quality Metrics tab → tick *Enable Atmospheric Seeing* (1.5″) → read *Strehl Ratio*; then change *Pixel Size* 1 → 0.5 → 2 µm.
- **Expected:** long-exposure Strehl S = ∫MTF_d·G ρdρ / ∫MTF_d ρdρ = 0.365 (D 100 mm, f 500 mm, 550 nm, 1.5″), independent of the sensor; verdict "Seeing-limited" (Maréchal: diffraction-limited only if S ≥ 0.8).
- **Actual:** 0.038, and 0.0095 / 0.157 at 0.5 / 2 µm pixels for the same optics: it was the peak of a unit-sum PSF (the Airy-only PSF is peak-normalised, so only that case read correctly). Badge said "Diffraction-limited" (criterion FWHM ≤ 2·Airy radius). Taking the peak of the pixel-sampled PSF instead would still be wrong when the seeing kernel is narrower than a pixel (0.998 instead of 0.849 at 0.5″, 2 µm).
- **Fix:** Strehl from the OTF integral (circular-aperture OTF × Gaussian seeing OTF, 200-node Gauss–Legendre): 0.849 / 0.365 / 0.050 at 0.5 / 1.5 / 5″ for any pixel size. The combined PSF is scaled to the diffraction-limited energy, so "Peak Intensity" and the cross-section share the perfect-lens scale (peak = sampled peak relative to a perfect lens). Verdict uses Maréchal (S ≥ 0.8). Tests: `backend/tests/test_lens_strehl.py` (scipy-quad oracle, pixel independence 0.5–10 µm, well-sampled peak cross-check; 6 of 8 fail on the old code).
- **Benchmarks:** none use lens_optics.

### BUG-186 · `lens_optics` · Blurred image darkened at the frame edge; quality metrics measured the artefact

- **Severity:** wrong maths
- **Steps:** Images tab, defaults (Edge Target, f/5) → inspect the blurred image edges; read PSNR / Edge Preservation.
- **Expected:** a PSF conserves energy and the scene extends past the sensor, so a uniform region stays uniform up to the frame edge; metrics reflect the lens blur.
- **Actual:** `fftconvolve(mode='same')` zero-padded the image. The 256-px Airy PSF carries ~16 % of its energy in rings spread across the grid, so the border darkened: 0.104 instead of 0.30 at the edge, still 5 % low 10 px in. PSNR read 26.1 dB instead of 28.6 (2.5–3 dB low at every setting), edge preservation 0.55 instead of 0.65. The original and blurred heatmaps were also auto-scaled separately (0.2–0.9 vs 0.07–0.90), stretching away the contrast loss the comparison is meant to show. Screens: `screens/BUG-186-before.png`.
- **Fix:** mirror the scene at the border (reflect padding of half the PSF), convolve, crop; both image heatmaps on one fixed 0–1 grey scale. Edge pixel 0.302 = interior (`screens/BUG-186-after.png`). Tests: `backend/tests/test_lens_boundary.py` (uniform scene stays uniform to 1e-3 at three settings; border value; shared scale; all 5 fail on the old code).
- **Benchmarks:** none use lens_optics.

### BUG-187 · `lens_optics` · FWHM and encircled-energy radii quantised to whole pixels (FWHM > Airy radius at 400 nm)

- **Severity:** wrong maths
- **Steps:** Quality Metrics / PSF Analysis tab → move *Wavelength* 400 → 700 nm; or *Pixel Size* 1 → 10 µm.
- **Expected:** FWHM = 1.029 λN (2.06 / 2.83 / 3.60 µm at 400 / 550 / 700 nm, f/5); EE50 / EE80 from 1 − J₀² − J₁² (1.47 / 2.47 µm at 550 nm); FWHM < Airy radius always (ratio 0.84); none of these depend on the sensor.
- **Actual:** FWHM = count of pixels ≥ half max → "3 um" at every wavelength, so at 400 nm the card showed FWHM 3 µm beside Airy radius 2.44 µm (impossible). EE radii = first whole radius past the fraction (EE50 2 µm vs 1.47). At 10 µm pixels FWHM read 10 µm, EE80 10 µm.
- **Fix:** exact optical values from the radial OTF (circular-aperture OTF × seeing OTF): PSF p(r) ∝ ∫T J₀(2πρr) ρdρ for the half-maximum radius, encircled energy E(R) = 2πR ∫T J₁(2πρR) dρ for EE50 / EE80 and the plotted EE curve (Brent root-finding, 400-node Gauss–Legendre). Pixel size now only affects the sampled images, PSF heatmap, cross-section and MTF. Tests: `backend/tests/test_lens_psf_size.py` — closed-form Airy roots at 5 lens settings (≤ 0.2 %), independence from pixel size, FWHM < Airy radius at 400 nm, and with seeing a brute-force 1025² well-sampled simulation (FWHM 1 %, EE 5 %); 11 / 11 fail on the old code.
- **Noted while testing:** the brute-force oracle first disagreed because `fftconvolve(mode='same')` with an even kernel shifts the result one sample, which the simulator itself does: see BUG-188.
- **Benchmarks:** none use lens_optics.

### BUG-188 · `lens_optics` · Blurred image (and the seeing PSF) shifted one pixel down-right

- **Severity:** wrong maths
- **Steps:** Test Pattern → *Point Sources* → compare source and blurred-peak positions; or Resolution Chart → *Edge Preservation*.
- **Expected:** a centre-symmetric PSF blurs each point source in place; quality metrics compare aligned images.
- **Actual:** `fftconvolve(mode='same')` keeps alignment only for a kernel centred at (k−1)//2, but the PSF grids put r = 0 at k//2 (k = 256), so every source blurred to (y+1, x+1) and the seeing PSF peaked at (129, 129): the cross-section through the grid centre missed the peak, and MSE / PSNR / SSIM / edge preservation compared misaligned images. The resolution chart read Edge Preservation −0.21 (SSIM 0.67, PSNR 15.0 dB) purely from the shift.
- **Fix:** `_centered_kernel` drops the first row and column of even kernels (far tail) so both convolutions (image ⊛ PSF, Airy ⊛ seeing) are exactly centred. Aligned metrics: Edge Target PSNR 30.1 dB / edge 0.73; Resolution Chart SSIM 0.86, PSNR 18.8 dB, edge +0.89; Star Field PSNR 35.0 dB. Tests: `backend/tests/test_lens_alignment.py` (point sources blur in place with and without seeing, symmetric spill, PSF peak at the grid centre; 3 / 3 fail on the old code).
- **Benchmarks:** none use lens_optics.

### BUG-189 · `lens_optics` · Quality Metrics values unreadable on paper

- **Severity:** visual
- **Steps:** Quality Metrics tab.
- **Expected:** every value legible.
- **Actual:** `MetricRow` defaulted to an inline `#dde0e7` (the old dark-theme text colour): Aperture, Focal Length, Wavelength, NA, Rayleigh limit, EE50/EE80, peak, PSNR, MSE and Edge Preservation rendered at 1.16:1 contrast, i.e. invisible. Units read "um" next to "μm" on the plot axes. Screens: `screens/BUG-189-before.png`.
- **Fix:** default value colour `var(--ink)`; ochre values use the deeper text ochre (#a06f0c); "um" → "μm" (status bar, PSF tab, metric cards); "Peak Intensity" relabelled "Sampled Peak" (since BUG-185 it is the pixel-sampled peak relative to a perfect lens, distinct from the Strehl ratio). Contrast linter: 0 low-contrast elements on all three tabs (`screens/BUG-189-after.png`).

### BUG-190 · shared Plotly theme (seen in `lens_optics`) · Image heatmaps framed by stray axis lines and ticks

- **Severity:** visual (reskin regression)
- **Steps:** lens_optics → Images tab (also the PSF heatmap on PSF Analysis).
- **Expected:** image plots whose axes hide tick labels and grid show just the image.
- **Actual:** an L-shaped ink axis line with outside ticks framed each image and the empty space above it. Plotly 2.35 sets `showline` to `!!linecolor` (`line_grid_defaults.js`), and the theme gives every axis a `linecolor`; heatmaps (`2dMap` traces) default ticks to outside (`layout_defaults.js`). Screens: `screens/BUG-190-before.png`.
- **Fix:** `plotTheme.js` `axis()`: an axis with `showticklabels: false` and `showgrid: false` and no explicit `showline` gets `showline: false`, `ticks: ''`. Explicit lines are kept (signal_operations' shared-x top panel still framed); ordinary axes unchanged. Checked with the bundled theme in Node (passes; old theme fails) and in the browser (`screens/BUG-190-after.png`).

### BUG-191 · `modulation_techniques` · Carriers and FDM bands above Nyquist (22.05 kHz) alias: sampling artefacts shown as modulation behaviour — fixed (internal oversampling, decided 2026-12-10)

- **Severity:** wrong maths
- **Steps:** (a) FDM tab, defaults (3 channels, 10 kHz spacing → carriers 5, 15, 25 kHz) → Demodulate Channel 2 or 3. (b) AM, Carrier Frequency 20 kHz. (c) FM/PM, Carrier Frequency 25 kHz. (d) FDM, 5 channels × 30 kHz (carriers up to 125 kHz).
- **Expected:** with the message band-limited to ~5–6 kHz (99.9 % of energy < 6 kHz), each case recovers the message (these systems work in reality).
- **Actual:** everything runs at the audio rate, 44.1 kHz. Correlation of recovered vs message: FDM defaults ch2 0.84, ch3 0.84 (the 25 kHz carrier folds to 19.1 kHz onto channel 2); 5 × 30 kHz: 0.63–0.82; AM at 20 kHz: 0.85; PM at 25 kHz: 0.10. Re-running the same pipelines at 4× / 8× the rate gives 1.000 in every case, so the degradation is purely aliasing, but the UI presents it as FDM crosstalk / carrier choice.
- **Decision (user, 2026-12-10):** oversample internally.
- **Fix:** each mode simulates at K × 44.1 kHz, the smallest K with Nyquist ≥ 1.2 × (top of the transmitted band: carrier + peak deviation + 6 kHz message band). Defaults that fit stay at K = 1 (AM, FM); default FDM and PM use K = 2; 5 × 30 kHz FDM K = 8 (352.8 kHz, 188 ms per update). Baseband outputs are decimated with an anti-alias filter; modulated traces are drawn peak-detect (min/max per K samples) on the audio time axis; spectra reach the internal Nyquist (FDM 0–135 kHz, all five channels at −54 dB, gap at 50 kHz −118 dB); "Modulated" playback is scaled to the full-band peak, so ultrasonic carriers play quiet (25 kHz FM: RMS 0.014 vs 0.71 audible). PM bandwidth now Carson with the measured peak deviation, 2(Δf_pk + W), instead of 2W(1 + kp) (single-tone formula). Recovery: FDM defaults 1.000 on all channels, 5 × 30 kHz 1.000, AM 20 kHz 1.000, FM 25 kHz / 5 kHz 0.9996, PM 25 kHz kp ≤ 8 1.000. Screen: `screens/BUG-191-after.png`. Tests: `backend/tests/test_modulation_oversampling.py` (14 / 14 fail on the old code).
- **Observed, not a bug:** PM at kp = 10 still fails (corr 0.25) at every carrier: this audio's peak deviation at kp = 10 is ~31 kHz, above the 25 kHz maximum carrier, so the instantaneous frequency is driven through 0 Hz and the spectrum folds (same at K = 16). Physical limit (fc > Δf + W), like DSB with fc < W.
- **Options that were weighed:**  (larger refactor + UX): (1) simulate at an oversampled internal rate (e.g. 8 × 44.1 kHz covers FDM to 130 kHz), decimate baseband outputs for display/playback, extend spectra to the new Nyquist, and decide what "Modulated" playback means for ultrasonic carriers (silent after an anti-alias filter); or (2) cap the sliders to what 44.1 kHz represents (AM fc ≤ 17 kHz, FM fc + Δf + W ≤ 22 kHz, FDM 5 + (n−1)·spacing + 5 ≤ 22 kHz — removes most of the FDM range). Recommendation: (1).

### BUG-192 · `modulation_techniques` · Recovered signal wrong: carrier DC left in (AM+Carrier), and filter edge transients set the scale (AM+Carrier, FDM)

- **Severity:** wrong maths
- **Steps:** AM tab → Mode *AM+Carrier* → compare *Recovered* with *Message*; FDM tab → *Demodulated Channel*.
- **Expected:** coherent detection + low-pass + DC block returns m(t): same mean and scale as the message.
- **Actual:** (1) AM+Carrier returned m(t) + A: recovered mean 0.447 vs 0.010, squeezed into [0.24, 0.66]. (2) The receiver low-pass used `filtfilt`'s default 18-sample odd padding, leaving an edge transient ≈ A; recovered signals are peak-normalised, so the transient set the scale: AM+Carrier drawn at 65 %, FDM at 72–80 % of true amplitude (least-squares gain 0.89 on the 2-channel case).
- **Fix:** subtract the carrier term after synchronous detection (as the envelope branch already did); `_lowpass` uses second-order sections with mirror padding (padlen ≤ 1000), and FDM now shares it instead of a copy. Browser: AM+Carrier recovered mean 0.010 / message 0.010, gain 1.014, identical range. Tests: `backend/tests/test_modulation_am_carrier_dc.py` (message oracle at a 12 kHz carrier, edges included, A = 0.5 / 1.2 / 2; FDM gain 1.00 ± 0.02; peak not at an edge; 7 / 7 fail on the old code).
- **Benchmarks:** none use modulation_techniques.

### BUG-193 · `modulation_techniques` · Inert controls shown; FDM "Demodulate Channel" disagreed with the channel demodulated

- **Severity:** broken control
- **Steps:** AM tab, Mode DSB-SC → move *Carrier DC Offset*; FM/PM tab, FM → move *Phase Sensitivity (PM)* (or PM → *Frequency Deviation (FM)*); FDM tab → Number of Channels 3, Demodulate Channel 5.
- **Expected:** a control is shown only where it acts; the channel slider shows the channel being demodulated.
- **Actual:** those three sliders were always visible and did nothing in the other mode (plots unchanged). With 3 channels and Demodulate Channel 5, the plots silently showed channel 3 while the slider read 5. Title read "Multiplexed Signal (1 channels)".
- **Fix:** catalog `visible_when` — DC offset only for AM+Carrier / Envelope, deviation only for FM, sensitivity only for PM; the backend clamps the stored channel to the channel count (the slider follows: 5 → 3 → 1 in the browser); singular "1 channel". Tests: `backend/tests/test_modulation_controls.py` (2 / 2 fail on the old code).

### BUG-194 · `second_order_system` · "3dB Bandwidth" showed ω₀/Q, not the low-pass −3 dB bandwidth

- **Severity:** wrong maths
- **Steps:** info cards → *3dB Bandwidth*; Quality Factor slider 50 (Q = 1) and 15 (Q = 0.2).
- **Expected:** for H(s) = ω₀²/(s² + (ω₀/Q)s + ω₀²) the −3 dB bandwidth is where |H(jω)| = 1/√2: ω_B = ω₀√(1 − 2ζ² + √(4ζ⁴ − 4ζ² + 2)) = 12.72 rad/s at Q = 1, 2.07 at Q = 0.2.
- **Actual:** the card showed ω₀/Q = 10 and 50 rad/s (24× off at Q = 0.2): ω₀/Q is the half-power width of a resonant peak, not the bandwidth of this low-pass; the Bode line called "-3dB Bandwidth" was drawn 3 dB below the peak. Screen: `screens/second_order_system-before.png`.
- **Fix:** exact ω_B in `system_info.bandwidth_3db`, shown on the card with "ω₀/Q = … (resonance width)" as subtext; Bode marker at (ω_B, −3.01 dB); the peak line renamed "Peak − 3 dB". `system_info.bandwidth` keeps ω₀/Q, so the CS01 / CS01b benchmark metric (also ω₀/Q in MATLAB) is unchanged. Tests: `backend/tests/test_second_order_bandwidth.py` (root-finding oracle on |H(jω)| at 7 settings; marker lies on the curve; 8 / 8 fail on the old code).
- **Benchmarks:** 25/25, 99/99 vs MATLAB, 0 of 12,568 values changed.

### BUG-195 · `second_order_system` · Critically damped double pole placed at −ω₀/2; resonance threshold 0.707 instead of 1/√2

- **Severity:** wrong maths (latent: not reachable from the integer Q slider)
- **Steps:** Q = 0.5 exactly (Q_slider ≈ 34.95, e.g. via a shared URL / API); Q between 0.707 and 1/√2.
- **Expected:** at Q = 0.5, s² + 2ω₀s + ω₀² = (s + ω₀)²: double pole at −ω₀; no resonance for Q ≤ 1/√2.
- **Actual:** double pole at −ω₀/2 (half the true distance); with the rounded 0.707, Q ∈ (0.707, 0.70711) took √(negative) for ω_r.
- **Fix:** −ω₀ and the exact 1/√2 threshold. Tests: `backend/tests/test_second_order_poles.py` (every branch against `np.roots` of the denominator, 9 settings; 4 fail on the old code, the 5 already-correct branches pass on both).

### BUG-196 · `second_order_system` · Pole-zero map unreadable: fixed 650-unit frame for poles of size ~10

- **Severity:** visual
- **Steps:** open the sim (ω₀ = 10, Q = 1); or ω₀ = 1.
- **Expected:** the two poles, the ω₀ circle and the stable region legible at every setting.
- **Actual:** a fixed [−600, 50] × [−120, 120] frame (a constant from the desktop version, which had larger ω₀): at the defaults the conjugate pair (−5 ± 8.66j) merged into one blob against the jω axis and the ω₀ circle was invisible; at ω₀ = 1 the poles were a speck. Screen: `screens/BUG-196-before.png`.
- **Fix:** frame in units of ω₀: ±1.3ω₀ vertically, from −max(1.3ω₀, 1.15·|far pole|) to +0.3ω₀; Plotly's 1:1 aspect widens it toward the left half-plane (`constraintoward: right`); stable-region shading and the jω line extend past any view. At a fixed ω₀ the frame stays put while Q moves the poles along the circle (`screens/BUG-196-after.png`). Tests: `backend/tests/test_second_order_pole_frame.py` (12 settings: poles and circle inside, underdamped pair spans > 30 % of the height, frame steady in Q; 4 fail on the old code).

### BUG-197 · shared Hub (seen in `block_diagram_builder`) · Producer-only sims said "Hub data was not applied" when the Hub held the other domain

- **Severity:** broken control (misleading message)
- **Steps:** Push a CT system to the Hub (e.g. second_order_system → Push to Hub), then open block_diagram_builder (or any producer-only sim whose domain differs, e.g. a 3D sim after pushing a DT system).
- **Expected:** producer-only sims export to the Hub and never import, so no pull and no warning.
- **Actual:** banner "Hub contains a continuous-time system — this simulation works in discrete-time. Hub data was not applied." (BDB even supports CT). BUG-176 exempted producer-only sims from the rejected-pull banner only; the domain and SISO/MIMO checks ran first.
- **Fix:** `useSimulation` skips the Hub pull loop entirely when `metadata.hub_producer_only` (12 sims). Checked in the browser with a CT system in the Hub: block_diagram_builder and ball_beam_3d show no banner; the DT consumer inverse_z_transform still does.

### BUG-198 · `block_diagram_builder` · Parse TF drew the wrong system for factored, improper or malformed input, silently

- **Severity:** wrong maths
- **Steps:** Mode *Parse TF* → enter `1/((s+1)(s+2))`, `s^2/(s+1)`, `abc`, `1/(s+2)+`, `(s+1` → Generate Diagram.
- **Expected:** factored forms expand (1/(s² + 3s + 2)); improper / non-causal input and malformed text are rejected with a message; the diagram is kept.
- **Actual:** the hand parser skipped what it did not recognise: 1/((s+1)(s+2)) → 1/(2s); `abc` and `2*x+1` → H = 1; `1/(s+2)+` → 1/s; `(s+1` accepted; `s^2/(s+1)` drawn and reported as s²/(s² + s + 1) "✓ Stable" (a zero constant term in the operator-domain denominator was treated as 1); `A/(1+2A)` was parsed with variable s.
- **Fix:** `_parse_ratio` rebuilt on sympy behind a whitelist (numbers, + − * / ^ ( ) and the variable only; integer exponents ≤ 20, not chained) — products, powers, nested fractions and z⁻¹ forms combine exactly; unknown symbols, syntax errors, unbalanced parentheses and division by zero raise; z-domain input always returns positive powers (one conversion path for Parse TF and custom-TF blocks); `_check_realisable` rejects improper CT / non-causal DT ratios after cancelling a common A or R factor; A-domain input detected as CT. The old hand parser (`_parse_polynomial`, `_tokenize_polynomial`, `_strip_outer_parens`) removed. Browser: products build the right H(s)/H(z); errors appear in the panel and leave the diagram and domain unchanged. Tests: `backend/tests/test_bdb_parse_tf.py` (numpy polynomial oracle end to end through the built diagram, 11 rejection cases; 18 / 21 fail on the old code); all 249 BDB tests pass.
- **Note:** `audio_freq_response` carries its own copy of the old hand parser — check at sim 41.

### BUG-199 · `block_diagram_builder` · Exported PNG / SVG had no wires (and the SVG no styles at all)

- **Severity:** broken control
- **Steps:** load any preset → *PNG* (or *SVG*) export → open the file.
- **Expected:** the diagram as on screen: blocks, wires, arrowheads, labels on paper.
- **Actual:** PNG: blocks without any wires. The export resolved CSS variables with a regex that stopped at the first ")", so the reskin's nested fallbacks (`var(--bd-wire-color, var(--accent-2))`, from my colour codemod) became invalid CSS and `.bd-wire` lost its stroke (a reskin regression). SVG: no styles were embedded at all (pre-existing), so every class-styled element (wires, adder crosses) fell back to SVG defaults (no stroke). Light-theme rules (`[data-theme…] .bd-*`) could not match in a standalone file. PNG background fell back to dark ink. Screens: `screens/BUG-199-before.png` (red-framed export over the page).
- **Fix:** shared `prepareExportSvg()` for both formats: embeds every `.bd-*` rule with nested `var()` resolved by a bracket-matching resolver, drops dark-theme rules and strips `[data-theme]` prefixes, resolves `var()` in all attributes; PNG background falls back to paper. Exported SVG: 0 `var(` left, `.bd-wire { stroke: #3a4252 … }`; PNG shows wires and arrowheads (`screens/BUG-199-after.png`; downloads intercepted in the page, nothing saved).

### BUG-200 · `block_diagram_builder` · "2×1 MISO" preset displayed as "1×2 MIMO" (and SIMO the other way)

- **Severity:** visual (contradictory labels)
- **Steps:** Presets → *2×1 MISO* (2 inputs, 1 output) → result badge; same for *1×2 SIMO*.
- **Expected:** one convention for the same system.
- **Actual:** preset names used inputs × outputs, the badge used the transfer-matrix size outputs × inputs, so the MISO preset read "2×1" in the menu and "1×2 MIMO" on the result.
- **Fix:** presets named by direction ("MISO (2 in → 1 out)", "SIMO (1 in → 2 out)"); the badge names the class and the direction: "1×2 MISO · 2 in → 1 out", "2×1 SIMO · 1 in → 2 out", "2×2 MIMO · 2 in → 2 out".

### BUG-201 · `block_diagram_builder` · On phones the page scrolled sideways (action toolbar 489 px wide)

- **Severity:** visual
- **Steps:** open the sim at 320 or 375 px width.
- **Expected:** page width = viewport.
- **Actual:** scrollWidth 513 px: the action buttons (Undo, Redo, Clear, Presets, SVG, PNG, Export to Signal Scope) sit in a `nowrap` toolbar section.
- **Fix:** toolbar sections wrap at ≤ 768 px. scrollWidth = viewport at 320 / 375 / 768 on both mobile tabs.

### BUG-202 · `signal_operations` · Operation badges and the DC metric unreadable on paper

- **Severity:** visual
- **Steps:** set Time Scale a ≠ 1 (and the other operations) → "Active:" badges; Signal Properties → Transformed DC.
- **Expected:** legible badges.
- **Actual:** badge colours are sent by the backend as Tailwind hex values (the CSS codemod cannot reach them): amber `#f59e0b` text on its own 15 % tint read 1.74:1; the Transformed DC value used plain ochre (2.99:1).
- **Fix:** backend sends textbook ink hues at text weight (brick, deep ochre #a06f0c, navy, plum, forest); DC metric uses deep ochre. Contrast linter: 0 with all five operations active. No numerical change.

### BUG-203 · `feedback_convergence` · Partial sums wrong for alternating divergent gains

- **Severity:** wrong maths
- **Steps:** Feedback Gain p₀ = −2 (or preset Alternating Diverge p₀ = −1.3), Number of Samples 30 → Partial Sum S[n].
- **Expected:** S[n] = (1 − p₀ⁿ⁺¹)/(1 − p₀): for p₀ = −2: 1, −1, 3, −5, 11, −21, 43, −85, then off-scale.
- **Actual:** S[n] was the cumulative sum of the display-clipped terms (|y| ≤ 50): p₀ = −2, n = 6 showed 29 instead of 43; p₀ = −1.3 was off by up to 55 while still inside the ±100 plot range. Positive divergent gains were unaffected (their sums leave the range first).
- **Fix:** partial sums from the exact terms, clipped only for display. Browser: 1, −1, 3, −5, 11, −21, 43, −85, 100 (clip). Tests: `backend/tests/test_feedback_convergence_partial_sums.py` (closed form, 10 gains; −2 and −1.3 fail on the old code).
- **Benchmarks:** none use feedback_convergence.

### BUG-204 · `sampling_reconstruction` · fs = 2·fmax reported "SAFE" while the samples were all zero

- **Severity:** wrong maths (verdict)
- **Steps:** Signal Preset *sine*, Primary Frequency 10 Hz, Sampling Frequency 20 Hz.
- **Expected:** the sampling theorem needs fs > 2·fmax; at fs = 2·fmax a sine can be sampled at its zero crossings.
- **Actual:** "SAFE: 0.0 Hz margin above Nyquist" and "fs/2 > fmax (safe)" (they are equal) while all 41 samples were ~1e-14 and the sinc reconstruction rated "Poor": the test was fs ≥ 2·fmax.
- **Fix:** strict fs > 2·fmax; a separate critical state at fs = 2·fmax (`is_critical`, status "CRITICAL"): gauge "CRITICAL: fs = 2·fmax exactly; samples can miss the signal (needs fs > 2·fmax)", card "fs/2 = fmax (critical)" in deep ochre. Tests: `backend/tests/test_sampling_nyquist_boundary.py` (4 / 4 fail on the old code).
- **Benchmarks:** none use sampling_reconstruction.

### BUG-205 · `mass_spring_system` · Passive step and impulse responses wrong (inputs half cut off at t = 0)

- **Severity:** wrong maths
- **Steps:** Controller *none*; Input Waveform *step* or *impulse*; Damping 5 (any b > 0).
- **Expected:** base excitation Y/X = (bs + k)/(ms² + bs + k): the textbook step / impulse responses.
- **Actual:** the inputs were a sigmoid step and a Gaussian impulse centred at t = 0 while the simulation starts at t = 0, so half of each was missing: the step lost half of its b·x′ velocity kick (error up to 29 % of the peak at b = 5) and the impulse half its area (127–283 % error; the plotted base spiked to ~20 m and rescaled the response plot; the 3D base jumped likewise). The dissipated-energy integral (rectangle rule) also let the "total" drift ~0.5 %.
- **Fix:** exact initial conditions by the initial-value theorem — step: y(0⁺) = 0, y′(0⁺) = bA/m, base held at A; impulse of area A: y(0⁺) = bA/m, y′(0⁺) = A(k − b²/m)/m, base back at 0 (drawn as an A·δ(t) marker at t = 0); trapezoidal dissipation integral. Impulse peak now 2.845 = scipy; total energy constant after the input (step 7 J, impulse 38 J, as hand-computed). Controller modes unchanged. Tests: `backend/tests/test_mass_spring_base_inputs.py` (scipy step/impulse oracle at 4 (m, k, b), energy conservation, plot range; 10 fail on the old code).
- **Benchmarks:** none use mass_spring_system.

### BUG-206 · 3D sims (seen in `mass_spring_system`) · "Drag to rotate · Scroll to zoom" hint unreadable

- **Severity:** visual
- **Steps:** any 3D view (mass_spring_system, inverted_pendulum_3d, ball_beam_3d, coupled_tanks_3d).
- **Actual:** hint drawn in ink-3 at 60 % opacity directly on the scene: 1.65:1.
- **Fix:** one shared rule gives all four hints the Furuta camera-hint paper chip (ink-2 on paper, rule border, mono). Contrast linter 0.

### BUG-207 · `dt_difference_equation` · Playback "Reset" wiped the chosen equation and input

- **Severity:** broken control
- **Steps:** Difference Equation *Accumulator*, Input *Step*, step forward ×3 → Playback group *Reset*.
- **Expected:** rewind to the first sample, keeping the equation, input and y[−1].
- **Actual:** the button called the full reset: equation back to Difference Machine, input back to Impulse (same defect as BUG-174 in convolution_simulator). The viewer's own ⏮ Restart already rewound correctly.
- **Fix:** the Playback button calls the existing `restart` action and is labelled "Rewind". Browser: after ×3 steps, Rewind clears the output and keeps Accumulator / Step. Test: `backend/tests/test_dt_difference_rewind.py` (fails on the old catalog).

### BUG-208 · `operator_algebra` · Fractional exponent silently truncated (R^1.5 accepted as R)

- **Severity:** wrong maths
- **Steps:** Operator Polynomial `R^1.5` (or `(1-R)^0.5`).
- **Expected:** rejected: an R-operator polynomial needs non-negative integer powers (R^-1 already was).
- **Actual:** `int()` truncated the exponent: R^1.5 → R, h[n] = {0, 1}, no error.
- **Fix:** exponent must be integral (2.0 still accepted). Browser: "Exponent must be a non-negative integer" in the error banner. Tests: `backend/tests/test_operator_algebra_exponents.py` (3 fractional cases fail on the old code).

### BUG-209 · shared ControlPanel (seen in `operator_algebra`, `root_locus`) · Every expression field showed the signal-function hint

- **Severity:** visual (misleading help)
- **Steps:** operator_algebra → *Operator Polynomial P(R)*; root_locus / z-transform / ODE sims → coefficient fields.
- **Expected:** a hint that fits the field, or none.
- **Actual:** "Functions: u(t), rect(t), tri(t), exp(t), sin(t)" under every expression input — R-operator polynomials, coefficient lists, N(s)/D(s) — although only the convolution sim's x(t)/h(t) accept those functions.
- **Fix:** the signal hints show only for signal fields (label contains "(t)" or "[n]"); otherwise a catalog `hint` if given, else none. Browser: operator_algebra shows no hint; convolution_simulator custom x(t)/h(t) keep theirs.

### BUG-210 · `cyclic_path_detector` · Quiz System A: h[n] and operator label did not match the drawn diagram

- **Severity:** wrong maths
- **Steps:** Diagram Preset → *Quiz — System A* (also reached at random in Quiz mode).
- **Expected:** the diagram as drawn — X → (+₁) → R → (+₂) → Y with an R loop on (+₁) — is Y = R·X/(1−R), h[n] = {0, 1, 1, 1, …}.
- **Actual:** three different systems on one screen: the label said Y = R·X/(1−R) + X/(1−R) = (1+R)/(1−R) (h = {1, 2, 2, …}); the coefficients plotted 1/(1−R) (h = {1, 1, 1, …}); the code comment said "y[n] = x[n] + 2y[n−1]".
- **Fix:** label and coefficients now describe the drawn diagram (cycle count, the quiz answer, unchanged at 1). Test `backend/tests/test_cyclic_path_presets.py` solves each preset's drawn graph for H(R) independently and checks both the plotted h[n] and the operator label for all 7 presets (System A fails both on the old code; the other six pass). Browser: System A shows "Y = R·X / (1 − R)" and h = 0, 1, 1, 1, ….

### BUG-211 · `cyclic_path_detector` · Quiz printed FIR/IIR before the answer

- **Severity:** functional (quiz gives the answer away)
- **Steps:** Mode → Quiz; look at the impulse-response plot before clicking 0/1/2/3.
- **Expected:** nothing on screen states whether the diagram is cyclic until the student answers (the backend already withholds the cycle highlight).
- **Actual:** plot title "Impulse Response h[n] — FIR (Finite)" plus an "FIR (Finite)" badge: for every FIR question that means "0 cycles".
- **Fix:** the title suffix and badge are omitted while a quiz question is unanswered; both return after answering and in Explore mode. Test in `backend/tests/test_cyclic_path_presets.py` (fails on the old code). Browser: pre-answer title "Impulse Response h[n]", no badge; after answering "… — FIR (Finite)".

### BUG-212 · `cyclic_path_detector` · "New Question" button text 2.7:1

- **Severity:** visual
- **Steps:** Quiz mode → answer a question → New Question button.
- **Actual:** tangerine text on a 10 % tangerine wash, contrast 2.71.
- **Fix:** solid tangerine with paper text, like the other quiz "next" buttons (DT/CT comparator, pole behaviour). Browser: no contrast findings.

### BUG-213 · `cascade_parallel` · Pole/residue expressions printed with wrong precedence, double minus, and overflowing blocks

- **Severity:** wrong maths (as displayed)
- **Steps:** a₁ = 1, a₂ = −0.5 (complex poles) or a₁ = −1.2 (negative pole) → Decompose → step through.
- **Expected:** each displayed expression equals H(z) = 1/(1 − a₁z⁻¹ − a₂z⁻²).
- **Actual:** step 2 "1/(1 - 0.5000 + 0.5000j z⁻¹)", step 3 "0.5000 - 0.5000j/(…)", step 4 "0.5000 - 0.5000j·(…)ⁿ" — by precedence different expressions; negative poles "1/(1--0.600z⁻¹)"; complex labels overflowed the cascade blocks (text x 55–195 in a 70–180 box) and parallel blocks (66–258 in 92–232).
- **Fix:** precedence-safe formatting in the step text (complex values bracketed, negative reals fold into the operator). Diagram blocks show the symbolic section (1/(1-p₁z⁻¹), A₁/(1-p₁z⁻¹)) with the value as a caption (p₁ = 0.500+0.500j, Mode 1 · A₁ = …). Test `backend/tests/test_cascade_parallel_step_text.py` parses every displayed equation and evaluates it against H(z) at a test point and against the h[n] recursion (complex cases fail on the old code). Browser: all 8 labels inside their blocks at the complex case.

### BUG-214 · `cascade_parallel` · Repeated pole: wrong H(z) in step 3 and a parallel diagram summing to 2/(1 − pz⁻¹)

- **Severity:** wrong maths
- **Steps:** a₁ = 1, a₂ = −0.25 (or a₁ = −1.2, a₂ = −0.36) → Decompose → step 3; look at the Parallel diagram.
- **Expected:** H(z) = 1/(1 − pz⁻¹)² = z²/(z − p)² = 1/(1 − pz⁻¹) + pz⁻¹/(1 − pz⁻¹)² (modes pⁿ and n·pⁿ).
- **Actual:** step 3 said H(z) = z/(z − p)² (that is the transform of n·pⁿ⁻¹); the parallel diagram showed 1.000/(1 − pz⁻¹) in both branches, i.e. 2/(1 − pz⁻¹). The plots were right.
- **Fix:** step 3 prints z²/(z − p)² and the squared partial fraction; the diagram's repeated branch shows 1/(1-pz⁻¹) (Mode 1 · pⁿ) and pz⁻¹/(1-pz⁻¹)² (Mode 2 · n·pⁿ). Repeated cases added to `backend/tests/test_cascade_parallel_step_text.py` (step 3 fails on the old code).

### BUG-215 · `cascade_parallel` · Pole-type and stability pills in dark-theme pastels (1.8–2.7:1)

- **Severity:** visual
- **Steps:** any pole configuration; look at the Type / STABLE pills.
- **Actual:** "Repeated" #cf9e3a at 1.76:1, "STABLE" #5c9c72 at 2.21:1 (all five pastel variants below 3).
- **Fix:** paper text palette (plum, deep ochre, deep tangerine, forest, brick) on 12 % washes. Browser: no contrast findings for real-distinct, complex, repeated, stable and unstable cases.

### BUG-216 · `fundamental_modes` · Reconstruct target kept its original length when Samples changed

- **Severity:** functional
- **Steps:** Mode → Reconstruct (Samples 25) → Samples → 50.
- **Expected:** the mystery signal Σ Aₖ·pₖⁿ shown and scored over all 50 samples.
- **Actual:** target stopped at n = 24 (25 of 50 points); the RMS score ignored n ≥ 25. Lowering Samples and starting a New Challenge left a 10-sample target for good.
- **Fix:** the target is re-evaluated from the stored challenge poles/weights at the current sample count. Test `backend/tests/test_fundamental_modes_target_length.py` (fails on the old code). Browser: 25 → 50 target points after the change.

### BUG-217 · `ct_impulse_response` · Lowering Max Terms left more terms than the maximum

- **Severity:** functional (minor)
- **Steps:** Add Term ×10 (Max Terms 10) → Max Terms → 5.
- **Expected:** the build clamps to 5 terms.
- **Actual:** "10 / 5 terms"; the plot kept S₁…S₁₀ and Remove Term counted down from 10.
- **Fix:** Max Terms clamps the built count. Test `backend/tests/test_ct_impulse_response_controls.py` (fails on the old code).

### BUG-218 · `ct_impulse_response` · Individual-term legend printed "Tₖ" for every k ≥ 2

- **Severity:** visual (wrong labels)
- **Steps:** Add Term ×4 → Show Individual Terms.
- **Actual:** legend "T₀ = 1, T₁ = pt, Tₖ = (pt)^2/2!, Tₖ = (pt)^3/3!" — a literal subscript k.
- **Fix:** real index digits and exponents: T₂ = (pt)²/2!, T₁₁ = (pt)¹¹/11!. Test in `backend/tests/test_ct_impulse_response_controls.py` (fails on the old code).

### BUG-219 · `ct_impulse_response` · Description said the partial sums diverge for p > 0

- **Severity:** wrong maths (text)
- **Steps:** read the sim description; set p = 2, add 20 terms.
- **Expected:** e^{pt} = Σ (pt)ᵏ/k! converges for every p and t; for p > 0 it is the *response* that grows.
- **Actual:** "Watch partial sums converge … for stable poles (p < 0) and diverge for unstable poles (p > 0)". The sim itself shows max error 9.0e-6 at p = 2 with 20 terms.
- **Fix:** catalog description: the series converges for every p, to a decaying exponential for p < 0 and a growing one for p > 0.

### BUG-220 · `complex_poles_modes` · Taylor legend printed the polynomial degree as the term count

- **Severity:** visual (wrong labels)
- **Steps:** b = 0 → Taylor Terms 5 (or 15); read the Taylor plot legend.
- **Expected:** the last curve is the 5-term partial sum of sin(ω₀t) (degree 9).
- **Actual:** legend "N=1, N=3, N=5, N=9 terms" for Taylor Terms = 5 and "… N=29 terms" for 15 — the exponent 2k+1 labelled as a count.
- **Fix:** "k+1 terms (degree 2k+1)", e.g. "5 terms (degree 9)". Test `backend/tests/test_complex_poles_modes_labels.py` checks the label and that the curve equals the 5-term Maclaurin sum (label assertion fails on the old code).

### BUG-221 · `complex_poles_modes` · Pole annotations "s₁ = -0.00+3.16j" and "+0.00j" on real poles

- **Severity:** visual
- **Steps:** b = 0 (undamped) → s-plane plot; b = 10 (overdamped).
- **Actual:** "s₁ = -0.00+3.16j" (σ = −0.0) and real poles "s₁ = -1.13+0.00j", while the info panel next to it was already clean.
- **Fix:** round, then normalise −0.0; real poles print without an imaginary part. Test in `backend/tests/test_complex_poles_modes_labels.py` (fails on the old code). Browser: "s₁ = 0.00+10.00j" at b = 0.

### BUG-222 · shared SimulationViewer header (seen in `complex_poles_modes`) · Hub sims overflow the header on phones

- **Severity:** visual (mobile)
- **Steps:** any hub-connected sim (Push to Hub + "Hub Synced" badge + Share) at 320 or 375 px.
- **Expected:** no horizontal scroll.
- **Actual:** page scrollWidth 385 at both widths: the breadcrumb (80 px) and ~270 px of actions were forced onto one non-wrapping row (my earlier mobile header rule), pushing Share to x = 386.
- **Fix:** the header bar wraps; actions keep right alignment and drop to a second row only when they don't fit. Browser: scrollWidth = viewport at 320/375 for complex_poles_modes and root_locus; Share-only headers (rc_lowpass_filter) stay on one row; one row again at 768.

### BUG-223 · `z_transform_properties` · Literal "X₁(z)" and "ROC₁" shown in the signal cards and ROC legend

- **Severity:** visual
- **Steps:** open the sim; read the Signal 1/Signal 2 cards and the z-plane ROC legend.
- **Actual:** "X₁(z) = z/(z−1)", "ROC₁: …" — JSX text children do not process escape sequences (only JS string literals do).
- **Fix:** the real characters ₁/₂. Browser: "X₁(z) = z/(z−1)", no literal escapes left in the viewer. A scan of all components found the same pattern in nyquist_stability (−, ⏪/⏩ buttons) and state_space_analyzer (ω, ζ headers, ⚠) — handled at those sims.

### BUG-224 · `z_transform_properties` · [1, 2, 1] drawn without its double pole at the origin

- **Severity:** wrong maths (z-plane)
- **Steps:** Signal x₁[n] → [1, 2, 1]; look at the z-plane.
- **Expected:** X(z) = 1 + 2z⁻¹ + z⁻² = (z + 1)²/z²: double zero at −1 **and** double pole at 0 (the reason its ROC is z ≠ 0).
- **Actual:** only the double zero; the card next to it said "ROC: z ≠ 0" with nothing at the origin.
- **Fix:** the double pole is added. Test `backend/tests/test_z_transform_properties_pz.py` checks every library signal's plotted poles/zeros against the roots of an independently written X(z) (only [1, 2, 1] fails on the old code). Browser: "x₁ poles: (0,0) (0,0)".

### BUG-225 · `z_transform_properties` · "Z-Domain:" label 2.9:1

- **Severity:** visual
- **Actual:** 12 px uppercase tangerine (--accent) on the result card's tangerine wash, 2.88:1, in every property view.
- **Fix:** --accent-deep. Browser: no contrast findings.

### BUG-226 · `z_transform_roc` · Repeated poles inverted as simple poles

- **Severity:** wrong maths
- **Steps:** Signal Family → Second-order, Pole 1 = Pole 2 = 0.5 (or Custom with den 1, -1, 0.25); ROC causal.
- **Expected:** H(z) = 1/(1 − 0.5z⁻¹)² → x[n] = (n + 1)(0.5)ⁿ = 1, 1, 0.75, 0.5, …
- **Actual:** 1, 0.5, 0.25, … — residuez returns r/(1 − pz⁻¹)ᵐ terms for a repeated pole and every one was inverted as r·pⁿ.
- **Fix:** the m-th term inverts to C(n+m−1, m−1)·pⁿ (right-sided) or −C(n+m−1, m−1)·pⁿ (left-sided). Test `backend/tests/test_z_transform_roc_inverse.py` compares against an lfilter oracle (time-reversed for anti-causal ROCs): double/triple-pole cases fail on the old code, simple-pole controls pass on both.

### BUG-227 · `z_transform_roc` · Direct (FIR) term of an improper H(z) dropped from x[n]

- **Severity:** wrong maths
- **Steps:** Custom Rational, numerator 1, 2, 3, denominator 1, -0.5, causal ROC.
- **Expected:** x[n] = 1, 2.5, 4.25, 2.125, … (impulse response).
- **Actual:** 17, 8.5, 4.25, … — residuez returns k = [−16, −6] and k was discarded; a pole-free H(z) (denominator 1) plotted nothing at all.
- **Fix:** kᵢ·δ[n − i] added for any ROC; pole-free H(z) is its own FIR sequence. Tests in `backend/tests/test_z_transform_roc_inverse.py` with an oracle independent of residuez (polynomial division + lfilter, time-reversed for anti-causal): 4 improper cases fail without the fix.

### BUG-228 · `z_transform_roc` · Convergence panel's H(z₀) evaluated in powers of z instead of z⁻¹

- **Severity:** wrong maths
- **Steps:** Show Convergence (default a = 0.7, causal).
- **Expected:** the partial sums approach H(e^{jπ/4}) = 1/(1 − 0.7e^{−jπ/4}) = 1.010 − 0.990j.
- **Actual:** target drawn at 0.014 − 1.414j = 1/(z₀ − 0.7): np.polyval on coefficients stored in powers of z⁻¹ (only right when num and den have equal length). The partial sums visibly converged somewhere else (1.038 − 0.961j after 10 terms).
- **Fix:** evaluate Σ b_k w^k / Σ a_k w^k at w = 1/z₀. Test `backend/tests/test_z_transform_roc_convergence.py` (right-sided, left-sided, improper custom; all fail on the old code).

### BUG-229 · `z_transform_roc` · No partial sums for left-sided sequences in the convergence panel

- **Severity:** functional (wrong/empty plot)
- **Steps:** Signal Family → Left-sided, a = 1.5 (ROC |z| < 1.5 contains z₀ = e^{jπ/4}) → Show Convergence.
- **Expected:** partial sums of Σ x[n]z₀⁻ⁿ approaching H(z₀).
- **Actual:** title "(z₀ in ROC)" with no partial-sum trace — only n ≥ 0 was summed.
- **Fix:** symmetric partial sums S_K = Σ_{|n|<K} x[n]z₀⁻ⁿ (identical to the old series for right-sided sequences), capped at the computed samples. Tests in `backend/tests/test_z_transform_roc_convergence.py` (left-sided case fails on the old code). Browser: left-sided sums end at −0.070 − 0.921j after 10 terms, heading to H(z₀) = −0.054 − 0.940j.

### BUG-230 · `z_transform_roc` · ROC Region selector shown for families that ignore it

- **Severity:** functional (inert control)
- **Steps:** Signal Family → Right-sided (or Left-sided); ROC Region → Anti-causal.
- **Expected:** either the ROC changes or the control is not offered.
- **Actual:** nothing changes — the backend forces causal/anti-causal for these families — but the selector stays visible and keeps the chosen value.
- **Fix:** `visible_when` limits the selector to two-sided, second-order, damped sinusoid and custom families. Test `backend/tests/test_z_transform_roc_controls.py` asserts the selector is visible exactly for the families where the selection changes the ROC (fails on the old catalog). Browser: hidden for right/left-sided, shown for two-sided/custom.

### BUG-231 · `z_transform_roc` · Annular ROC spanned min..max pole radius, containing poles

- **Severity:** wrong maths
- **Steps:** Custom Rational, denominator 1, -1.5, 0.56, -0.06 (poles 1.0, 0.3, 0.2) → ROC Region → Annular.
- **Expected:** an ROC is bounded by poles and contains none: 0.2 < |z| < 0.3 or 0.3 < |z| < 1.
- **Actual:** "ROC: 0.2 < |z| < 1" — the pole at 0.3 inside the region of convergence.
- **Fix:** the annulus is a ring between adjacent pole radii, preferring the one that contains |z| = 1 (the stable two-sided system), else the innermost. Two radii (every built-in family): unchanged. Test in `backend/tests/test_z_transform_roc_controls.py` (fails on the old code). Browser: poles 2, 0.5, 0.2 → "0.5 < |z| < 2, Two-sided, Stable", right-sided part n ≥ 0 from 0.2/0.5 and left-sided from 2.

### BUG-232 · `inverse_z_transform` · Partial-fraction method wrong on the "Repeated Pole" preset (disagreed with the sim's own Methods B and C)

- **Severity:** wrong maths
- **Steps:** Example H(z) → Repeated Pole (z²/(z − 0.5)²) → Show All; switch between A/B/C.
- **Expected:** h[n] = (n + 1)(0.5)ⁿ = 1, 1, 0.75, 0.5, 0.3125 — what Long Division (B) and Power Series (C) displayed.
- **Actual:** Method A plotted 1, 0.5, 0.25, … and assembled "h[n] = −0·(0.5)ⁿ·u[n] + 1·(0.5)ⁿ·u[n]"; step 2 showed both terms as first-order and step 3 matched them to R·pⁿ.
- **Fix:** residuez's m-th term for a repeated pole is R/(1 − p·z⁻¹)ᵐ ↔ R·C(n+m−1, m−1)·pⁿ (or −… u[−n−1] anti-causal); steps 2–4 name the squared term and the (n+1) factor, and the residue hint uses (1 − p·z⁻¹)ᴹ. Test `backend/tests/test_inverse_z_transform_methods.py`: every preset × causal/anti-causal against an independent lfilter/polynomial-division oracle, plus A = B = C for causal ROCs (repeated-pole cases fail on the old code). Browser: A shows 1, 1, 0.75, 0.5, 0.3125; step 4 "1·(n+1)·(0.5)ⁿ·u[n]".

### BUG-233 · `inverse_z_transform` · Step text: unbracketed complex values, "1 − -0.3·z⁻¹", "+ -6.667", "-0"

- **Severity:** wrong maths (as displayed)
- **Steps:** Complex Poles preset → Show All; Standard PFE preset; Repeated Pole preset.
- **Expected:** each displayed expression equals the factorisation / H(z).
- **Actual:** "H(z) = -1 − 1j / (1 − 0.5 + 0.5j·z⁻¹) + …" and "h[n] = -1 − 1j·(0.5 + 0.5j)ⁿ…" (by precedence different expressions); "D(z) = (z − -0.3)…", "4.167 / (1 − -0.3·z⁻¹) + … + -6.667"; "H(z) = (z) / (z^2 + -1.3z + 0.4)"; residue "-0"; direct terms "z⁻1".
- **Fix:** precedence-safe formatting (complex values bracketed, negative reals folded into the operator, sign-aware sums, real superscripts), negative zero cleaned, polynomial signs normalised. Tests in `backend/tests/test_inverse_z_transform_methods.py` evaluate the displayed D(z) and H(z) at a test point for every preset (complex preset fails on the old code) and reject "+ -" / "-0".

### BUG-234 · `inverse_z_transform` · Assembled h[n] (step 4) left out the direct terms listed in step 2

- **Severity:** wrong maths (as displayed)
- **Steps:** Standard PFE (or Complex Poles) → Show All; compare step 2 and step 4.
- **Expected:** step 2's direct term k·z⁻ᵏ appears in h[n] as k·δ[n−k].
- **Actual:** Standard PFE: step 2 "… − 6.667", step 4 "h[n] = 4.167·(−0.3)ⁿ·u[n] + 2.5·(0.5)ⁿ·u[n]" — evaluates to h[0] = 6.667 while the plot (correctly) shows 0. Complex Poles lost its "+ 2" the same way.
- **Fix:** step 4 includes k·δ[n−k]. Test in `backend/tests/test_inverse_z_transform_methods.py` evaluates the step-4 formula at every n and compares with the plotted sequence for all presets × causal/anti-causal/custom ROC (the two presets with direct terms fail on the old code).

### BUG-235 · `inverse_z_transform` · ROC shading painted |z| > r as a solid disc (covering |z| < r)

- **Severity:** wrong maths (z-plane)
- **Steps:** any preset, ROC Specification → Causal (or Custom with a mixed ROC); look at the Pole-Zero Map shading.
- **Expected:** shading only where the transform converges: |z| > 0.8 for example 1, the ring 0.5 < |z| < 2 for the mixed preset.
- **Actual:** `_annular_shape` ignored its inner radius: a filled disc of radius 2 covered the origin and every pole; custom rings were drawn as full discs.
- **Fix:** rings are drawn as a path (outer circle + reversed inner circle, a hole under the nonzero rule); discs stay discs. Test `backend/tests/test_inverse_z_transform_roc_shading.py` does a winding-number point-in-shape check (causal and mixed cases fail on the old code). Browser: SVG isPointInFill — causal: origin and |z| = 0.6 unshaded, 0.9 and 1.2 shaded; anti-causal disc unchanged.

### BUG-236 · `inverse_z_transform` · Quiz answers (the residues) shown in the info badge

- **Severity:** functional (quiz gives the answer away)
- **Steps:** Mode → Quiz → Start Quiz.
- **Expected:** "Guess the residue for each pole" with the residues hidden until Check Answers.
- **Actual:** the badge directly above read "Residues R1=-3.3333, R2=3.3333".
- **Fix:** the badge shows "hidden until answers are checked" while a quiz is unanswered. Browser: hidden when active and after New Quiz; shown after Check Answers (both rows marked correct) and in Solve mode.

### BUG-237 · `inverse_z_transform` · Dark-theme pastels on badges, pair tags and ROC toggles (1.45–2.4:1)

- **Severity:** visual
- **Steps:** any preset; Show All; ROC Specification → Custom.
- **Actual:** pole-type/stability pills, Causal/Anti-causal pair tags (1.45:1) and the per-pole ROC toggle buttons (2.36 / 1.79:1) kept the old dark-theme pastels (#5c9c72, #7fa3c9, #cf9e3a, …).
- **Fix:** paper text palette (forest, navy, plum, deep ochre, deep tangerine, brick) on light washes. Browser: no contrast findings in causal, anti-causal, custom ROC and quiz views.

### BUG-238 · `dt_system_representations` · Concept-map nodes truncated mid-term into different expressions

- **Severity:** wrong maths (as displayed)
- **Steps:** System Preset → Second-order; read the H(R) and H(z) nodes of the conversion map.
- **Expected:** H(R) = 1/(1 − 6/5R + 0.64R²), shortened visibly if it doesn't fit.
- **Actual:** "(1)/(1 − 6/5R + 0)" and "(1)/(1 − 6/5z⁻¹ +)" — substring(0, 12) cut inside "0.64R²" and the bracket was closed after it, with no ellipsis; FIR nodes cut at 20 chars silently.
- **Fix:** shortening cuts at a term boundary and marks it: "(1)/(1 − 6/5R …)", "y[n] = x[n] + 6/5·y[n−1] …". Browser: second-order, moving-average and leaky-integrator nodes checked.

### BUG-239 · `dt_system_representations` · Fractional coefficients written against the variable: "1/3R" = 1/(3R)?

- **Severity:** wrong maths (as displayed)
- **Steps:** Moving Average (3), Leaky Integrator, Second-order, Two-tap FIR presets; read H(R), H(z).
- **Expected:** H(R) = 1/3 + 1/3·R + 1/3·R², i.e. (1/3)R.
- **Actual:** "1/3 + 1/3R + 1/3R²", "1 − 9/10z⁻¹", "1 + 1/2R²" — by ordinary precedence 1/(3R), 9/(10z⁻¹), ….
- **Fix:** a dot after fractional coefficients ("1/3·R", "9/10·z⁻¹"). Test `backend/tests/test_dt_system_representations_text.py` evaluates the displayed H(R) and H(z) for every preset (implicit product binding tighter than "/") against b/a, and checks h[n] against lfilter (4 presets fail on the old text).

### BUG-240 · `dt_system_representations` · Direct Form II text contradicted the diagram's feedback signs

- **Severity:** wrong maths (as displayed)
- **Steps:** Second-order preset → click the Diff Eq → Block Diagram arrow.
- **Expected:** text and diagram agree: feedback gains +6/5 and −0.64 (−aₖ), as drawn.
- **Actual:** "Feedback taps (a): ['-6/5', '0.64']" — the opposite signs, as a Python list repr — and "max(M, N−1) delay elements" with M, N never defined.
- **Fix:** "Feedforward gains b₀…: 1", "Feedback gains −a₁…: 6/5, −16/25", "Shared delay line: max(0, 2) = 2 delay elements". Test in `backend/tests/test_dt_system_representations_text.py` (fails on the old text for every preset).

### BUG-241 · `dt_system_representations` · Challenge mode plotted the hidden answers

- **Severity:** functional (challenge gives the answer away)
- **Steps:** Mode → Challenge, e.g. "Given the Block Diagram representation, derive the H(R)".
- **Expected:** only the given representation visible until Reveal Answer.
- **Actual:** the cards showed "?" for h[n], H(R), H(z) and the difference equation, while the plots below showed the full impulse response h[n] and the pole-zero map (poles/zeros fix H up to a gain).
- **Fix:** during an unrevealed challenge the h[n] plot appears only when h[n] is the given representation, and the pole-zero map is withheld; both return on Reveal and in Explore. Test in `backend/tests/test_dt_system_representations_text.py` (fails on the old code). Browser: given h[n] → only the h[n] plot; given H(R) → no plots; revealed → both.

### BUG-242 · `dt_system_representations` · FIR/IIR pill, H(R)/H(z) label colours below 3:1

- **Severity:** visual
- **Actual:** "IIR" pill #9278bd at 2.37:1; the H(R)/H(z) node colours (#dc6a2a, #b5810f) used as text in the challenge prompt and node labels at ~2.9:1; "MARGINALLY STABLE" in #b5810f.
- **Fix:** deep tangerine / deep ochre / plum (same hues). Browser: no contrast findings for FIR, IIR, marginal presets and three challenges.

### BUG-243 · `laplace_roc` · Repeated poles inverted as simple poles

- **Severity:** wrong maths
- **Steps:** Signal Type → Custom Rational, numerator 1, denominator 1, 2, 1 (H(s) = 1/(s + 1)²), causal ROC.
- **Expected:** x(t) = t·e^(−t)u(t): 0, 0.368, 0.271 at t = 0, 1, 2.
- **Actual:** 0.99, 0.371, 0.136 — e^(−t)u(t): residue's r/(s − p)² term was inverted as r·e^(pt).
- **Fix:** the m-th term of a repeated pole inverts to r·t^(m−1)/(m−1)!·e^(pt). Test `backend/tests/test_laplace_roc_inverse.py` compares with scipy.signal.impulse (state space; anti-causal via x(−t) ↔ X(−s)): double/triple-pole cases fail on the old code, simple-pole controls pass on both. Benchmarks: 25/25, 0 of 12,568 values differ (TR01 uses a simple pole).

### BUG-244 · `laplace_roc` · Pole sliders and ROC selector shown for families that ignore them

- **Severity:** functional (inert controls)
- **Steps:** Signal Type → Custom Rational (pole sliders visible); Second-order (Pole 2 sliders visible); Right-sided / Two-sided (ROC Region visible).
- **Expected:** a control is offered only where it changes the system.
- **Actual:** Custom showed Pole 1 (Re/Im) and Pole 2 (Im) although it reads only the coefficients; Second-order showed Pole 2 (Re/Im) although it builds the conjugate pair from pole 1; Pole 2 (Im) was read by no family; the ROC selector was forced for right/left/two-sided.
- **Fix:** catalog `visible_when` per family; Pole 2 (Im) removed. Test `backend/tests/test_laplace_roc_controls.py`: each control is visible exactly where changing it changes poles/H(s)/ROC (fails on the old catalog). Browser: Custom → ROC Region only; Second-order → Pole 1 (Re/Im) + ROC; Two-sided → Pole 1/2 (Re).

### BUG-246 · `laplace_roc` · Second-order with ω = 0 collapsed to a single pole

- **Severity:** wrong maths
- **Steps:** Signal Type → Second-order, Pole 1 (Im) → 0.
- **Expected:** the ω → 0 limit of H(s) = 1/((s − σ)² + ω²): the double pole 1/(s − σ)², x(t) = t·e^(σt)u(t) (the code's own comment said "two real poles at same location").
- **Actual:** H(s) = 1/(s − σ) with x(t) = e^(σt)u(t) — a jump from ≈ t·e^(σt) at ω = 0.1 to e^(σt) at ω = 0; H(s) and title showed the first-order system.
- **Fix:** double pole, H(s) "1 / (s + 1)²", title "t·e^(σt) u(t)" (or "−t·e^(σt) u(−t)" anti-causal). Test in `backend/tests/test_laplace_roc_inverse.py`: ω = 0 equals ω = 10⁻⁴ and the impulse oracle, both ROCs (fails on the old code).

### BUG-245 · `laplace_roc` · Time-plot titles gave different signals than plotted

- **Severity:** wrong maths (as displayed)
- **Steps:** Second-order σ = −1, ω = 2 (causal, then anti-causal ROC); Two-sided with poles −1 and 1.
- **Expected:** titles equal the plotted x(t): (1/ω)·e^(σt)·sin(ωt)·u(t) (or −…·u(−t)), and e^(−t)u(t) + e^(t)u(−t).
- **Actual:** "x(t) = e^(-1t)cos(2t) u(t)" — cos, no 1/ω, and still u(t) under the anti-causal ROC; two-sided "+ (−e^(1t))u(−t)", a negative left lobe, while the plot (after BUG-095) correctly has a positive one, and p₁/p₂ taken in slider order instead of left/right.
- **Fix:** titles derived from the actual partial fractions and ROC. Test `backend/tests/test_laplace_roc_titles.py` evaluates each title at every sample and compares with the plotted x(t) (4 cases fail on the old code).

### BUG-247 · `laplace_roc` · Strip ROC spanned min..max pole real part, containing poles

- **Severity:** wrong maths
- **Steps:** Custom Rational, denominator 1, 2, -5, -6 (poles −3, −1, 2) → ROC Region → Strip.
- **Expected:** a strip between adjacent pole real parts (−3 < Re(s) < −1 or −1 < Re(s) < 2).
- **Actual:** −3 < Re(s) < 2 with the pole at −1 inside the ROC.
- **Fix:** strip between adjacent real parts, preferring the one containing the jω axis (stable two-sided), else the leftmost; two distinct real parts unchanged. Test in `backend/tests/test_laplace_roc_controls.py` (fails on the old code). Benchmarks 25/25, 0 of 12,568 differ.

### BUG-248 · `ivt_fvt_visualizer` · "lim sX(s)" cards showed sX(100) and sX(0.01), not the limits

- **Severity:** wrong maths (as displayed)
- **Steps:** any signal; read the Initial/Final Value Theorem cards.
- **Expected:** lim sX(s) = x(0⁺) and lim sX(s) = x(∞) exactly where the theorems hold (that is the point of the cards).
- **Actual:** "x(0⁺) 1.0000 | lim sX(s), s→∞ 0.9901 ✓ VALID" and "x(∞) 0.0 | lim s→0 0.0099" — the values at the slider ends labelled as limits (damped oscillation: 0.9941 / 0.0006).
- **Fix:** sX(s) is rational (error O(1/s)), so it is evaluated at s = 10⁹ / 10⁻⁹, where the 4-decimal value is the limit: 1.0000 / 0.0000. Test `backend/tests/test_ivt_fvt_limits.py` asserts lim = x(0⁺), lim = x(∞) for every valid signal (all fail on the old code). Browser: cards read 1.0000 / 0.0000.

### BUG-249 · `ivt_fvt_visualizer` · Outside the ROC: a 300-digit "sX(s)" and a meaningless "analytical" value

- **Severity:** wrong maths / visual
- **Steps:** Enable Failure Mode (e^t u(t), ROC Re(s) > 1) → log₁₀(s) = −2.
- **Expected:** the Laplace integral diverges for s ≤ 1; X(s) does not exist there.
- **Actual:** product-plot title "sX(s) = 1077726990037166137032614989…" (300 digits); card "sX(s) 1.0777e+299 | analytical −0.0101" (s/(s−1) evaluated outside its ROC).
- **Fix:** each signal carries its ROC abscissa; outside it the card shows "sX(s) diverges, ROC Re(s) > 1", the title "diverges (s outside ROC Re(s) > 1)", the annotation "Area diverges". Test in `backend/tests/test_ivt_fvt_limits.py` (fails on the old code). Browser: s = 0.01 → "diverges / ROC Re(s) > 1"; s = 10 → 1.1111 = 10/9.

### BUG-250 · `ivt_fvt_visualizer` · Numerical sX(s) disagreed with the analytic value for oscillating / near-ROC signals

- **Severity:** wrong maths (numerical)
- **Steps:** Failure Mode with Damped Oscillation (cos 3t) → log₁₀(s) = −2; Failure Mode e^t → log₁₀(s) = 0.2; any signal at log₁₀(s) = 2.
- **Expected:** the area of x(t)·s·e^(−st) equals sX(s) to the 4 decimals shown.
- **Actual:** cos(3t) at s = 0.01: 0.0045 vs 0.0000 (exact 1.1e-5); e^t at s = 1.585: 2.7080 vs 2.7097; s = 100: 0.9942 vs 0.9941 — the integral reused the 2 × 500-point display grid (0.7 s steps over 700 s for a 2.1 s period; too short for e^((1−s)t)).
- **Fix:** separate integration grid: 2000 points over the kernel's first 10 time constants, then ≤ 0.02 s steps to where x(t)e^(−st) has decayed by e^(−20) (capped at 700 s). Test in `backend/tests/test_ivt_fvt_limits.py` sweeps log₁₀(s) = −2…2 for all six signals (agreement < 5e-5; 4 fail on the old code). Plots unchanged.

### BUG-251 · `laplace_properties` · "S-Domain:" label 2.9:1

- **Severity:** visual
- **Actual:** 12 px uppercase --accent on the result card's tangerine wash, 2.88:1, in every property view (same as BUG-225 in the z-domain twin).
- **Fix:** --accent-deep. Browser: no contrast findings.

### BUG-252 · `resonance_anatomy` · Undamped system labelled with a finite "Peak = 750.625"

- **Severity:** wrong maths (as displayed)
- **Steps:** Damping (B) → 0 (K = 25, M = 1).
- **Expected:** at ζ = 0, |H(jω₀)| is infinite.
- **Actual:** dotted marker "Peak = 750.625" (the grid sample nearest ω₀) and "Poles: s = -0.0 ± j5.0"; for ζ > 0 the marker also used the nearest grid sample rather than |H(jω_peak)|.
- **Fix:** undamped → "ω_peak = 5.000 rad/s (|H| → ∞, undamped)" and no finite marker; otherwise the exact K/√((K − Mω²)² + (Bω)²) at ω_peak (2.552 = 1/(2ζ√(1−ζ²)) at ζ = 0.2); −0.0 normalised. Test `backend/tests/test_resonance_anatomy_peak.py` (both cases fail on the old code).

### BUG-253 · `eigenfunction_tester` · Every complex exponential called an eigenfunction, even outside the ROC

- **Severity:** wrong maths (concept)
- **Steps:** LTI System → Unstable 1/(s − 1), Test Signal → e^(−t); or Integrator with e^(−t) / e^(jt); Quiz mode.
- **Expected:** e^(st) is an eigenfunction of the causal system only for s in the ROC Re(s) > max Re(p): for 1/(s − 1), y(t) = e^(−t)∫₀^∞ e^(2τ)dτ diverges.
- **Actual:** "✓ e⁻ᵗ IS an eigenfunction … λ = H(s) = −0.5000" with y(t) = −0.5·e^(−t) plotted; same for the integrator; the quiz key marked these "yes"; the description said "eigenfunctions of ALL LTI systems".
- **Fix:** one condition (not a pole, Re(s) > max Re(p)) drives the verdict, plots and quiz key; outside the ROC the banner explains the divergence and H(s) as analytic continuation; description qualified. Test `backend/tests/test_eigenfunction_roc.py` (11 system/signal cases + quiz key; out-of-ROC cases fail on the old code).

### BUG-254 · `vector_freq_response` · H(s) expression box did nothing (400 "Unknown action")

- **Severity:** functional
- **Steps:** type 3(s+2)/(s+4) in the H(s) box → Apply (or Enter / blur).
- **Expected:** the system becomes 3(s+2)/(s+4): zero −2, pole −4.
- **Actual:** nothing changed; every Apply POSTed /execute → 400 Bad Request (network log). main.py dispatches custom actions to `handle_action`; this simulator named its handler `execute`.
- **Fix:** renamed to `handle_action` (`execute` kept as an alias). A scan of all 57 simulators found no other one whose viewer sends actions without a `handle_action`. Test `backend/tests/test_vector_freq_response_expression.py` posts the action through the real /execute route (400 on the old code). Browser: 3(s+2)/(s+4) → Zero −2, Pole −4; 1/(s(s+1)) → poles 0, −1.

### BUG-255 · shared `core/tf_parser` (vector_freq_response, root_locus) · Expression parser mis-read and silently truncated input

- **Severity:** wrong maths
- **Steps:** vector_freq_response H(s) box (after BUG-254) or root_locus expression input: (s²+1)/(s+1)^2; s^; (s+1; s^2.5; abc; s/0.
- **Expected:** (s+1)^2 = s² + 2s + 1; malformed input rejected with a message.
- **Actual:** (s+1)^2 → s (denominator "1, 0"); "(s+1" → s; "s^", "s+" → s; "s^2.5" → 0.5s²; "1/(s-)" → 1/s; "abc" → 1; "s/0" accepted with a zero denominator.
- **Fix:** each side of the top-level '/' parsed with sympy (character whitelist, balanced parentheses, one '/', implicit products like 2(s+1), s(s+2)) and required to be a polynomial in s with whole-number powers; zero denominator rejected. Test `backend/tests/test_tf_parser.py`: 20 valid textbook forms give exactly the old coefficient strings (except the corrected (s+1)^2) and 15 malformed inputs raise (16 fail on the old parser). 116 root_locus/vector_freq_response tests pass; benchmarks 25/25, 0 of 12,568 differ. Browser: zeros ±j, double pole −1; "Parse error: Unbalanced parentheses".

### BUG-256 · `vector_freq_response` · H(s) input row overflowed 320px screens

- **Severity:** visual (mobile)
- **Steps:** open at 320 px width.
- **Actual:** page scrollWidth 367: `.vfr-tf-input-area { min-width: 280px }` plus banner padding, and the <input>'s intrinsic ~20ch width setting the row's min-content; the Apply button sat at x = 367.
- **Fix:** ≤768px: input area and row min-width 0, input width 0 + flex 1, smaller banner padding. Browser: scrollWidth = viewport at 320/375/768; input 133/188/581 px, Apply inside the banner.

### BUG-257 · `vector_freq_response` · Preset badge 2.7:1

- **Severity:** visual
- **Actual:** 12px tangerine (--primary-color) on its tangerine wash, 2.71:1 ("Complex System").
- **Fix:** --accent-deep. Browser: no contrast findings for single pole, complex and custom.

### BUG-258 · `audio_freq_response` · Square test signal aliased: spurious spectral lines between the odd harmonics

- **Severity:** wrong maths (spectrum)
- **Steps:** Test Signal → Square; open Time Domain & Spectrum.
- **Expected:** lines only at odd multiples of 440 Hz, amplitude 4/(kπ).
- **Actual:** sign(sin(2π·440t)) sampled at 16 kHz folds every harmonic above 8 kHz into the band: extra lines at 280, 600, 1160, 1480, 2040 Hz … (37·440 = 16280 → 280 Hz); near 7.5 kHz the aliases (0.033) were as strong as the true harmonics (0.037).
- **Fix:** band-limited square (4/π)·Σ sin(2πkf₀t)/k over odd k with kf₀ < fs/2 — what an ideal anti-alias filter + sampler produces (no oversampling needed: the signal is defined at the audio rate). Test `backend/tests/test_audio_freq_square.py`: energy only at odd harmonics, fundamental 4/π (fails on the old code).

### BUG-259 · `audio_freq_response` · Copied hand parser mis-read valid H(s) expressions

- **Severity:** wrong maths
- **Steps:** H(s) box → 3(s+2)/(s+4) → Apply (also 1/(s(s+1)), (s²+1)/(s+1)^2, s^, (s+1, abc).
- **Expected:** zero −2, pole −4, K = 3; malformed input rejected.
- **Actual:** the parser copied from the old block-diagram code produced numerator s for 3(s+2) (zero at 0, wrong K), denominator s for s(s+1) and for (s+1)^2, and accepted "s^", "(s+1", "s^2.5", "abc", "1/(s-)".
- **Fix:** `_parse_ratio` now uses the shared sympy-based parser (new `core.tf_parser.parse_tf_coefficients`, float lists; `parse_tf_expression` formats it); the copied helpers are removed. Test `backend/tests/test_audio_freq_parse_tf.py` through the parse_tf action (8 of 11 fail on the old code). Browser: "H(s) = 3 (s + 2) / (s + 4) · K=3".

### BUG-260 · `audio_freq_response` · "1th order", "2th order"

- **Severity:** visual (text)
- **Actual:** the system badge always appended "th": "1th order · 1P 1Z".
- **Fix:** ordinal suffix (1st, 2nd, 3rd, 4th, 11th–13th). Browser: "1st / 2nd / 3rd order".

### BUG-261 · `audio_freq_response` · Filter-type badge and Apply button below 3:1

- **Severity:** visual
- **Actual:** "highpass" badge 2.65:1 and the Apply button 2.76:1 (tangerine on tangerine washes).
- **Fix:** --accent-deep text. Browser: no contrast findings.

### BUG-262 · `delay_instability` · Animation buttons (▶ step, ◀ step, ▶ Play) did nothing

- **Severity:** functional
- **Steps:** click ▶ (step), ◀, or ▶ Play.
- **Expected:** the step counter "n = k / 24" advances and the robots move.
- **Actual:** "n = — / 24" forever; Play toggled to ⏸ but nothing advanced. main.py routes "step_forward"/"step_backward" to simulator methods of those names and, when absent, silently returns get_state(); this simulator implemented them only inside handle_action (direct handle_action worked; the HTTP route returned step 0).
- **Fix:** step_forward()/step_backward() methods delegating to handle_action (local fix; a scan found no other simulator handling these actions only in handle_action). Test `backend/tests/test_delay_instability_animation.py` drives the /execute route (fails on the old code). Browser: ▶ +1, ◀ −1, Play advances, Reset → —.

### BUG-263 · `state_space_analyzer` · Literal "ωn", "ζ" in the Properties table (and "⚠" error icon)

- **Severity:** visual
- **Steps:** Properties tab → pole table headers; any error state.
- **Actual:** headers "ωn (rad/s)" and "ζ"; error icon "⚠" — JSX text does not process escapes (same pattern as BUG-223).
- **Fix:** real ω, ζ, ⚠ characters. Browser: "ωn (rad/s)", "ζ".

### BUG-264 · `state_space_analyzer` (shared `core/ss_utils`) · "Modal" form of a repeated pole: B ≈ ±1e8 and a Bode plot off by 7 dB

- **Severity:** wrong maths
- **Steps:** Preset → Critically Damped Mass-Spring (1/(s+1)²), Canonical Form → Modal (Diagonal); look at the matrices and the Bode tab.
- **Expected:** a defective A (double eigenvalue, one eigenvector) has no diagonal modal form; whatever is shown must still realise 1/(s+1)².
- **Actual:** A = diag(−0.99999999, −1.00000001), B = [1.06e8, −1.06e8], C ≈ [0.707, 0.707]; scipy.signal.bode of that realisation was wrong at every frequency (worst −18.3 dB vs −10.9 dB at ω = 1.59). The existing Schur fallback only triggered if inv(T) raised.
- **Fix:** an eigenvector matrix with cond > 1e8 is treated as defective → real Schur (Jordan-like) form; the derivation explains why. Test `backend/tests/test_state_space_modal_defective.py` (defective case fails on the old code; a diagonalisable system keeps its diagonal form). 310 state-space/MIMO tests pass; benchmarks 25/25, 0 of 12,568 differ.

### BUG-265 · `state_space_analyzer` · MIMO step-response grid and singular-value plot never shown

- **Severity:** functional
- **Steps:** System Type → MIMO TF (Coupled Mass-Spring-Damper 2×2) → Time Response / Bode tabs.
- **Expected:** the 2×2 step-response grid and the σ₁/σ₂ singular-value plot the backend computes.
- **Actual:** Time Response tab empty (0 plots); Bode tab had nothing. The viewer's PLOT_TAB_MAP had no entries for `mimo_step_grid` and `sv_plot`, so they were dropped.
- **Fix:** mimo_step_grid → Time Response, sv_plot → Bode. Browser: step grid y₁←u₁ … y₂←u₂ with values at t = 10 s equal to scipy.signal.step (0.489, 0.269, 0.245, 0.538); σ₁/σ₂ on the Bode tab.

### BUG-266 · `state_space_analyzer` (shared `core/ss_utils.minreal`) · MIMO realization kept redundant states with fake poles

- **Severity:** wrong maths
- **Steps:** System Type → MIMO TF, Coupled Mass-Spring-Damper (2×2) → Pole-Zero tab; tick Apply Minimal Realization.
- **Expected:** McMillan degree 4: poles −0.15 ± 1.574j and −0.15 ± 1.216j only.
- **Actual:** n = 7, with eigenvalues −0.165 ± 1.300j and −0.087 that are not poles of G(s), plotted as "Eigenvalues (Poles)"; Apply Minimal Realization left n = 7. Balanced truncation kept Hankel singular values above an absolute 1e-8; the redundant states' HSVs came out of the Gramian solve at ~1.5e-8 (numerical zero).
- **Fix:** HSVs are judged relative to the largest (keep σᵢ > 1e-6·σ₁, never below the old absolute tol). Test `backend/tests/test_ss_minreal_relative.py`: n = 4 with the true poles, every G entry reproduced, and a SISO pole-zero cancellation removed (MIMO case fails on the old code). 312 state-space/MIMO tests pass; benchmarks 25/25, 0 of 12,568 differ. Browser: "n=4", eigenvalues −0.150 ± 1.216j, −0.150 ± 1.574j.

### BUG-267 · `signal_flow_scope` · Import button text 2.5:1

- **Severity:** visual
- **Actual:** accent toolbar button text #dc6a2a on a tangerine wash, 2.52:1.
- **Fix:** deep tangerine #b9561e text (hover unchanged). Browser: no contrast findings.

### BUG-268 · `root_locus` · Gain margin never found ("— dB") because the phase was wrapped

- **Severity:** wrong maths
- **Steps:** Preset → Third Order (1/(s(s+1)(s+4))), K = 1; read GM/PM under the locus.
- **Expected:** GM = 20 → 26.0 dB at ω = 2 (the jω crossing at K = 20), PM = 72.9°.
- **Actual:** "— dB GM": np.angle wraps −180° → +180°, so "phase + 180" never changed sign and the −180° crossing was missed; the PM used the same wrapped phase (would be off by 360° past −180°).
- **Fix:** unwrapped phase anchored to the low-frequency asymptote ∠c − 90°·(type). Test `backend/tests/test_root_locus_margins.py`: K = 1 / 20 / 40 → GM 26.02 / 0 / −6.02 dB at ω = 2, PM 72.9 / 0 / negative; lead-compensated double integrator PM (GM cases fail on the old code). 119 root-locus tests pass; benchmarks 25/25, 0 of 12,568 differ (RL01 records PM only, unchanged). Browser: 26.0 dB / 72.9°, −0.0 / 0.0, −6.0 dB / −15.0°.

### BUG-269 · `root_locus` · "Conditionally Stable" preset was not conditionally stable

- **Severity:** wrong maths (concept)
- **Steps:** Preset System → Conditionally Stable; read Stability Ranges.
- **Expected:** a conditionally stable system — stable for an intermediate gain range bounded by instability on both sides.
- **Actual:** 1/(s(s+1)(s+2)(s+6)) — stable for K < 24.9, unstable above: an ordinary gain limit like every other type-1 preset.
- **Fix:** Ogata's example (s²+2s+4)/(s(s+4)(s+6)(s²+1.4s+1)): stable 0–15.6, unstable 15.6–67.5, stable 67.5–163.6, unstable beyond (checked by a brute-force closed-loop root sweep). Test `backend/tests/test_root_locus_conditional_preset.py` (fails on the old preset).

### BUG-270 · `root_locus` · Stability ranges ended at K max but were labelled "∞"

- **Severity:** wrong maths (as displayed)
- **Steps:** Preset → Fourth Order, K Maximum 100; read Stability Ranges.
- **Expected:** stable for K < 126, unstable beyond (jω crossing at ω = √5, K = 126).
- **Actual:** "K ∈ [0.0, ∞] — Stable": the analysis stopped at the slider maximum and the viewer printed any range ending at K max as "∞"; the conditionally stable preset likewise hid its return to instability at K = 163.6.
- **Fix:** crossings above K max are solved analytically (real ω with Im(D(jω)·N̄(jω)) = 0, K = −D/N > 0) and appended; the last range is unbounded (end null) and only then shown as ∞; the bar is clipped to the [0, K max] window. In-window crossings are untouched. Test `backend/tests/test_root_locus_stability_ranges.py` (each range checked against brute-force closed-loop roots; fails on the old code). 123 root-locus tests pass; benchmarks 25/25, 0 of 12,568 differ; MATLAB comparison passes. Browser: "[0.0, 126.0] Stable | [126.0, ∞] Unstable"; conditional preset shows the K = 163.56 crossing.

### BUG-272 · `root_locus` (+ `block_diagram_builder`) · "Import BDB" could never import anything

- **Severity:** functional
- **Steps:** Block Diagram Builder → First-Order CT → Export to Signal Scope; Root Locus → Import BDB.
- **Expected:** G(s) = 1/(s + 2) loaded into the root locus.
- **Actual:** "No diagram found. Export from Block Diagram Builder first." — Root Locus read localStorage key `blockDiagram_export`, which nothing in the codebase writes (BDB writes `sfs_diagram`, without a transfer function).
- **Fix:** BDB's export adds `transfer_function.expression` (H(s)/H(z) from its SISO result; Signal Scope ignores the extra key); Root Locus reads `sfs_diagram`, parses the expression with the shared parser, and explains when the diagram is discrete-time. Browser: "Imported H(s) = (1) / (s + 2)", numerator 1, denominator 1, 2; a DT export gets "The exported diagram is discrete-time (H(z)); this root locus works on H(s)."

### BUG-271 · `root_locus` · Apply button and "Marginal" badge below 3:1

- **Severity:** visual
- **Actual:** G(s) Apply button 2.71:1 (--primary-color text); "Marginal" stability badge #b5810f at 2.60:1.
- **Fix:** --accent-deep text; deep ochre #a06f0c badge. Browser: no contrast findings (stable / unstable presets).

### BUG-273 · `nyquist_bode_comparison` · Bode phase on the wrong 360° branch for Type-2 and open-loop-unstable plants

- **Severity:** wrong maths
- **Steps:** Transfer Function → Custom, numerator 1, denominator 1, 1, 0, 0 (G = 1/(s²(s+1))).
- **Expected:** phase starting at −180.6°, PM −41.0° (closed loop unstable).
- **Actual:** phase plot from +179.4°, PM +319.0°; with 0.5(s+1)/(s(s−1)) PM +323° and no phase crossover (true: PM −36.9°, GM +6.0 dB at 1 rad/s).
- **Cause:** `np.unwrap` keeps the first sample on np.angle's (−180°, 180°] branch.
- **Fix:** the phase is shifted by the multiple of 360° that puts it on the low-frequency asymptote ∠(b₀/a₀) − 90°·(net integrators), negative ratio taken as −180°. All margins now agree with python-control `margin` on 16 cases (Type 0/1/2, lead, NMP, OL-unstable). Test `backend/tests/test_nyquist_bode_margins.py` (closed-form ω and margins; 2 fail on the old code).

### BUG-274 · `nyquist_bode_comparison` · Margins read at the first crossover only

- **Severity:** wrong maths
- **Steps:** 2nd Order, K 0.5, ω₀ 5, ζ 0.05.
- **Expected:** PM 14.1° at 6.09 rad/s (|G| peaks at +14 dB, so it crosses 0 dB twice; the margin is the crossing nearest instability).
- **Actual:** PM 171.8° at 3.55 rad/s, the rising crossing. Likewise only the first −180° crossing was used for GM, and crossings of −540° etc. were never looked at (Ogata's conditionally stable loop at K 40: GM −8.2 dB instead of +4.6 dB).
- **Fix:** all 0 dB crossings and all crossings of odd multiples of 180° are collected; the reported PM/GM are the ones with the smallest magnitude (python-control `margin` convention). Matches python-control on every case checked. Tests added to `backend/tests/test_nyquist_bode_margins.py` (2 fail on the previous code).

### BUG-275 · `nyquist_bode_comparison` · Stability verdict guessed from the margins

- **Severity:** wrong maths (verdict)
- **Steps:** Custom, numerator 1, 1, denominator 1, −1, 0, K 2 → badge; Integrator-style preset K/(s(s+1)(s+2)) at K 6.5 (backend preset) or any loop with |GM| < 1 dB.
- **Expected:** closed-loop verdict: 2(s+1)/(s(s−1)) is stable (CL s² + s + 2); K = 6.5 on K/(s(s+1)(s+2)) is unstable; 1/s² is marginal.
- **Actual:** "Unstable", "Marginally Stable", "Unstable" — the badge applied GM > 0 ∧ PM > 0 rules that only hold for open-loop-stable loops with single crossovers, and called anything within 1 dB / 1° "Marginally Stable" either side of the boundary.
- **Fix:** the verdict comes from the closed-loop poles (roots of D + N; marginal within 1e-7·|p|); the margins are still shown as robustness measures. Test added to `backend/tests/test_nyquist_bode_margins.py` (fails on the previous code).

### BUG-276 · `nyquist_bode_comparison` · H(s) caption rounded parameters to 2 significant figures

- **Severity:** wrong value shown
- **Steps:** Lead/Lag, Pole p 12.5; or 2nd Order, ω₀ 12.5; or Custom, denominator 1, −1, 0.
- **Expected:** "H(s) = 2.5(s + 1) / (s + 12.5)", "156.25 / (s² + 1.75s + 156.25)", "(s² − s)".
- **Actual:** "(s + 12)", "1.6e+02 / (s² + 1.8s + 1.6e+02)", "(s^2 + -s)".
- **Fix:** 6 significant figures; custom polynomials fold signs into the joins and use superscript powers like the presets. Test `backend/tests/test_nyquist_bode_tf_text.py` (fails on the old code).

### BUG-277 · `nyquist_bode_comparison` · "Marginally Stable" preset unreachable from the UI

- **Severity:** functional (missing teaching case)
- **Steps:** open the Transfer Function dropdown.
- **Expected:** Marginally Stable: K/(s(s+1)(s+2)) — the textbook loop that is marginal at K = 6 (implemented in the simulator and fixed in BUG-099).
- **Actual:** absent: commit 156c40ba added it (and High GM, Low PM) to the simulator's schema but not to the catalog the UI renders.
- **Fix:** added to the catalog dropdown. Browser: K 3 → Stable, GM 6.02 dB, PM 20.04°, ω_pc 1.41; K 6 → Marginally Stable, GM 0 dB, PM 0°; K 6.5 → Unstable. "High GM, Low PM" is left out — see needs-decision (it has no gain crossover for any K on the slider).

### BUG-278 · `nyquist_bode_comparison` · Margins and closed-loop metrics depended on the plot window

- **Severity:** wrong maths
- **Steps:** 2nd Order, K 10, ζ 0.1 (PM 3.8° at 16.6 rad/s); set Max Freq (10^x) to 1.
- **Expected:** the same PM 3.8°, BW 25.75 rad/s, M_r 23.6 dB — the window only changes what is drawn.
- **Actual:** "PM ∞", no BW, M_r 3.08 dB; likewise Min Freq 10^0 on K/(s(s+1)(s+2)), K 3 dropped the 0.97 rad/s crossover (PM ∞). A window starting above the corners also put the phase on the wrong branch (five poles below 1 rad/s: −61° instead of −421°).
- **Fix:** margins, BW and M_r are read on an analysis grid spanning every pole/zero by three decades each side (containing the display samples exactly); the phase is anchored at its low end and the plotted curve reuses those samples. The phase-crossover marker sits on the level actually crossed. Tests added to `backend/tests/test_nyquist_bode_margins.py` (2 fail on the previous code). Browser: PM 3.8° / BW 25.75 at Max Freq 10^3 and 10^1.

### BUG-279 · `nyquist_bode_comparison` · Hover highlight marked the wrong frequency (or nothing)

- **Severity:** functional (wrong point highlighted)
- **Steps:** 2nd Order, K 10, ζ 0.1; hover the Bode magnitude curve near the left edge, then near the middle.
- **Expected:** the synchronized marker on all three plots at the hovered ω.
- **Actual:** hovering ω = 0.0322 rad/s marked ω = 1.07 rad/s; hovering anywhere past the first quarter of the axis marked nothing. Plotly's point index is into the full 2000-sample trace, but the sync arrays in metadata are subsampled to 500.
- **Fix:** the index is divided by the trace's stride; traces that are not frequency sweeps (crossover diamonds, −1 point, unit circle) no longer move the marker. Browser: hover ω = 3.52 → marker at the nearest synced sample ω = 3.56 on magnitude, phase and Nyquist (18.71 − 5.40j, = H(j3.559) by hand).

### BUG-280 · `routh_hurwitz` (+ `root_locus` Routh panel) · Wrong verdicts with roots on the jω axis

- **Severity:** wrong maths (verdict)
- **Steps:** Coefficients 1, 2, 1, 0; then 1, 1, 0, 0; then 1, 0, 2, 0, 1; then 1, 2, 2, 4, 1, 2.
- **Expected:** s(s+1)² → marginal (pole at 0); s²(s+1) → unstable (double pole at 0, ramp mode); (s²+1)² and (s+2)(s²+1)² → unstable (repeated ±j, t·sin t modes).
- **Actual:** "No sign changes in first column → All poles in LHP → Stable" for the first (the last row is 0 and was never inspected); "marginally stable (poles on jω axis)" for the others.
- **Fix (core/routh_hurwitz.py):** a zero constant term is factored out (sᵐ, textbook step) and noted above the array; a second all-zero row or m ≥ 2 marks repeated jω roots → unstable; `marginal` now also covers a simple root at 0. `stable` keeps its meaning (no growing mode), so the K-range sweep is unchanged. The viewer explains each case; the root-locus Routh badge now shows "Marginal" at the jω crossing (third order, K 20) instead of "Stable". Test `backend/tests/test_routh_jw_roots.py` (verdicts vs roots incl. 300 integer polynomials with repeated jω pairs; 3 fail on the old code). Benchmarks 25/25, 0 of 12,568 differ; MATLAB comparison passes.

### BUG-281 · `routh_hurwitz` · Current-K label on the stability map was clipped away

- **Severity:** visual (missing value)
- **Steps:** Preset Parametric (Enable Parametric K on), any Gain K; look at the Stability Map bar.
- **Expected:** "K=9.0" above the orange marker.
- **Actual:** only the marker line; the label is positioned 22 px above the bar, and the bar has `overflow: hidden` (for its rounded segments), so it was clipped. It was also tangerine on paper (≈ 3.0:1).
- **Fix:** segments sit in an inner track that keeps the clipping; the marker and label sit outside it, with room above the bar; the marker is clamped to the bar when K > K max (label shows the true K); label in --accent-deep. Browser: "K=9.0" / "K=150.0" visible between the map title and the bar, no page overflow.

### BUG-282 · `nyquist_stability` · Literal \u escapes in the N = Z − P header and transport buttons

- **Severity:** visual
- **Actual:** the banner read "N=0=Z0−P0"; the step buttons read "⏪" and "⏩" (escapes in JSX text are not interpreted).
- **Fix:** the characters themselves. Browser: "N=0=Z0−P0", buttons ⏪ ▶ ⏩; no literal escape left in the viewer text.

### BUG-283 · `nyquist_stability` · "Marginally Stable" whenever the curve came within 0.02 of −1

- **Severity:** wrong maths (verdict)
- **Steps:** Type-1 K/(s(s+1)(s+2)); Gain K 5.9, then 6.1.
- **Expected:** Stable at 5.9 (CL poles −3.0, −0.0046 ± 1.41j), Unstable at 6.1 (+0.0045 ± 1.42j); marginal only at exactly 6.
- **Actual:** "Marginally Stable" for both — the verdict used |L(jω) + 1| < 0.02 instead of the closed-loop poles the sim already computes.
- **Fix:** "passes through (−1, 0)" is now exactly "closed-loop pole on the jω axis" (relative tolerance 1e-7); marginal requires that and Z = 0. Test `backend/tests/test_nyquist_stability_verdict.py` (every preset × 8 gains against the roots; fails on the old code).

### BUG-284 · `nyquist_stability` (+ `nyquist_bode_comparison`) · Gain/phase margins missing or 360° off

- **Severity:** wrong maths
- **Steps:** RHP Pole preset, K 1; 2nd Order, K 10, ζ 0.1, Max Freq (10^x) 1; Custom (s+1)/(s²(s+1)).
- **Expected:** RHP pole: GM −3.52 dB (the curve starts on the negative real axis at L(0) = −1.5; below K = 2/3 the loop destabilises), PM 36.9°; 2nd order: PM 3.8° at 16.6 rad/s; 1/s²: PM 0°.
- **Actual:** RHP pole: no GM; 2nd order: no PM (crossover outside the plot window); 1/s²: PM 360°. The sim had its own copy of the margin code fixed in BUG-273/274/278 (phase on np.angle's branch, first crossover only, plot-window grid), with PM the raw 180° + φ.
- **Fix:** one shared `backend/core/freq_margins.py` used by both Nyquist sims: analysis grid spanning every pole/zero, phase anchored to its low-frequency asymptote, all crossovers (nearest instability), PM wrapped into (−180°, 180°] and an ω = 0 phase crossover when L(0) < 0 (python-control conventions). In nyquist_bode_comparison this changes only the lead loop (PM 230.5° → −129.5°) and loops with L(0) < 0 (2/(s−1): GM −6.02 dB at ω = 0); its PM bracket is now drawn from the level the curve actually sits near. Both sims match python-control `margin` on every preset × 15 gains (one ±180° tie). Tests: `test_nyquist_stability_verdict.py` (independent root-finding reference; fails on the old code), `test_nyquist_bode_margins.py`.
- **Benchmarks:** NY01_nyquist_rhp_stable (this preset at K 1) gains gain_margin_db −3.52 and phase_crossover_freq 0.0 (were None): the ω = 0 crossing, matching python-control. NY01's paper-table fields (N, PM 36.87°) and the MATLAB comparison are unchanged — the MATLAB script records no GM for NY01. All other 12,566 values identical. (Found one fix late — see mistakes log; not silent.)
- **Correction (same day):** this entry first cited the Time Delay preset at K 20 as "GM +3.93 dB, PM 52.4°, a stable loop". That loop is unstable (Z = 2; the exact delay loop's critical gain is ≈ 3.8). For it the nearest-instability rule reports the far −540° crossing (+3.93 dB) rather than the stabilising boundary at 3.67 rad/s (−14.4 dB, which the old first-crossing code happened to show) — see needs-decision. For stable gains (K ≤ 3.5) old and new agree.

### BUG-285 · `nyquist_stability` · "Conditional" preset was not conditionally stable (and its default cancelled a pole)

- **Severity:** wrong maths (concept)
- **Steps:** System Preset → Conditional; sweep Gain K 0.1 → 100.
- **Expected:** a conditionally stable loop: stable, then unstable, then stable again as K grows.
- **Actual:** K(s+z)/(s(s+1)(s+3)(s+4)) is stable only below a single gain limit; and the Zero z slider defaulted to 3, cancelling the pole at −3 (caption "5(s + 3)/(s(s+1)(s+3)(s+4))") while the label promised (s+6).
- **Fix:** Ogata's example K(s²+2s+4)/(s(s+4)(s+6)(s²+1.4s+1)) as in root_locus (BUG-269); Zero z now only shows for the RHP-pole preset. Slider sweep: Stable to 15.6, Unstable to 67.5, Stable to 100; at K 40, P = 0, Z = 2, N = 2. Test added to `backend/tests/test_nyquist_stability_verdict.py` (fails on the old preset).

### BUG-286 · `nyquist_stability` · L(s) caption rounded to 2 figures and showed literal braces

- **Severity:** wrong value shown
- **Steps:** Time Delay, K 12.5, T 0.25; 2nd Order, ω₀ 12.5; Conditional, K 100; Custom 1, −1, 0.
- **Expected:** "12.5 · e^(−0.25s) / (s + 1)", "156.25 / (s² + 1.75s + 156.25)", "100(s² + 2s + 4)…", "(s² − s)".
- **Actual:** "12 · e^({-0.25s})", "1.6e+02 / (s² + 1.8s + 1.6e+02)", "1e+02(…)", "(s^2 + -s)" — same formatter defect as BUG-276.
- **Fix:** 6 significant figures, a real minus in the exponent without braces, signs folded into the joins with superscript powers. Test `backend/tests/test_nyquist_stability_tf_text.py` (fails on the old code).

### BUG-287 · `nyquist_stability` · NMP preset unreachable; preset labels/descriptions wrong

- **Severity:** functional (missing case) / wrong text
- **Steps:** open the System Preset dropdown.
- **Expected:** the non-minimum-phase loop the simulator defines; labels that match the systems built.
- **Actual:** NMP: K(s−2)/((s+1)(s+b)) defined but not in the catalog (same pattern as BUG-277); Time Delay labelled "/(s+1)" though Pole a is adjustable; Double Integrator described as "Always unstable (2 encirclements)" — L(jω) = −K/ω² passes through −1 for every K and the CL poles are ±j√K (marginal).
- **Fix:** NMP added with its Pole b slider (description: stable only for K < b/2, where L(0) = −2K/b reaches −1); Time Delay label "/(s+a)"; double-integrator description corrected. Verdicts at b = 2: K 0.5 Stable (GM 6.02 dB at ω = 0), K 1 Marginally Stable, K 1.5 Unstable (Z = N = 1). Test added to `backend/tests/test_nyquist_stability_verdict.py`.

### BUG-288 · `nyquist_stability` · D-contour readout "s = 0.000 + -51.174j"

- **Severity:** visual (sign formatting)
- **Steps:** press ▶ or step along the D-contour; read the s readout.
- **Actual:** "s = 0.000 + -51.174j" on the lower half of the contour.
- **Fix:** sign folded into the operator, real minus. Browser: "s = 0.000 − 800.163j", "s = 0.000 + 39.162j".

### BUG-289 · `controller_tuning_lab` · Phase margin 341°–472° on Type-2 and open-loop-unstable loops; no GM for unstable plants

- **Severity:** wrong maths
- **Steps:** Plant Double Integrator, Controller PI (Kp 2, Ki 1); Plant Unstable, Controller PID (Kp 2, Ki 1, Kd 0.5); read the margins.
- **Expected:** PM −19.0° (CL unstable) and PM 72.6°, GM −6.06 dB (L(0) < 0 puts the Nyquist curve's start on the negative real axis).
- **Actual:** PM 341.0° and PM 432.6° with no GM — `scipy.signal.bode` unwraps from np.angle's branch at the first sample, and the margin code took the first crossing of −180° only. 10 of 42 plant × controller loops disagreed with python-control.
- **Fix:** the Bode phase is anchored to its low-frequency asymptote (zero shift for Type 0/1 loops, so plots and published values elsewhere are untouched) and the margins use the shared rules in `core/freq_margins.py` (all crossovers, PM wrapped, ω = 0 crossing), keeping the existing grid and linear ω interpolation. 0 of 42 disagree now. Test `backend/tests/test_controller_tuning_margins.py` (independent root-finding reference; fails on the old code); test_controller_tuning.py passes (161 with the Nyquist tests). Benchmarks CD01/CD02/CS07/AT01 bit-identical.

### BUG-290 · `controller_tuning_lab` · "K = [-0, -19]"

- **Severity:** visual
- **Steps:** Plant 2nd Order (or DC Motor), Controller Pole Placement.
- **Actual:** "K = [-0, -19]" / "K = [-0, 6]" — a −0.0 from the solver printed with its sign.
- **Fix:** gains and Kalman L formatted through one helper that maps signed zeros and 1e-12-relative noise to 0. Test added to `backend/tests/test_controller_tuning_margins.py` (fails on the old code). The gain values themselves (state_feedback_K, benchmarked in CS07/CS08) are untouched.

### BUG-291 · `controller_tuning_lab` · LQG state-feedback gains shown nowhere

- **Severity:** functional (missing value)
- **Steps:** Controller Type → LQG (any plant).
- **Expected:** the LQR gain K the LQG controller uses, as shown for LQR / pole placement, alongside the Kalman gain L.
- **Actual:** the LQG diagram's K block reads just "K"; only L appeared (metrics strip).
- **Fix:** a K badge in the metrics strip next to L (the diagram block is too narrow for the values). Browser, 2nd-order plant: "K 0.1029, 0.01999 | L −0.6168, 3.154".

### BUG-292 · `lead_lag_designer` · Type-2 loops read PM 319°; no GM when L(0) < 0

- **Severity:** wrong maths
- **Steps:** Plant Custom, numerator 1, denominator 1, 1, 0, 0, lead and lag off; then numerator 2, denominator 1, −1.
- **Expected:** PM −41.0° (unstable); GM −6.02 dB at ω = 0 for 2/(s−1).
- **Actual:** PM 319.0°; no GM. The Bode phase and Nichols curve also started near +179° for the Type-2 loop, on the far side of the (−180°, 0 dB) critical point. Same unanchored-phase / one-direction-crossing code as BUG-273/274.
- **Fix:** margins through `core/freq_margins.py` (same log interpolation and grid as before), and the loop/plant phase in the Bode-phase and Nichols plots anchored to their low-frequency asymptotes. Matches python-control on 64 plant × lead × lag × K cases. Test `backend/tests/test_lead_lag_margins.py` (fails on the old code). Benchmark LL01 bit-identical (only the two NY01 fields from BUG-284 differ from baseline); MATLAB comparison passes.

### BUG-293 · `lead_lag_designer` · "Plant Gain K" shown but inert for the custom plant

- **Severity:** functional (inert control)
- **Steps:** Plant Type → Custom TF; move Plant Gain K.
- **Expected:** either K scales the custom plant or the slider is hidden.
- **Actual:** the slider is shown and nothing changes — the custom plant is built from its coefficients only.
- **Fix:** Plant Gain K shown for the five preset plants only (the custom numerator already carries any gain). Test added to `backend/tests/test_lead_lag_margins.py`.

### BUG-294 · `steady_state_error` · Non-unity feedback: plotted error contradicted the reported e_ss

- **Severity:** wrong maths (inconsistent definitions)
- **Steps:** Plant Type-1 standard (10/(s(s+5))), Feedback Path Custom H = 2, Input Step.
- **Expected:** one error definition throughout. The panel uses E(s) = R − HY = R/(1+GH) (error constants of L = GH): e_ss = 0.
- **Actual:** the panel said e_ss = 0 (and the plot annotated "e(t) → 0") while the plotted curve was r − y, which settles at 0.50 (y → T(0) = 1/2).
- **Fix:** for non-unity H the error plot simulates the actuating error through E/R = D_G·D_H/(D_G·D_H + N_G·N_H) and is labelled "Actuating error r − h∗y"; unity feedback keeps e = r − y (identical signal). H = 2: step → 0, ramp → 0.2499 (panel 0.25). Test `backend/tests/test_sse_nonunity_error.py` (fails on the old code). Benchmarks CS05/CS06 unchanged.

### BUG-295 · `steady_state_error` · Phase margin 232°–359° on every Type-2/3 preset

- **Severity:** wrong maths
- **Steps:** Plant Type-2 standard / Type-2 complex / Type-3, any K; read PM in the margins panel.
- **Expected:** e.g. Type-2 standard K 10: PM −5.7°; Type-3 K 10: −108.4° (closed loop unstable).
- **Actual:** 354.3° and 251.6° — the loop phase was unwrapped from np.angle's branch (first sample at +179° instead of −181°), the same defect as BUG-273. 15 of 55 preset × gain cases wrong.
- **Fix:** margins by the shared rules (`core/freq_margins.py`, analysis grid, anchored phase, all crossovers); the Bode-phase trace anchored the same way. 0 of 55 differ from python-control. Test added to `backend/tests/test_sse_nonunity_error.py` (independent root-finding PM; fails on the old code). Benchmarks unchanged (CS05/CS06 record no margins).

### BUG-296 · `steady_state_error` · Active input-row labels below 3:1

- **Severity:** visual
- **Steps:** Input Signal → All (or click a row in the error summary).
- **Actual:** "Step" / "Ramp" / "Parabolic" in --primary-color on the tinted active row: 2.76:1.
- **Fix:** --accent-deep. Browser: no contrast findings.

### BUG-297 · `phase_portrait` · Equilibrium coordinates printed as "−0.00"

- **Severity:** visual
- **Steps:** Simple Pendulum preset; read the Equilibria list.
- **Actual:** "(−6.28, −0.00)" — the root finder returns x₂ = −1.6e−41 and toFixed(2) keeps the sign.
- **Fix:** coordinates (equilibria and trajectory ICs) formatted through a helper that maps "−0.00" to "0.00". Browser: "(−6.28, 0.00)".

### BUG-298 · `phase_portrait` · Portrait squeezed to ~110 px at mid window widths

- **Severity:** layout (main plot unusable)
- **Steps:** a ~900 px wide window (controls sidebar open).
- **Expected:** a usable phase plane.
- **Actual:** the plot sat beside the 280 px equilibria panel; its plot area was 110 × 398 px for an x-range twice the y-range. The stacking breakpoint was on the viewport (768 px), which ignores the sidebar.
- **Fix:** `.pp-viewer` is a size container; below 760 px of its own width the panels stack under the portrait. 893 px window: plot area 406 × 248; 1600 px window: still two columns (636 + 280 px).

### BUG-299 · `phase_portrait` · Clicking the portrait never added a trajectory

- **Severity:** functional (core interaction)
- **Steps:** click anywhere on the phase plane ("Click on the phase portrait to add initial conditions").
- **Expected:** a trajectory from the clicked point.
- **Actual:** nothing. The handler used Plotly's plotly_click, which only fires on a hoverable point; the vector field is hoverinfo 'skip' and clicks on the equilibrium markers were deliberately ignored — so no click could ever reach add_trajectory.
- **Fix:** the native click on the plot area is mapped to data coordinates through the axis ranges (the IC lands exactly where clicked); clicks ending a zoom/pan drag, on the modebar, or on an equilibrium marker are ignored. Browser: click at (2, 1) → "IC: (2.00, 0.98)", trajectory spirals into the origin.

### BUG-300 · `phase_portrait` · Time-response plot dominated by the reverse-time branch

- **Severity:** wrong plot
- **Steps:** Simple Pendulum; add a trajectory at (2, 1); look at the time response.
- **Expected:** x₁(t), x₂(t) from t = 0, bounded by ~2.4 and decaying.
- **Actual:** t ∈ [−20, 20] with the y-axis at ±6·10⁴ — the trajectory is also integrated backward in time (for the portrait), and a damped system blows up in reverse time, flattening the real response.
- **Fix:** the time-response plot uses the t ≥ 0 part only; the portrait keeps the backward branch. Test `backend/tests/test_phase_portrait_time_series.py` (fails on the old code).

### BUG-301 · `nonlinear_control_lab` · Inert controls: phantom equilibria and weights for states/inputs the plant lacks

- **Severity:** functional (inert controls)
- **Steps:** Plant Van der Pol + Input (2 states, 1 input); open the Equilibrium select; move Q₃₃, Q₄₄, R₂₂, IC offset x₃/x₄.
- **Expected:** only controls that act on the selected plant; equilibria named.
- **Actual:** Equilibrium always offered "Equilibrium 1/2/3" (only the pendulum has two; Ball-and-Beam, Coupled Tanks and Van der Pol have one, so 2 and 3 did nothing, and the pendulum's 3 duplicated 2); Q₃₃/Q₄₄, desired poles 3–4 and IC offsets x₃/x₄ were shown for the 2-state plants, R₂₂ for single-input plants — all inert.
- **Fix:** Equilibrium shows only for the pendulum, with its real labels "Upright (θ = π)" / "Hanging (θ = 0)"; state-3/4 controls only for the 4-state presets (and Custom), R₂₂ only for Coupled Tanks (and Custom). Browser: Van der Pol shows none of them; Coupled Tanks shows R₂₂; the pendulum switches to Hanging. Test `backend/tests/test_nonlinear_control_lab_controls.py` (visibility vs each preset's n_states / n_inputs / equilibria, plus A/B vs finite differences and K vs CARE for every preset; the visibility test fails on the old catalog).

### BUG-302 · `nonlinear_control_lab` · Turning off "Show Vector Field" froze the phase plane

- **Severity:** functional
- **Steps:** Plant Van der Pol + Input; untick Show Vector Field; then change IC offset x₁ or untick Show Streamlines.
- **Expected:** arrows disappear; the plane keeps updating.
- **Actual:** nothing changed, then or afterwards — the canvas takes its coordinate frame from the vector-field grid; with the field off the backend sent none, the draw effect returned early, and the old picture (arrows included) stayed on screen.
- **Fix:** the grid is always sent (it is the frame) with a `show_vector_field` flag; the canvas draws arrows only when the flag is on. Browser (canvas pixel hashes): off removes the arrows, on restores the identical image, and with the field off an IC change redraws. Test added to `backend/tests/test_nonlinear_control_lab_controls.py` (fails on the old code).

### BUG-303 · `nonlinear_control_lab` · "Equilibrium:" label below 3:1

- **Severity:** visual
- **Actual:** the plant header's "Equilibrium:" label in --primary-color: 2.88:1.
- **Fix:** --accent-deep. Browser: no contrast findings.

### BUG-304 · `mimo_design_studio` · LQR/LQG fail after switching to a preset of different size

- **Severity:** functional
- **Steps:** System Preset Aircraft Lateral (2 inputs) → DC Motor (flex) (1 input); Design Mode LQR; Compute Controller.
- **Expected:** an LQR gain for the 4-state, 1-input motor.
- **Actual:** no controller — "R diagonal has 2 entries, expected 1": applying a preset only refilled A/B/C/D, leaving the Q/R/Qw/Rv diagonals and desired poles sized for the previous plant (the resize helper existed but only Hub imports called it).
- **Fix:** applying a preset resizes the design parameters to its (n, m, p). Browser: DC Motor LQR → K = [0.9236, 0.4475, 0.4906, 0.2902] (= CARE), CL stable; R field shows "1". Test `backend/tests/test_mimo_preset_resize.py` (all three designs across preset switches, LQR K vs CARE; fails on the old code). Benchmarks unchanged.

### BUG-305 · `mimo_design_studio` · "Step Input Channel" slider did nothing

- **Severity:** functional (inert control, false description)
- **Steps:** move Step Input Channel 0 → 3 on any preset.
- **Actual:** no change — the parameter is never read; the step/impulse response grid already shows every input→output pair. Its range 0–3 also ignored the number of inputs.
- **Fix:** control removed from the catalog (the simulator keeps tolerating the key for saved states). Time Span verified live (x-axis 10 → 25 s). Test added to `backend/tests/test_mimo_preset_resize.py`.

### BUG-306 · `ball_beam_3d` · 3D ball sank into / floated above the beam after a radius change; end caps stayed put after a length change

- **Severity:** visual (3D scene)
- **Steps:** Ball Radius 0.015 → 0.05; Beam Length 1 → 2.
- **Expected:** the ball resting on the beam; caps at the beam ends.
- **Actual:** the scene is built once and parameter changes only rescale meshes: the ball was scaled about its centre at the old height (a 3.3× bigger ball cut into the beam), and the end caps and groove stayed at the 1 m beam's ends while the beam body stretched to 2 m.
- **Fix:** each frame places the ball at beam surface + its display radius, moves the caps to ±L/2 and stretches the groove. Browser screenshot: radius 0.05 on a 2 m beam — ball tangent to the beam, caps at the ends.

### BUG-307 · `ball_beam_3d` · Ball modelled as a sliding point mass, not a rolling ball

- **Severity:** wrong physics
- **Steps:** any controller; compare the ball's acceleration with the rolling-ball model.
- **Expected:** a solid ball rolling without slipping: (J_b/R² + m) r̈ = m r α̇² − m g sin α with J_b = 2/5 m R², i.e. r̈ = (5/7)(r α̇² − g sin α), and J_b in the beam's inertia (Hauser, Sastry & Kokotović 1992; the standard ball-and-beam model).
- **Actual:** r̈ = r α̇² − g sin α — a frictionless sliding mass, accelerating 40 % faster than the "ball rolling on a tilting beam" the sim describes.
- **Fix:** rolling-ball equations (R cancels in the ball equation; J_b = 2/5 m R² added to the beam inertia). Linearisation/LQR/pole placement/LQG follow automatically and all still balance the ball from 0.2 m (PID cannot stabilise this 4th-order loop with no s³/s² damping, before or after — unchanged). Test `backend/tests/test_ball_beam_rolling.py` (5/7 factor, beam inertia; fails on the old model). Not benchmarked.

### BUG-308 · `coupled_tanks_3d` · Unreachable level references reported as "Unstable", reason never shown

- **Severity:** wrong verdict / missing explanation
- **Steps:** h₁ Reference 1.5, h₂ Reference 0.5 (any controller); or Pump Capacity 0.5 with h₁ 2.0, h₂ 2.5.
- **Expected:** "this reference cannot be held": tank 1 drains into tank 2, so h₁ > h₂ needs q₂ < 0, and the second case needs q₁ = 1.25 > capacity 0.5.
- **Actual:** "Unstable" — the stability flag only means "within 0.1 m of the reference"; the backend computed a warning for the q₂ < 0 case but nothing displayed it, and the capacity case was not checked at all.
- **Fix:** metrics carry `reference_reachable` / `reference_note` (0 ≤ q_eq ≤ pump capacity, leak included); the metrics strip shows "Unreachable ref." with the reason instead of "Unstable". Browser: h₁ 1.5 / h₂ 0.5 → "Unreachable ref. — needs q₂ = −0.459 < 0 …"; back to 0.5/1.0 → "Stable". Test `backend/tests/test_coupled_tanks_reachability.py` (fails on the old code).

### BUG-309 · `furuta_pendulum` (+ 4 LQG sims) · "Process / Sensor noise σ²" sliders promise noise that is never simulated

- **Severity:** misleading label
- **Steps:** Furuta Pendulum → Controller LQG; the same pair appears in mass_spring_system, inverted_pendulum_3d, ball_beam_3d and coupled_tanks_3d.
- **Expected:** a "noise" slider adds noise to the plant or the sensor, so the traces get noisy.
- **Actual:** the values only set the Kalman design weights Q_kf = σ²·I and R_kf = σ²·I; the plant and measurements are noise-free in all five sims. The sliders do act (the observer starts at the equilibrium, so L changes the response), but not the way the label says.
- **Fix (needs-decision #6, option a):** relabelled "Kalman Q (process σ²)" / "Kalman R (sensor σ²)" in the five sims and the catalog, each with a description: "Kalman-filter design weight … No noise is added to the simulated plant / measurements." Slider tooltips now show a control's `description` under its range (ControlPanel). No numeric change. Browser: Furuta → LQG shows both new labels and the tooltip text. Test `backend/tests/test_lqg_kalman_weight_labels.py` (fails on the old catalog; also checks the weight still changes θ(t)).

### BUG-310 · `fourier_phase_vs_magnitude` · "Uniform Magnitude" / "Uniform Phase" sliders change nothing

- **Severity:** inert control
- **Steps:** Image mode, Image 1 Mode = Uniform Magnitude, move "Uniform Magnitude" 0.1 → 100; or Uniform Phase with φ₀ anywhere in (−π/2, π/2).
- **Expected:** the reconstruction changes with the value.
- **Actual:** images and metrics are byte-identical. Reconstructions are min-max normalised for display, so a uniform magnitude is a pure scale; a uniform phase φ₀ only multiplies the real, even IFFT of |F| by cos φ₀ (no change, or an inverted image past ±π/2).
- **Fix (needs-decision #5):** the two sliders are removed (catalog, schema, defaults); the modes are fixed at |F| = 1 and ∠F = 0, the classic phase-only / magnitude-only experiment, and named for what they keep: "Phase only (|F| = 1)" with the note "Any constant gives the same picture once the image is rescaled for display", and "Magnitude only (∠F = 0)". Viewer badge, caption ("Same magnitude at every frequency: only the phase is kept") and sublabels follow. Option values are unchanged, so Hub payloads and saved states still load. Browser: both modes show the new badges, captions and option notes; metrics as before (Image 1 phase-only SSIM 0.273). Test `backend/tests/test_fourier_phase_controls.py` (fails on the old catalog; also checks 0.1 and 100 give the same phase-only image).

### BUG-311 · `nonlinear_control_lab` · Phase Y-axis "State 1" draws the trajectory against state 3 (off-screen)

- **Severity:** wrong plot
- **Steps:** Inverted Pendulum, Phase X-axis = State 3, Phase Y-axis = State 1 (or any plant with Y = State 1).
- **Expected:** trajectory and equilibrium marker in the θ–x plane shown by the axis label and vector field.
- **Actual:** the canvas showed the vector field and the label "θ (angle) vs x (cart pos)" but no trajectory and no equilibrium marker (0 trajectory-coloured pixels): the viewer read `metadata.projection_y || 2`, so index 0 fell back to 2 and the curve was drawn at y ≈ π, outside the view. Same for X = State 1 in the two `|| 0` cases (harmless there).
- **Fix:** `??` instead of `||` for the six projection reads in NonlinearControlLabViewer.jsx (the axis labels already used `??`). Browser: same settings now draw the trajectory and marker at (π, 0) (297 trajectory pixels).

### BUG-312 · `nonlinear_control_lab` · Default phase plane of the 4-state plants has an identically zero vector field

- **Severity:** empty plot by default
- **Steps:** open the sim (Inverted Pendulum, Show Vector Field on); or switch to Ball and Beam.
- **Expected:** arrows of the controlled field on the phase plane.
- **Actual:** the default projection was (x₁, x₃) = cart position vs angle (ball position vs beam angle): a position–position slice with both velocities held at 0, where ẋ₁ = x₂ = 0 and ẋ₃ = x₄ = 0, so the field is exactly zero (max |f| 0.0) and nothing is drawn.
- **Fix (needs-decision #19):** each plant gets a position–velocity default plane: (θ, θ̇) for the inverted pendulum, (r, ṙ) for ball-and-beam, (x₁, x₂) otherwise. It is applied on first load (unless the projection is given) and when the plant changes; the user's choice is kept otherwise. Catalog and schema defaults follow. Browser: opens on "θ (angle) vs θ̇ (ang vel)" with arrows; Ball and Beam → "r (ball pos) vs ṙ (ball vel)", selects synced to State 1/State 2; back to the pendulum → State 3/State 4. Test `backend/tests/test_nonlinear_control_lab_controls.py` (2 of the 3 new tests fail on the old code).

### BUG-313 · `nyquist_bode_comparison` · "High GM, Low PM" preset never showed a low PM (hidden from the dropdown)

- **Severity:** wrong example / missing preset
- **Steps:** backend preset `high_gm_low_pm` (left out of the dropdown in BUG-277), any K on the 0.1–50 slider.
- **Expected:** a stable loop with a large gain margin and a small phase margin.
- **Actual:** K(s+0.5)/((s+1)(s+5)(s+10)) has DC gain K/100 and max |G| 0.84 at K = 50, so it never crosses 0 dB: PM ∞.
- **Fix (needs-decision #14):** the preset is now K/(s(5s+1)(0.05s+1)), a Bode-form type-1 loop with K = K_v. By hand: ω_pc = 1/√(T₁T₂) = 2 rad/s, K_crit = (T₁+T₂)/(T₁T₂) = 20.2, GM = 20 log₁₀(20.2/K). At the default K = 1: GM 26.1 dB but PM 24.0° (50 % step overshoot); K = 2: 20.1 dB / 16.2°; K = 5: 12.1 dB / 8.6°. Added to the catalog dropdown. Browser: GM 26.11 dB, PM 23.96°, ω_gc 0.43, ω_pc 2.00 rad/s, "Stable", H(s) = 1 / (s(5s + 1)(0.05s + 1)); python-control gives the same margins. Test `backend/tests/test_nyquist_bode_presets.py` (closed-form GM/PM/ω_pc at K = 1, 2, 5; all three new tests fail on the old code). The preset is not in the benchmarks.

### BUG-314 · `routh_hurwitz` · ε method reports 3 RHP poles where there is 1 (zero pivot caused by jω roots)

- **Severity:** wrong count (textbook-method limitation, now flagged)
- **Steps:** Coefficients `1, 0, 7, -2, -21, -20, -27, -18`.
- **Expected:** p(s) = (s − 2)(s + 1)²(s² + 1)(s² + 9): 1 RHP root, 4 on the jω axis, 2 in the LHP.
- **Actual:** the array (ε replacing the zero pivot) shows 3 sign changes, so the summary said "3 RHP poles → Unstable" and the header badge "3 RHP poles". The ε substitution assumes the zero pivot is not caused by roots symmetric about the origin; here it is (38 of 4,000 random integer cases, needs-decision #15).
- **Fix:** when an ε flag is present, the simulator counts the roots (tolerance 1e-6·max|root|) and, if they disagree with the array's verdict, adds `routh_table.epsilon_check = {array_rhp, rhp, jw, lhp}`. The array is still shown as the method produces it; the summary reads "3 sign changes in the first column, but the ε step miscounts here: the roots give 1 RHP pole and 4 on the jω axis → Unstable", a note explains why and what to do (divide out the even factor holding the jω roots), and the header badge shows "1 RHP pole". ε cases that count correctly (the s³ + 2s + 1 preset) are not flagged. Browser: as above. Test `backend/tests/test_routh_epsilon_check.py` (3 of 4 fail on the old code; also checks the factorisation). Core `routh_hurwitz.py` and the CS03 benchmark are untouched.

### BUG-315 · `routh_hurwitz` · Content runs under the controls panel at mid widths (degree ≥ 6)

- **Severity:** layout (overlap)
- **Steps:** window ~900 px wide (two-column layout, plots column 493 px), coefficients `1, 0, 7, -2, -21, -20, -27, -18`.
- **Expected:** the viewer stays in its column; a wide array scrolls.
- **Actual:** `.rh-viewer` has `margin: 0 auto`, which turns off stretch in the column flex container and sizes it to its content: the 6-column Routh table (562 px min) pushed the whole viewer to 596 px, and the summary, banner and plots ran 87 px under the Parameters panel. Not caused by the font change (with the old monospace the table was 599 px).
- **Fix:** `.rh-viewer { width: 100%; min-width: 0 }` and `.rh-routh-body { overflow-x: auto }`: the viewer keeps the column width (493 px), the table scrolls inside its card, the pole map follows on resize. Browser at 893 px: viewer, banner, array and plot end at 525 px, panel starts at 541 px, no page overflow. (An instance of needs-decision #18.)

## Needs decision

1. **Dark mode.** The textbook design has no dark variant, so the app now runs one
   paper theme and the toggle is gone. A dark "ink" variant could be added later
   on top of the tokens (all colours now flow through them).
2. **Launch animations.** The oscilloscope intro (every sim open) and the home
   intro were removed for the textbook look; the sim intro survives as a plain
   loading cover. Restore from git history if wanted.

3. **Benchmark SP03_sampling is hollow.** It passes parameters `aliasing_quantization` does not have (`signal_freq`, `sample_rate`, `num_bits`), reads a `time_domain` plot that does not exist (its traces come back `None`), and hard-codes `nyquist_freq: 10.0`, `is_aliased: False`. It is SKIPPED by compare.py (no MATLAB result), so the 99 metrics are unaffected, but '25 benchmarks' counts it. Rewrite it against the real sim (e.g. downsampled-signal samples vs MATLAB `downsample`), or drop it from the count.

4. **Hub semantics of dc_motor.** It pushes its *closed-loop* H(s) = αγ/(s+αβγ) into the 'control' slot shown as G(s). A consumer (e.g. root locus) then closes a second loop around an already-closed loop. Decide whether producers of closed-loop systems should push the open-loop plant (γ/s for the first-order motor) or label the payload as closed-loop.

5. ~~**fourier_phase_vs_magnitude: Uniform Magnitude / Uniform Phase sliders are inert.** Reconstructions are min-max normalized for display, so a uniform magnitude value (0.1–100) is a pure scale and changes nothing (images and metrics byte-identical at 0.1 and 100), and a uniform phase φ₀ only multiplies the real, even IFFT of |X| by cos φ₀: no change for |φ₀| < π/2, an inverted image beyond. Options: drop the sliders, replace 'uniform phase' with zero/random phase, or keep them with a one-line note explaining why the value does not matter (itself a nice lesson).~~ **Resolved 2026-12-11: sliders removed; modes fixed at |F| = 1 / ∠F = 0 and named Phase only / Magnitude only (BUG-310).**

6. ~~furuta_pendulum LQG: the "Process noise σ²" and "Sensor noise σ²" sliders only set the Kalman design weights (Q_kf, R_kf); no noise is ever simulated, so the plots stay clean and students may expect noisy traces. Options: (a) relabel as "Kalman Q / R (assumed noise σ²)"; (b) inject seeded noise into the measurement and plant (changes the response). Check ball_beam_3d / inverted_pendulum_3d LQG the same way.~~ **Resolved 2026-12-11: relabelled as Kalman design weights in all five LQG sims (BUG-309).**

7. furuta_pendulum: once the pendulum falls, the saturated 5 N·m torque spins the arm up to its terminal speed τ_max/b_arm = 500 rad/s (~80 rev/s; "Arm Rotation (Final: 556,265°)"). Correct for the model, unrealistic for hardware. Options: cut the controller off when |θ| > 90°, or add a motor speed limit / back-EMF term (changes the post-fall dynamics only).

8. ~~modulation_techniques (BUG-191): carriers / FDM bands above 22.05 kHz alias at the 44.1 kHz audio rate (FDM defaults: channels 2-3 at 0.84 correlation; AM 20 kHz 0.85; PM 25 kHz 0.10; all 1.000 when oversampled). Oversample internally and decimate for display/audio (recommended), or cap the sliders below Nyquist.~~ **Resolved 2026-12-10: oversample internally (implemented, BUG-191 fixed).**

9. second_order_system / paper: benchmarks CS01 and CS01b report a metric named "bandwidth" that is ω₀/Q (= 2ζω₀, the resonance half-power width) in both SCOPE and MATLAB. The numbers agree, but for this low-pass the −3 dB bandwidth is different (12.7 vs 10 rad/s at Q = 1). If the paper table says "bandwidth", consider relabelling it "resonance width ω₀/Q" (the UI now shows both).

10. cyclic_path_detector Quiz System A: the drawn diagram (+₂ has one input) was taken as ground truth for BUG-210. If the source slide 48 has a W → +₂ feed-forward wire, add that edge and use (1+R)/(1−R) instead; the quiz answer (1 cycle) is the same either way.

11. z_transform_properties: the result's pole-zero set (result_pz) is computed but never drawn, and as written it is wrong — linearity drops all zeros of αX₁+βX₂, delay adds k zeros as well as k poles at the origin, multiply-by-n keeps x[n]'s poles instead of doubling them (−z·dX/dz). Either draw the result's poles/zeros derived from the rational forms (num/den arithmetic + cancellation), or delete the dead code. No visible error today.

12. z_transform_roc: with 3+ distinct pole radii there are several valid annular ROCs; BUG-231 picks the ring containing |z| = 1, else the innermost. A ring selector (e.g. 'between poles k and k+1') would let students explore all of them.

13. laplace_properties: result pole-zero sets for linearity (zeros dropped) and multiply-by-t (zeros of −dX/ds not recomputed) are wrong but not drawn (only freq-shift/differentiate/integrate results are, and those are correct). Same choice as z_transform_properties: derive them from num/den arithmetic and draw, or delete.

14. ~~nyquist_bode_comparison: backend preset 'high_gm_low_pm' K(s+0.5)/((s+1)(s+5)(s+10)) has DC gain K/100 and max |G| 0.84 at K = 50, so it never crosses 0 dB on the slider (PM ∞) and never shows a low PM. Pick a system that does (e.g. a type-2 loop with a lead zero, or a fixed internal gain) before exposing it; left out of the dropdown (BUG-277).~~ **Resolved 2026-12-11: replaced by K/(s(5s+1)(0.05s+1)) (GM 26 dB, PM 24° at K = 1) and added to the dropdown (BUG-313).**

15. ~~routh_hurwitz: the ε method miscounts RHP poles when a zero first-column pivot coexists with jω roots (e.g. 1, 0, 7, −2, −21, −20, −27, −18: array says 3 RHP, true 1 RHP + 4 on jω; 38 of 4,000 random integer cases). Inherent to the textbook method; options: a note when the array's count disagrees with the plotted roots, or a different special-case method. Not changed.~~ **Resolved 2026-12-11: the array is cross-checked against the roots and the miscount is explained in the summary, note and badge (BUG-314).**

16. nyquist_stability / nyquist_bode_comparison: GM/PM follow the python-control convention (crossing nearest 0 dB / 0°). For a closed-loop-UNSTABLE loop with several −180° crossings this can mislead: Time Delay K 20 (Z = 2) shows GM +3.93 dB, PM 52.4° beside 'Unstable'; the gain change that would stabilise it is −14.4 dB (3.67 rad/s crossing). Options: hide/grey margins when the loop is unstable; or list every crossing; or report the stabilising boundary. Margins for stable loops are unaffected.

17. controller_tuning_lab: state-feedback K₁–K₄, desired Pole 1–3 and Q₁/Q₂ sliders are shown regardless of plant order (1 for first-order/integrator/unstable, 2 for 2nd-order/double integrator/DC motor, 4 for FOPDT with Padé). Low-order plants get inert sliders; the order-4 FOPDT gets no Pole 4 / Q₃ / Q₄ controls (hidden defaults −7 and 1 are used). visible_when cannot express plant order — needs a catalog/frontend mechanism (e.g. visible_when on metadata.plant_order) or per-preset lists.

18. Layout (all sims): internal two-column layouts switch on viewport media queries, but the controls sidebar takes ~300 px, so between ~768 and ~1100 px windows a sim's main plot can be squeezed (phase_portrait: 110 px plot area, fixed in BUG-298 with a container query). The QA width check measures overflow only, not squeeze — a pass over the other viewers' internal breakpoints (or a shared container-query convention) is worth doing.

19. ~~nonlinear_control_lab: the default phase-plane projection (x₁ vs x₃ = cart position vs angle; ball-and-beam r vs θ) is a position–position slice with the velocities held at their equilibrium value 0, so the vector field there is identically zero and 'Show Vector Field' draws nothing for the two 4-state presets. Options: default to (θ, θ̇) / (r, ṙ) per preset, or explain the empty field in the UI.~~ **Resolved 2026-12-11: per-plant position–velocity default plane, (θ, θ̇) / (r, ṙ) (BUG-312).**

20. ball_beam_3d: the ball is integrated past the beam end (No Control reaches r ≈ 325 m, beam ≈ 94°) — the 3D view clamps it at the end cap but the plots show the unphysical continuation. Options: stop the simulation (and mark 'ball fell off') when |r| > L/2, or keep the idealised infinite track and say so.

## Benchmarks

| when | benchmarks | metrics vs MATLAB | notes |
|------|-----------|-------------------|-------|
| baseline (before QA fixes) | 25 run | 99/99 pass | `docs/qa/benchmarks/*.baseline.json` |
| after BUG-182 (core/controllers.py) | 25/25 pass | 99/99 pass | 0 of 12,568 values differ from baseline |
