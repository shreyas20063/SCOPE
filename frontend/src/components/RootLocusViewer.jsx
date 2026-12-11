/**
 * RootLocusViewer
 *
 * Custom viewer for the Root Locus Analyzer simulation.
 * Full vertical layout: s-plane (full width), animation controls,
 * metrics strip, step response + stability analysis side by side,
 * collapsible construction rules, performance sweep.
 *
 * Features:
 * - Inline TF expression input with live KaTeX preview
 * - K-sweep animation with trail and step response sync
 * - Routh-Hurwitz stability table
 * - Stability ranges visualization
 * - Click on s-plane to select K at that point
 * - Import TF from Block Diagram Builder
 */

import React, { useState, useCallback, useMemo, useEffect, useRef } from 'react';
import Plot from './ThemedPlot';
import PlotDisplay from './PlotDisplay';
import katex from 'katex';
import 'katex/dist/katex.min.css';
import '../styles/RootLocusViewer.css';


/* ======================================================================
   Theme hook
   ====================================================================== */
function useTheme() {
  const [theme, setTheme] = useState(() =>
    document.documentElement.getAttribute('data-theme') || 'dark'
  );
  useEffect(() => {
    const observer = new MutationObserver(() => {
      setTheme(document.documentElement.getAttribute('data-theme') || 'dark');
    });
    observer.observe(document.documentElement, {
      attributes: true,
      attributeFilter: ['data-theme'],
    });
    return () => observer.disconnect();
  }, []);
  return theme;
}

/* ======================================================================
   TF Expression to LaTeX
   ====================================================================== */
function tfExprToLatex(expression) {
  if (!expression) return '';
  const expr = expression.trim();
  // Handle (num)/(den) or num/den
  const ratioMatch = expr.match(/^\(([^)]+)\)\s*\/\s*\(([^)]+)\)$/) ||
                     expr.match(/^([^/]+)\/(.+)$/);
  if (ratioMatch) {
    const num = ratioMatch[1].trim();
    const den = ratioMatch[2].trim();
    return `G(s) = \\frac{${num}}{${den}}`;
  }
  return `G(s) = ${expr}`;
}

/* ======================================================================
   Sub-components
   ====================================================================== */

