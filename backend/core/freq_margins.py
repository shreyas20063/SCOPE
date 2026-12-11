"""Gain and phase margins of a loop transfer function L(s) = N(s)/D(s).

Shared by the Nyquist/Bode simulators. Three things the per-sim versions got
wrong (BUG-273/274/278, BUG-284):

* the phase must be on the branch of its low-frequency asymptote, not on
  np.angle's (−180°, 180°] branch at the first sample;
* every crossover counts — the reported margin is the one nearest
  instability (smallest magnitude), as python-control's ``margin`` does;
* the margins describe the system, not the plot, so they are read on a grid
  spanning every pole and zero by three decades either side;
* PM is wrapped into (−180°, 180°] (python-control / MATLAB convention): a
  Padé-delayed loop whose phase at crossover is −487.6° is 52.4° from −1, not
  −307.6°; and when L(0) is finite and negative the Nyquist curve starts on
  the negative real axis, so ω = 0 is a phase crossover (BUG-284).

Reference: Ogata, Modern Control Engineering, Sec. 7-6 (PM = 180° + ∠L(jω_gc),
GM = −20 log₁₀|L(jω_pc)|).
"""

from typing import Dict, Optional, Tuple

import numpy as np


def eval_tf(num: np.ndarray, den: np.ndarray, omega: np.ndarray) -> np.ndarray:
    """L(jω) with a guard against division by an exactly-zero denominator."""
    s = 1j * np.asarray(omega, dtype=float)
    num_val = np.polyval(num, s)
    den_val = np.polyval(den, s)
    den_val = np.where(np.abs(den_val) < 1e-30, 1e-30, den_val)
    return num_val / den_val


def low_freq_phase(num: np.ndarray, den: np.ndarray) -> float:
    """Phase (deg) of the ω → 0⁺ asymptote: ∠(b₀/a₀) − 90°·(net integrators),
    a negative ratio taken as −180° (lag convention)."""
    N = np.atleast_1d(np.asarray(num, dtype=float))
    D = np.atleast_1d(np.asarray(den, dtype=float))
    n_t, d_t = np.trim_zeros(N, "b"), np.trim_zeros(D, "b")
    if len(n_t) == 0 or len(d_t) == 0:
        return 0.0
    q = (len(D) - len(d_t)) - (len(N) - len(n_t))
    ratio_phase = 0.0 if n_t[-1] / d_t[-1] > 0 else -180.0
    return ratio_phase - 90.0 * q


def dc_gain(num: np.ndarray, den: np.ndarray) -> Optional[float]:
    """L(0) when it is finite and nonzero (no net poles/zeros at s = 0)."""
    N = np.atleast_1d(np.asarray(num, dtype=float))
    D = np.atleast_1d(np.asarray(den, dtype=float))
    if not np.any(N) or not np.any(D):
        return None
    n_t, d_t = np.trim_zeros(N, "b"), np.trim_zeros(D, "b")
    if (len(D) - len(d_t)) != (len(N) - len(n_t)):
        return None
    return float(n_t[-1] / d_t[-1])


def analysis_response(
    num: np.ndarray, den: np.ndarray, omega_display: np.ndarray
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """L(jω) on an analysis grid that contains ``omega_display`` exactly.

    Returns (omega, H, mag_db, phase_deg, idx) where ``idx`` locates the
    display samples in the analysis grid (``omega[idx] == omega_display``).
    The phase is unwrapped and anchored at the grid's low end, three decades
    below every corner, where the asymptote holds.
    """
    omega_display = np.asarray(omega_display, dtype=float)
    roots = [np.roots(np.trim_zeros(np.atleast_1d(c), "f"))
             for c in (num, den) if len(np.trim_zeros(np.atleast_1d(c), "f")) > 1]
    radii = np.abs(np.concatenate(roots)) if roots else np.array([])
    radii = radii[radii > 1e-9]
    lo = min(omega_display[0], 1e-3 * (radii.min() if len(radii) else 1.0))
    hi = max(omega_display[-1], 1e3 * (radii.max() if len(radii) else 1.0))
    n_an = int(np.clip(400 * np.log10(hi / lo), 2000, 8000))
    omega = np.union1d(np.logspace(np.log10(lo), np.log10(hi), n_an), omega_display)
    H = eval_tf(num, den, omega)
    mag_db = 20.0 * np.log10(np.clip(np.abs(H), 1e-30, None))
    phase = np.degrees(np.unwrap(np.angle(H)))
    phase = phase + 360.0 * np.round((low_freq_phase(num, den) - phase[0]) / 360.0)
    idx = np.searchsorted(omega, omega_display)
    return omega, H, mag_db, phase, idx


def _crossings(omega: np.ndarray, f: np.ndarray, other: np.ndarray, interp: str = "log"):
    """(ω, other(ω)) at every sign change of f; ω interpolated in log ω
    (or linearly, for callers whose published values were computed so)."""
    out = []
    for i in np.where(np.diff(np.sign(f)))[0]:
        frac = -f[i] / (f[i + 1] - f[i]) if f[i + 1] != f[i] else 0.0
        if interp == "linear":
            w = omega[i] + frac * (omega[i + 1] - omega[i])
        else:
            w = omega[i] * (omega[i + 1] / omega[i]) ** frac
        out.append((float(w), float(other[i] + frac * (other[i + 1] - other[i]))))
    return out


def _wrap_pm(pm: float) -> float:
    """Phase margin into (−180°, 180°]."""
    pm = pm % 360.0
    return pm - 360.0 if pm > 180.0 else pm


def margins(omega: np.ndarray, mag_db: np.ndarray, phase: np.ndarray,
            dc: Optional[float] = None, interp: str = "log") -> Dict[str, Optional[float]]:
    """Margins nearest instability over all crossovers (unrounded; None = ∞).

    Phase crossovers are crossings of any odd multiple of 180°, i.e. every
    pass of the Nyquist curve over the negative real axis; ``dc`` = L(0)
    (see dc_gain) adds the ω = 0 crossing when it is negative.
    """
    gcs = [(w, _wrap_pm(180.0 + ph)) for w, ph in _crossings(omega, mag_db, phase, interp)]
    pcs = []
    if dc is not None and dc < 0:
        pcs.append((0.0, -20.0 * np.log10(abs(dc))))
    if len(phase):
        for k in range(int(np.floor((phase.min() - 180.0) / 360.0)),
                       int(np.ceil((phase.max() - 180.0) / 360.0)) + 1):
            level = 180.0 + 360.0 * k
            pcs += [(w, -m) for w, m in _crossings(omega, phase - level, mag_db, interp)]
    out: Dict[str, Optional[float]] = {
        "gain_margin_db": None, "phase_margin_deg": None,
        "gain_crossover_freq": None, "phase_crossover_freq": None,
    }
    if gcs:
        out["gain_crossover_freq"], out["phase_margin_deg"] = min(gcs, key=lambda c: abs(c[1]))
    if pcs:
        out["phase_crossover_freq"], out["gain_margin_db"] = min(pcs, key=lambda c: abs(c[1]))
    return out