function TransferFunctionBanner({ metadata, onImport, onParseExpression }) {
  const tf = metadata?.transfer_function;
  const stability = metadata?.stability;
  const error = metadata?.error;

  const [tfInput, setTfInput] = useState('');
  const [tfError, setTfError] = useState(null);
  const inputRef = useRef(null);

  const stabilityStyles = {
    stable: { bg: 'rgba(47, 122, 75, 0.15)', color: '#2f7a4b', label: 'Stable' },
    marginally_stable: { bg: 'rgba(160, 111, 12, 0.12)', color: '#a06f0c', label: 'Marginal' },  // #b5810f was 2.6:1 (BUG-271)
    unstable: { bg: 'rgba(184, 55, 47, 0.15)', color: '#b8372f', label: 'Unstable' },
  };
  const stab = stabilityStyles[stability] || stabilityStyles.stable;

  // KaTeX preview
  const latexPreview = useMemo(() => {
    if (tfInput.trim()) {
      const latex = tfExprToLatex(tfInput);
      try {
        return katex.renderToString(latex, { throwOnError: false, displayMode: false });
      } catch {
        return null;
      }
    }
    // Show current TF from metadata
    if (tf?.num_display && tf?.den_display) {
      const latex = `G(s) = \\frac{${tf.num_display}}{${tf.den_display}}`;
      try {
        return katex.renderToString(latex, { throwOnError: false, displayMode: false });
      } catch {
        return null;
      }
    }
    return null;
  }, [tfInput, tf?.num_display, tf?.den_display]);

  const handleSubmit = useCallback(() => {
    const expr = tfInput.trim();
    if (!expr) return;
    setTfError(null);
    if (onParseExpression) {
      onParseExpression(expr);
    }
  }, [tfInput, onParseExpression]);

  const handleKeyDown = useCallback((e) => {
    if (e.key === 'Enter') {
      e.preventDefault();
      handleSubmit();
    }
  }, [handleSubmit]);

  return (
    <div className="rl-tf-banner">
      <div className="rl-tf-input-area">
        <div className="rl-tf-input-row">
          <label className="rl-tf-input-label">G(s)</label>
          <input
            ref={inputRef}
            className="rl-tf-input"
            type="text"
            value={tfInput}
            onChange={(e) => setTfInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="e.g. (s+1)/(s^2+2s+1)"
            spellCheck={false}
          />
          <button className="rl-tf-apply-btn" onClick={handleSubmit}>Apply</button>
        </div>
        {latexPreview && (
          <div
            className="rl-tf-preview"
            dangerouslySetInnerHTML={{ __html: latexPreview }}
          />
        )}
        {(tfError || error) && (
          <div className="rl-error-banner">{tfError || error}</div>
        )}
      </div>

      <div className="rl-tf-badges">
        <span className="rl-stability-badge" style={{ background: stab.bg, color: stab.color }}>
          {stab.label}
        </span>
        {tf?.system_type != null && (
          <span className="rl-type-badge">Type {tf.system_type}</span>
        )}
        {tf?.order != null && (
          <span className="rl-order-badge">Order {tf.order}</span>
        )}
        <button className="rl-import-btn" onClick={onImport} title="Import TF from Block Diagram Builder">
          Import BDB
        </button>
      </div>
    </div>
  );
}

function MetricsStrip({ metrics, currentK }) {
  const fmt = (val, dec = 3) => {
    if (val == null) return '—';
    if (typeof val !== 'number' || !isFinite(val)) return '∞';
    return val.toFixed(dec);
  };

  const cards = [
    { label: 'K', value: fmt(currentK, 2), color: '#b5810f' },
    { label: 'ζ', value: fmt(metrics?.damping_ratio), color: '#1d3f6e' },
    { label: 'ωₙ', value: fmt(metrics?.natural_freq), unit: 'rad/s', color: '#2f7a4b' },
    { label: 'OS%', value: fmt(metrics?.percent_overshoot, 1), color: '#b8372f' },
    { label: 'tₛ', value: fmt(metrics?.settling_time, 2), unit: 's', color: '#6d4a9c' },
    { label: 'tᵣ', value: fmt(metrics?.rise_time, 2), unit: 's', color: '#2f7c8a' },
    { label: 'GM', value: fmt(metrics?.gain_margin_db, 1), unit: 'dB', color: '#dc6a2a' },
    { label: 'PM', value: fmt(metrics?.phase_margin_deg, 1), unit: '°', color: '#a8456f' },
  ];

  return (
    <div className="rl-metrics-strip">
      {cards.map((card, i) => (
        <div key={i} className="rl-metric-chip" style={{ borderColor: card.color }}>
          <span className="rl-metric-chip-value">{card.value}</span>
          {card.unit && <span className="rl-metric-chip-unit">{card.unit}</span>}
          <span className="rl-metric-chip-label">{card.label}</span>
        </div>
      ))}
    </div>
  );
}

function AnimationControlBar({
  isPlaying, onPlayPause, onReset, speed, onSpeedChange,
  currentK, progress, onSeek,
}) {
  const handleBarClick = useCallback((e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const fraction = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    onSeek?.(fraction);
  }, [onSeek]);

  return (
    <div className="rl-animation-bar">
      <div className="rl-anim-controls">
        <button
          className="rl-anim-btn rl-anim-play"
          onClick={onPlayPause}
          title={isPlaying ? 'Pause' : 'Play'}
        >
          {isPlaying ? '⏸' : '▶'}
        </button>
        <button className="rl-anim-btn rl-anim-reset" onClick={onReset} title="Reset">↺</button>
      </div>

      <div className="rl-anim-speed">
        {[0.5, 1, 2, 4].map(s => (
          <button
            key={s}
            className={`rl-speed-btn ${speed === s ? 'active' : ''}`}
            onClick={() => onSpeedChange(s)}
          >
            {s}x
          </button>
        ))}
      </div>

      <div className="rl-anim-progress-area">
        <div
          className="rl-anim-progress-track"
          onClick={handleBarClick}
          title="Click to seek"
        >
          <div
            className="rl-anim-progress-fill"
            style={{ width: `${(progress || 0) * 100}%` }}
          />
          <div
            className="rl-anim-progress-thumb"
            style={{ left: `${(progress || 0) * 100}%` }}
          />
        </div>
        <span className="rl-anim-k-display">
          K = <strong>{(currentK ?? 0).toFixed(3)}</strong>
        </span>
      </div>
    </div>
  );
}

function RouthTablePanel({ routhTable }) {
  const [isOpen, setIsOpen] = useState(true);
  if (!routhTable || !routhTable.rows || routhTable.rows.length === 0) return null;

  const { rows, powers, first_column, sign_changes, flags, stable } = routhTable;
  const flagMap = {};
  (flags || []).forEach(f => { flagMap[f.row] = f; });

  return (
    <div className="rl-routh-panel">
      <button className="rl-section-toggle" onClick={() => setIsOpen(!isOpen)}>
        <span>{isOpen ? '▾' : '▸'} Routh-Hurwitz Table</span>
        <span className={`rl-routh-result ${stable ? (routhTable.marginal ? 'marginal' : 'stable') : 'unstable'}`}>
          {stable
            ? (routhTable.marginal ? 'Marginal' : 'Stable')
            : (sign_changes > 0 ? `${sign_changes} RHP pole${sign_changes !== 1 ? 's' : ''}` : 'Unstable (repeated jω roots)')}
        </span>
      </button>
      {isOpen && (
        <div className="rl-routh-content">
          <table className="rl-routh-table">
            <tbody>
              {rows.map((row, i) => {
                const prevSign = i > 0 ? Math.sign(first_column[i - 1]) : Math.sign(first_column[0]);
                const currSign = Math.sign(first_column[i]);
                const signChange = i > 0 && prevSign !== 0 && currSign !== 0 && prevSign !== currSign;
                const flag = flagMap[i];

                return (
                  <tr key={i} className={flag ? 'rl-routh-flagged' : ''}>
                    <td className="rl-routh-power">{powers[i]}</td>
                    {row.map((val, j) => (
                      <td
                        key={j}
                        className={`rl-routh-cell ${j === 0 && signChange ? 'sign-change' : ''}`}
                      >
                        {Math.abs(val) < 1e-10 ? '0' : val.toFixed(3)}
                      </td>
                    ))}
                    {flag && (
                      <td className="rl-routh-flag">
                        {flag.type === 'epsilon' ? 'ε' : 'aux'}
                      </td>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
          <div className="rl-routh-summary">
            {sign_changes} sign change{sign_changes !== 1 ? 's' : ''} in first column
            → {sign_changes} RHP pole{sign_changes !== 1 ? 's' : ''}
          </div>
        </div>
      )}
    </div>
  );
}

function StabilityRangesBar({ stabilityRanges, currentK, kMax }) {
  if (!stabilityRanges || !stabilityRanges.ranges || stabilityRanges.ranges.length === 0) return null;

  const { ranges, crossings } = stabilityRanges;
  const maxK = kMax || 100;
  // end === null means the range is unbounded (backend analyses all K > 0,
  // not just up to K max — BUG-270); the bar shows the [0, K max] window
  const fmtEnd = (r) => (r.end == null ? '∞' : r.end.toFixed(1));

  return (
    <div className="rl-stability-ranges">
      <div className="rl-section-heading">Stability Ranges</div>
      <div className="rl-stability-bar-container">
        <div className="rl-stability-bar">
          {ranges.map((r, i) => {
            const lo = Math.min(r.start, maxK);
            const hi = Math.min(r.end == null ? maxK : r.end, maxK);
            const width = ((hi - lo) / maxK) * 100;
            if (width <= 0) return null;
            return (
              <div
                key={i}
                className={`rl-stability-segment ${r.stable ? 'stable' : 'unstable'}`}
                style={{ width: `${width}%` }}
                title={`K ∈ [${r.start.toFixed(1)}, ${fmtEnd(r)}] — ${r.stable ? 'Stable' : 'Unstable'}`}
              />
            );
          })}
          {currentK != null && maxK > 0 && (
            <div
              className="rl-stability-k-marker"
              style={{ left: `${Math.min((currentK / maxK) * 100, 100)}%` }}
            />
          )}
        </div>
        <div className="rl-stability-labels">
          <span>K = 0</span>
          <span>K = {maxK}</span>
        </div>
      </div>
      <div className="rl-stability-ranges-text">
        {ranges.map((r, i) => (
          <div key={i} className={`rl-stability-range-item ${r.stable ? 'stable' : 'unstable'}`}>
            {r.stable ? '●' : '●'} K ∈ [{r.start.toFixed(1)}, {fmtEnd(r)}]
            — {r.stable ? 'Stable' : 'Unstable'}
          </div>
        ))}
      </div>
      {crossings && crossings.length > 0 && (
        <div className="rl-stability-crossings">
          {crossings.map((c, i) => (
            <div key={i} className="rl-crossing-item">
              jω crossing at K = {c.k.toFixed(2)}, ω = ±{c.omega.toFixed(3)} rad/s
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function CLPolesReadout({ clPoles }) {
  if (!clPoles || clPoles.length === 0) return null;

  const formatPole = (p) => {
    const re = p.real?.toFixed(3);
    const im = p.imag;
    if (Math.abs(im) < 0.001) return `${re}`;
    const sign = im >= 0 ? '+' : '-';
    return `${re} ${sign} ${Math.abs(im).toFixed(3)}j`;
  };

  return (
    <div className="rl-cl-poles">
      <div className="rl-cl-poles-heading">Closed-Loop Poles</div>
      <div className="rl-cl-poles-list">
        {clPoles.map((p, i) => {
          const isUnstable = p.real > 0.001;
          return (
            <span key={i} className={`rl-cl-pole-chip ${isUnstable ? 'unstable' : 'stable'}`}>
              {formatPole(p)}
            </span>
          );
        })}
      </div>
    </div>
  );
}

function SpecialPointsPanel({ specialPoints }) {
  if (!specialPoints) return null;

  const { breakaway, jw_crossings, asymptotes, departure_angles, arrival_angles } = specialPoints;
  const hasContent = (breakaway?.length > 0) || (jw_crossings?.length > 0) ||
                     (asymptotes?.angles?.length > 0) || (departure_angles?.length > 0) ||
                     (arrival_angles?.length > 0);

  if (!hasContent) return null;

  return (
    <div className="rl-special-content">
      {breakaway?.length > 0 && (
        <div className="rl-special-section">
          <div className="rl-special-heading">Breakaway / Break-in</div>
          {breakaway.map((bp, i) => (
            <div key={i} className="rl-special-item">
              s = {bp.s?.real?.toFixed(3)} &nbsp; K = {bp.K?.toFixed(3)}
            </div>
          ))}
        </div>
      )}
      {jw_crossings?.length > 0 && (
        <div className="rl-special-section">
          <div className="rl-special-heading">jω-Axis Crossings</div>
          {jw_crossings.map((jw, i) => (
            <div key={i} className="rl-special-item">
              ω = ±{jw.omega?.toFixed(3)} rad/s &nbsp; K = {jw.K?.toFixed(2)}
            </div>
          ))}
        </div>
      )}
      {asymptotes?.angles?.length > 0 && (
        <div className="rl-special-section">
          <div className="rl-special-heading">Asymptotes ({asymptotes.n} branches)</div>
          <div className="rl-special-item">Centroid: σ = {asymptotes.centroid?.toFixed(3)}</div>
          <div className="rl-special-item">
            Angles: {asymptotes.angles.map(a => `${a.toFixed(0)}°`).join(', ')}
          </div>
        </div>
      )}
      {departure_angles?.length > 0 && (
        <div className="rl-special-section">
          <div className="rl-special-heading">Departure Angles</div>
          {departure_angles.map((da, i) => (
            <div key={i} className="rl-special-item">
              at ({da.pole?.real?.toFixed(2)} + {da.pole?.imag?.toFixed(2)}j): {da.angle_deg?.toFixed(1)}°
            </div>
          ))}
        </div>
      )}
      {arrival_angles?.length > 0 && (
        <div className="rl-special-section">
          <div className="rl-special-heading">Arrival Angles</div>
          {arrival_angles.map((aa, i) => (
            <div key={i} className="rl-special-item">
              at ({aa.zero?.real?.toFixed(2)} + {aa.zero?.imag?.toFixed(2)}j): {aa.angle_deg?.toFixed(1)}°
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

/* ======================================================================
   Main Component
   ====================================================================== */

export default function RootLocusViewer({
  metadata,
  plots,
  currentParams,
  onParamChange,
  onButtonClick,
  onMetadataChange,
  simId,
  isUpdating,
}) {
  const theme = useTheme();
  const isDark = theme === 'dark';
  const [activeTab, setActiveTab] = useState('splane');
  const [toastMessage, setToastMessage] = useState(null);

  // Animation state
  const [isPlaying, setIsPlaying]   = useState(false);
  const [animActive, setAnimActive] = useState(false); // true once play has been engaged
  const [animSpeed, setAnimSpeed]   = useState(1);
  const [animIndex, setAnimIndex]   = useState(0);
  const animRef  = useRef(null);
  const trailRef = useRef([]);
  const locusDataRef = useRef(null);
  // Separate plots by ID
  const splanePlot = useMemo(() => plots?.find(p => p.id === 'root_locus'), [plots]);
  const stepPlot = useMemo(() => plots?.filter(p => p.id === 'step_response') || [], [plots]);
  const perfPlot = useMemo(() => plots?.filter(p => p.id === 'performance_vs_k') || [], [plots]);

  // Extract metadata
  const metrics = metadata?.metrics;
  const specialPoints = metadata?.special_points;
  const currentK = metadata?.current_K;
  const clPoles = metadata?.cl_poles;
  const routhTable = metadata?.routh_table;
  const stabilityRanges = metadata?.stability_ranges;
  const locusData = metadata?.locus_data;
  locusDataRef.current = locusData;
  const kMax = currentParams?.k_max || 100;

  // ====================================================================
  // Animation logic
  // ====================================================================
  const totalFrames = locusData?.k_values?.length || 0;

  const animatedK = useMemo(() => {
    if (!locusData || !locusData.k_values || animIndex >= locusData.k_values.length) return currentK;
    return locusData.k_values[animIndex];
  }, [locusData, animIndex, currentK]);

  const animatedPoles = useMemo(() => {
    if (!locusData || !locusData.branches || animIndex >= totalFrames) return null;
    return locusData.branches.map(branch => branch[animIndex]).filter(p => p != null);
  }, [locusData, animIndex, totalFrames]);

  // ── Reset animation when TF or k_max changes ─────────────────────────
  // locusData is a brand-new object reference on every response (always rebuilt
  // server-side), so we can't use it directly as a dependency — it would reset
  // animIndex on every gain_K slider move. Instead derive a stable key from
  // the TF display strings and k_max, which only change when the locus itself changes.
  const locusKey = useMemo(
    () => {
      const tf = metadata?.transfer_function;
      return `${tf?.num_display}|${tf?.den_display}|${currentParams?.k_max}`;
    },
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [metadata?.transfer_function?.num_display, metadata?.transfer_function?.den_display, currentParams?.k_max],
  );

  useEffect(() => {
    setAnimIndex(0);
    setAnimActive(false);
    trailRef.current = [];
  }, [locusKey]); // fires only when TF or k_max changes, not on gain_K moves

  // ── Effect A: trail accumulation (must run before Effect B) ──────────
  // ── Trail accumulation ─────────────────────────────────────────────────
  useEffect(() => {
    if (animatedPoles && isPlaying) {
      trailRef.current = [...trailRef.current, animatedPoles].slice(-25);
    }
  }, [animatedPoles, isPlaying]);

  // ── Sync K to backend (called only on pause / stop / seek) ────────────
  const syncKToBackend = useCallback((k) => {
    if (k != null && onParamChange) {
      onParamChange('gain_K', Math.abs(k));
    }
  }, [onParamChange]);

  // ── rAF animation loop ────────────────────────────────────────────────
  // Purely frontend-side: only increments animIndex. No backend calls.
  // K is synced to the backend only when animation pauses, stops, or seeks.
  // Uses locusDataRef (not locusData) to avoid restarting the loop on
  // every backend response — locusData is a new object reference each time.
  const animDoneRef = useRef(false);

  useEffect(() => {
    if (!isPlaying || totalFrames === 0) {
      if (animRef.current) cancelAnimationFrame(animRef.current);
      return;
    }

    let lastTime = 0;
    const stepsPerSecond = 30 * animSpeed;
    animDoneRef.current = false;

    const tick = (timestamp) => {
      if (!lastTime) lastTime = timestamp;
      const dt = timestamp - lastTime;

      if (dt >= 1000 / stepsPerSecond) {
        lastTime = timestamp;
        setAnimIndex(prev => {
          if (prev + 1 >= totalFrames) {
            animDoneRef.current = true;
            return prev;
          }
          return prev + 1;
        });

        // Stop animation after reaching the end (checked via ref to
        // avoid calling setIsPlaying inside the state updater)
        if (animDoneRef.current) {
          setIsPlaying(false);
          setAnimActive(false);
          const finalK = locusDataRef.current?.k_values?.[totalFrames - 1];
          if (finalK != null) syncKToBackend(finalK);
          return;
        }
      }

      animRef.current = requestAnimationFrame(tick);
    };

    animRef.current = requestAnimationFrame(tick);
    return () => {
      if (animRef.current) cancelAnimationFrame(animRef.current);
    };
  }, [isPlaying, animSpeed, totalFrames, syncKToBackend]);

  const handlePlayPause = useCallback(() => {
    if (isPlaying) {
      // Pausing — sync current animated K to backend, clear anim overlay
      setAnimActive(false);
      const k = locusDataRef.current?.k_values?.[animIndex];
      if (k != null) syncKToBackend(k);
    } else {
      if (animIndex >= totalFrames - 1) {
        // Restarting from end — reset
        setAnimIndex(0);
        trailRef.current = [];
      }
      setAnimActive(true);
    }
    setIsPlaying(prev => !prev);
  }, [isPlaying, animIndex, totalFrames, syncKToBackend]);

  const handleReset = useCallback(() => {
    setIsPlaying(false);
    setAnimIndex(0);
    setAnimActive(false);
    trailRef.current = [];
    const k = locusDataRef.current?.k_values?.[0];
    if (k != null) syncKToBackend(k);
  }, [syncKToBackend]);

  const handleSeek = useCallback((fraction) => {
    if (totalFrames === 0) return;
    const idx = Math.max(0, Math.min(Math.round(fraction * (totalFrames - 1)), totalFrames - 1));
    setAnimIndex(idx);
    setAnimActive(true);
    if (isPlaying) setIsPlaying(false);
    const k = locusDataRef.current?.k_values?.[idx];
    if (k != null) syncKToBackend(k);
  }, [totalFrames, isPlaying, syncKToBackend]);

  // ====================================================================
  // Click-to-select-K on s-plane
  // ====================================================================
  const handleSplaneClick = useCallback((event) => {
    if (isUpdating) return;
    if (!event?.points?.[0]) return;

    const { x, y } = event.points[0];
    if (isPlaying) {
      setIsPlaying(false);
    }
    if (onButtonClick) {
      onButtonClick('click_select_k', { sigma: x, omega: y });
    }
  }, [onButtonClick, isUpdating, isPlaying]);

  // ====================================================================
  // Import from Block Diagram Builder
  // ====================================================================
  const handleImport = useCallback(() => {
    const toast = (msg, ms = 3500) => { setToastMessage(msg); setTimeout(() => setToastMessage(null), ms); };
    try {
      // Block Diagram Builder's "Export to Signal Scope" writes 'sfs_diagram';
      // this used to read 'blockDiagram_export', which nothing writes, so the
      // import always said "No diagram found" (BUG-272).
      const stored = localStorage.getItem('sfs_diagram') || localStorage.getItem('blockDiagram_export');
      if (!stored) {
        toast('No diagram found. Use "Export to Signal Scope" in Block Diagram Builder first.');
        return;
      }
      const data = JSON.parse(stored);
      if (data.system_type === 'dt') {
        toast('The exported diagram is discrete-time (H(z)); this root locus works on H(s).', 4500);
        return;
      }
      const expr = data.transfer_function?.expression;
      const num = data.numerator || data.overall_tf?.numerator;
      const den = data.denominator || data.overall_tf?.denominator;
      if (expr && onButtonClick) {
        onButtonClick('parse_expression', { expression: expr });
        toast(`Imported H(s) = ${expr}`, 2500);
      } else if (num && den && onButtonClick) {
        onButtonClick('import_tf', { numerator: num, denominator: den });
        toast('Transfer function imported!', 2000);
      } else {
        toast('The saved diagram has no transfer function — re-export it from Block Diagram Builder.');
      }
    } catch (e) {
      setToastMessage('Import failed: ' + e.message);
      setTimeout(() => setToastMessage(null), 3000);
    }
  }, [onButtonClick]);

  // ====================================================================
  // Parse expression
  // ====================================================================
  const handleParseExpression = useCallback((expr) => {
    if (onButtonClick) {
      onButtonClick('parse_expression', { expression: expr });
    }
  }, [onButtonClick]);

  // ====================================================================
  // S-plane plot data
  //
  // Backend data includes branches, OL poles/zeros, CL poles at current K.
  // During animation, we append trail + animated pole overlay traces.
  // autorange: false in the backend layout locks the scale.
  // uirevision preserves zoom/pan across updates.
  // ====================================================================
  // ── Layout: STABLE during animation ───────────────────────────────────
  // Only recalculates when backend plot or theme changes — never during
  // animation frames. This ensures Plotly receives the SAME layout object
  // reference during animation, preventing scaleanchor from rescaling axes.
  const splaneLayout = useMemo(() => {
    if (!splanePlot) return {};

    const layout = {
      ...(splanePlot.layout || {}),
      uirevision: 'root-locus-splane',
    };

    if (!isDark) {
      layout.paper_bgcolor = 'rgba(244, 240, 227,0.98)';
      layout.plot_bgcolor  = '#f4f0e3';
      layout.font = { ...layout.font, color: '#0e1626' };
      if (layout.xaxis) {
        layout.xaxis = {
          ...layout.xaxis,
          gridcolor:     'rgba(106, 112, 128,0.2)',
          zerolinecolor: 'rgba(106, 112, 128,0.5)',
        };
      }
      if (layout.yaxis) {
        layout.yaxis = {
          ...layout.yaxis,
          gridcolor:     'rgba(106, 112, 128,0.2)',
          zerolinecolor: 'rgba(106, 112, 128,0.5)',
        };
      }
      if (layout.shapes) {
        layout.shapes = layout.shapes.map(s =>
          s.fillcolor?.includes('239, 68, 68')
            ? { ...s, fillcolor: 'rgba(184, 55, 47,0.03)' }
            : s,
        );
      }
    }

    return layout;
  }, [splanePlot, isDark]);

  // ── Data: DYNAMIC during animation ─────────────────────────────────────
  // Recalculates on every animation frame, but the layout stays frozen.
  const splaneData = useMemo(() => {
    if (!splanePlot) return [];

    const data = [...(splanePlot.data || [])];

    // During animation: add trail + animated CL poles
    if (animActive && animatedPoles && animatedPoles.length > 0) {
      const trail = trailRef.current;
      const trailX = [];
      const trailY = [];
      const trailClr = [];
      trail.forEach((poles, ti) => {
        const alpha = 0.06 + 0.60 * (ti / Math.max(trail.length - 1, 1));
        poles.forEach(p => {
          trailX.push(p.re);
          trailY.push(p.im);
          trailClr.push(`rgba(0,217,255,${alpha.toFixed(2)})`);
        });
      });
      if (trailX.length > 0) {
        data.push({
          x: trailX, y: trailY,
          type: 'scatter', mode: 'markers',
          marker: { symbol: 'circle', size: 6, color: trailClr },
          showlegend: false,
          hoverinfo: 'skip',
        });
      }
      data.push({
        x: animatedPoles.map(p => p.re),
        y: animatedPoles.map(p => p.im),
        type: 'scatter', mode: 'markers',
        marker: {
          symbol: 'circle', size: 12,
          color: '#4d7fb3',
          line: { width: 2, color: '#f4f0e3' },
        },
        showlegend: false,
        hovertemplate: 'σ = %{x:.3f}<br>jω = %{y:.3f}<extra>CL Pole</extra>',
      });
    }

    return data;
  }, [splanePlot, animActive, animatedPoles]);

  const splaneConfig = useMemo(() => ({
    responsive: true,
    displayModeBar: true,
    modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d'],
    displaylogo: false,
    toImageButtonOptions: { format: 'png', filename: 'root_locus', height: 800, width: 1200 },
  }), []);

  // Show animated K during active animation, otherwise the backend's current K
  const displayK = animActive ? (animatedK ?? currentK) : currentK;
  const progress = totalFrames > 0 ? animIndex / totalFrames : 0;

  // ====================================================================
  // Render
  // ====================================================================

  // Memoize layout with height baked in so <Plot> receives a stable reference
  const splaneLayout600 = useMemo(
    () => ({ ...splaneLayout, height: 600 }),
    [splaneLayout],
  );
  const splaneLayout400 = useMemo(
    () => ({ ...splaneLayout, height: 400 }),
    [splaneLayout],
  );

  const splanePlotComponent = (height) => (
    <div className="rl-splane-container" style={height ? { minHeight: height } : undefined}>
      {splaneData.length > 0 ? (
        <Plot
          data={splaneData}
          layout={height === 400 ? splaneLayout400 : splaneLayout600}
          config={splaneConfig}
          onClick={handleSplaneClick}
          useResizeHandler
          style={{ width: '100%', height: '100%' }}
        />
      ) : (
        <div className="rl-empty-plot">
          {metadata?.error || 'No root locus data'}
        </div>
      )}
    </div>
  );

  return (
    <div className={`root-locus-viewer ${isDark ? 'dark' : 'light'}`}>
      {/* 1. TF Banner with inline expression input */}
      <TransferFunctionBanner
        metadata={metadata}
        onImport={handleImport}
        onParseExpression={handleParseExpression}
      />

      {toastMessage && <div className="rl-toast">{toastMessage}</div>}
      {isUpdating && <div className="rl-updating-bar" />}

      {/* Desktop layout */}
      <div className="rl-desktop-only">
        {/* 2. S-plane — full width, tall */}
        {splanePlotComponent(600)}
        <div className="rl-splane-hint">
          Click on a branch to select K · Press ▶ to animate · Click the scrubber to seek
        </div>

        {/* 3. Animation controls */}
        <AnimationControlBar
          isPlaying={isPlaying}
          onPlayPause={handlePlayPause}
          onReset={handleReset}
          speed={animSpeed}
          onSpeedChange={setAnimSpeed}
          currentK={displayK}
          progress={progress}
          onSeek={handleSeek}
        />

        {/* 4. Horizontal metrics strip */}
        <MetricsStrip metrics={metrics} currentK={displayK} />

        {/* 5. Step Response + Stability Analysis side by side */}
        <div className="rl-analysis-row">
          <div className="rl-step-section">
            <PlotDisplay plots={stepPlot} />
          </div>
          <div className="rl-stability-section">
            <RouthTablePanel routhTable={routhTable} />
            <StabilityRangesBar
              stabilityRanges={stabilityRanges}
              currentK={displayK}
              kMax={kMax}
            />
          </div>
        </div>

        {/* 6. Collapsible CL Poles + Special Points */}
        <details className="rl-details-collapsible">
          <summary className="rl-details-summary">
            Closed-Loop Poles &amp; Construction Rules
          </summary>
          <div className="rl-details-content">
            <CLPolesReadout clPoles={clPoles} />
            <SpecialPointsPanel specialPoints={specialPoints} />
          </div>
        </details>

        {/* 7. Performance vs K sweep (full width) */}
        <div className="rl-perf-section">
          <PlotDisplay plots={perfPlot} />
        </div>
      </div>

      {/* Mobile layout */}
      <div className="rl-mobile-only">
        <div className="rl-mobile-tabs">
          {[
            { key: 'splane',    label: 'S-Plane'   },
            { key: 'response',  label: 'Response'  },
            { key: 'stability', label: 'Stability' },
            { key: 'analysis',  label: 'Analysis'  },
          ].map(tab => (
            <button
              key={tab.key}
              className={`rl-mobile-tab ${activeTab === tab.key ? 'active' : ''}`}
              onClick={() => setActiveTab(tab.key)}
            >
              {tab.label}
            </button>
          ))}
        </div>

        {activeTab === 'splane' && (
          <>
            {splanePlotComponent(400)}
            <AnimationControlBar
              isPlaying={isPlaying}
              onPlayPause={handlePlayPause}
              onReset={handleReset}
              speed={animSpeed}
              onSpeedChange={setAnimSpeed}
              currentK={displayK}
              progress={progress}
              onSeek={handleSeek}
            />
            <MetricsStrip metrics={metrics} currentK={displayK} />
          </>
        )}
        {activeTab === 'response' && (
          <div className="rl-mobile-response">
            <PlotDisplay plots={stepPlot} />
            <PlotDisplay plots={perfPlot} />
          </div>
        )}
        {activeTab === 'stability' && (
          <div className="rl-mobile-stability">
            <RouthTablePanel routhTable={routhTable} />
            <StabilityRangesBar stabilityRanges={stabilityRanges} currentK={displayK} kMax={kMax} />
          </div>
        )}
        {activeTab === 'analysis' && (
          <div className="rl-mobile-analysis">
            <CLPolesReadout clPoles={clPoles} />
            <SpecialPointsPanel specialPoints={specialPoints} />
          </div>
        )}
      </div>
    </div>
  );
}
