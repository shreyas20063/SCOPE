/**
 * SamplingReconstructionViewer — Redesigned
 *
 * Layout:
 *   1. NyquistGauge   — SVG frequency bar showing fmax vs fs/2
 *   2. Info Cards      — fs, fmax, fs/2, Nyquist ratio
 *   3. Dual plots      — Time domain (left) + Frequency spectrum (right)
 *   4. Reconstruction  — Full-width, shown when methods toggled on
 *   5. Error plot      — Full-width, optional
 */

import React, { useMemo } from 'react';
import Plot from './ThemedPlot';
import './SamplingReconstructionViewer.css';

/* -----------------------------------------------------------------------
   Theme hook
   ----------------------------------------------------------------------- */
function useTheme() {
  const [theme, setTheme] = React.useState(() =>
    document.documentElement.getAttribute('data-theme') || 'dark'
  );

  React.useEffect(() => {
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

/* -----------------------------------------------------------------------
   NyquistGauge — SVG frequency bar
   ----------------------------------------------------------------------- */
const GAUGE_W = 700;
const GAUGE_H = 72;
const PAD = 60;
const BAR_Y = 40;
const BAR_H = 10;

function NyquistGauge({ samplingInfo, theme }) {
  const isDark = theme === 'dark';

  if (!samplingInfo) return null;

  const {
    sampling_frequency: fs,
    nyquist_frequency: nyquist,
    max_signal_frequency: fmax,
    is_above_nyquist: isSafe,
    is_critical: isCritical,
    margin_hz: margin,
  } = samplingInfo;

  const maxFreq = Math.max(fs * 1.3, fmax * 2.5, 30);
  const toX = (f) => PAD + (f / maxFreq) * (GAUGE_W - 2 * PAD);

  const fmaxX = toX(fmax);
  const nyquistX = toX(nyquist);
  const fsX = toX(fs);

  // Decide label positions to avoid overlap
  const fmaxLabel = { x: fmaxX, anchor: 'middle', above: true };
  const nyquistLabel = { x: nyquistX, anchor: 'middle', above: false };

  // If fmax and nyquist markers are too close, stagger labels
  const tooClose = Math.abs(fmaxX - nyquistX) < 55;

  const statusColor = isSafe ? '#2f7a4b' : isCritical ? '#a06f0c' : '#b8372f';
  const absMargin = Math.abs(margin ?? 0).toFixed(1);
  const statusText = isSafe
    ? `SAFE: ${absMargin} Hz margin above Nyquist`
    : isCritical
      ? 'CRITICAL: fs = 2·fmax exactly; samples can miss the signal (needs fs > 2·fmax)'
      : `ALIASING: fmax exceeds fs/2 by ${absMargin} Hz`;

  return (
    <div className="sr-nyquist-gauge">
      <svg
        viewBox={`0 0 ${GAUGE_W} ${GAUGE_H}`}
        preserveAspectRatio="xMidYMid meet"
      >
        {/* Background bar */}
        <rect
          x={PAD} y={BAR_Y}
          width={GAUGE_W - 2 * PAD} height={BAR_H}
          rx={BAR_H / 2}
          fill={isDark ? '#0e1626' : '#dde0e7'}
        />

        {/* Safe zone fill: 0 to min(fmax, nyquist) */}
        <rect
          x={PAD} y={BAR_Y}
          width={Math.max(0, toX(Math.min(fmax, nyquist)) - PAD)}
          height={BAR_H}
          rx={BAR_H / 2}
          fill="rgba(47, 122, 75, 0.25)"
        />

        {/* Aliasing danger zone: nyquist to fmax */}
        {!isSafe && (
          <rect
            x={nyquistX} y={BAR_Y - 3}
            width={Math.max(0, fmaxX - nyquistX)}
            height={BAR_H + 6}
            rx={3}
            fill="rgba(184, 55, 47, 0.18)"
            stroke="rgba(184, 55, 47, 0.35)"
            strokeWidth={1}
          />
        )}

        {/* Marker: fmax */}
        <line
          x1={fmaxX} y1={BAR_Y - 12} x2={fmaxX} y2={BAR_Y + BAR_H + 4}
          stroke="#b5810f" strokeWidth={2}
        />
        <text
          x={fmaxLabel.x}
          y={tooClose ? BAR_Y - 16 : BAR_Y - 16}
          textAnchor={fmaxLabel.anchor}
          fontSize="9.5" fill="#b5810f" fontWeight="600"
          fontFamily="'EB Garamond', Georgia, serif" fontSizeAdjust="0.46"
        >
          fmax={fmax} Hz
        </text>

        {/* Marker: fs/2 (Nyquist) */}
        <line
          x1={nyquistX} y1={BAR_Y - 12} x2={nyquistX} y2={BAR_Y + BAR_H + 4}
          stroke={statusColor} strokeWidth={2.5}
        />
        <text
          x={nyquistLabel.x}
          y={tooClose ? BAR_Y + BAR_H + 16 : BAR_Y + BAR_H + 16}
          textAnchor={nyquistLabel.anchor}
          fontSize="9.5" fill={statusColor} fontWeight="600"
          fontFamily="'EB Garamond', Georgia, serif" fontSizeAdjust="0.46"
        >
          fs/2={nyquist} Hz
        </text>

        {/* Marker: fs (lighter, dashed) */}
        <line
          x1={fsX} y1={BAR_Y - 6} x2={fsX} y2={BAR_Y + BAR_H + 4}
          stroke="#6d4a9c" strokeWidth={1.5}
          strokeDasharray="4,3"
        />
        <text
          x={fsX} y={BAR_Y + BAR_H + 16}
          textAnchor="middle"
          fontSize="8.5" fill="#6d4a9c"
          fontFamily="'EB Garamond', Georgia, serif" fontSizeAdjust="0.46"
        >
          fs={fs}
        </text>

        {/* Status message */}
        <text
          x={GAUGE_W / 2} y={12}
          textAnchor="middle"
          fontSize="10.5" fill={statusColor} fontWeight="600"
          fontFamily="'EB Garamond', Georgia, serif" fontSizeAdjust="0.46"
        >
          {statusText}
        </text>
      </svg>
    </div>
  );
}

/* -----------------------------------------------------------------------
   Info Cards — 4 key metrics
   ----------------------------------------------------------------------- */
function SamplingInfoCards({ samplingInfo }) {
  if (!samplingInfo) return null;

  const {
    sampling_frequency: fs,
    nyquist_frequency: nyquist,
    max_signal_frequency: fmax,
    nyquist_ratio: ratio,
    num_samples,
    is_above_nyquist: isSafe,
    is_critical: isCritical,
  } = samplingInfo;

  const ratioColor = isSafe ? '#2f7a4b' : isCritical ? '#a06f0c' : '#b8372f';
  const ratioText = ratio >= 10 ? `${ratio.toFixed(0)}x` : `${ratio.toFixed(1)}x`;

  return (
    <div className="sr-info-row">
      <div className="sr-info-card" style={{ borderLeftColor: '#1d3f6e' }}>
        <span className="sr-card-label">Sampling Rate</span>
        <span className="sr-card-value" style={{ color: '#1d3f6e' }}>{fs} Hz</span>
        <span className="sr-card-note">N = {num_samples} samples</span>
      </div>

      <div className="sr-info-card" style={{ borderLeftColor: '#b5810f' }}>
        <span className="sr-card-label">Max Signal Freq</span>
        <span className="sr-card-value" style={{ color: '#b5810f' }}>{fmax} Hz</span>
        <span className="sr-card-note">Highest component</span>
      </div>

      <div className="sr-info-card" style={{ borderLeftColor: isSafe ? '#2f7a4b' : '#b8372f' }}>
        <span className="sr-card-label">Nyquist Freq</span>
        <span className="sr-card-value" style={{ color: isSafe ? '#2f7a4b' : '#b8372f' }}>
          {nyquist} Hz
        </span>
        <span className="sr-card-note">fs/2 — the limit</span>
      </div>

      <div className="sr-info-card" style={{ borderLeftColor: ratioColor }}>
        <span className="sr-card-label">Nyquist Ratio</span>
        <span className="sr-card-value" style={{ color: ratioColor }}>{ratioText}</span>
        <span className="sr-card-note">
          {isSafe ? 'fs/2 > fmax (safe)' : isCritical ? 'fs/2 = fmax (critical)' : 'fs/2 < fmax (aliased!)'}
        </span>
      </div>
    </div>
  );
}

/* -----------------------------------------------------------------------
   Reconstruction quality badges
   ----------------------------------------------------------------------- */
function ReconstructionBadges({ quality, currentParams }) {
  if (!quality) return null;

  const methods = [
    { key: 'zoh', color: '#b5810f', paramKey: 'show_zoh' },
    { key: 'linear', color: '#2f7a4b', paramKey: 'show_linear' },
    { key: 'sinc', color: '#6d4a9c', paramKey: 'show_sinc' },
  ];

  const active = methods.filter(m => currentParams?.[m.paramKey]);
  if (active.length === 0) return null;

  return (
    <div className="sr-recon-badges">
      {active.map(({ key, color }) => {
        const info = quality[key];
        if (!info) return null;
        const qClass = `sr-quality--${info.quality.toLowerCase()}`;
        return (
          <span key={key} className="sr-recon-badge" style={{ borderColor: color }}>
            <span className="sr-recon-method" style={{ color }}>{info.label}</span>
            <span className={`sr-recon-quality ${qClass}`}>{info.quality}</span>
          </span>
        );
      })}
    </div>
  );
}

/* -----------------------------------------------------------------------
   SRPlot — themed Plotly wrapper
   ----------------------------------------------------------------------- */
function SRPlot({ plot, theme, height = 320 }) {
  const isDark = theme === 'dark';

  const layout = useMemo(() => ({
    title: {
      text: plot.title || '',
      font: { color: isDark ? '#ebe5d2' : '#0e1626', size: 14 },
      x: 0.5,
      xanchor: 'center',
    },
    paper_bgcolor: isDark ? '#0e1626' : 'rgba(244, 240, 227, 0.98)',
    plot_bgcolor: isDark ? '#0e1626' : '#f4f0e3',
    font: {
      color: isDark ? '#dde0e7' : '#0e1626',
      family: '"EB Garamond", Georgia, serif',
      size: 12,
    },
    xaxis: {
      ...plot.layout?.xaxis,
      gridcolor: isDark ? 'rgba(58, 66, 82,0.4)' : 'rgba(106, 112, 128,0.2)',
      gridwidth: 1,
      zerolinecolor: isDark ? 'rgba(106, 112, 128,0.5)' : 'rgba(106, 112, 128,0.5)',
      zerolinewidth: 1.5,
      tickfont: { color: isDark ? '#6a7080' : '#3a4252', size: 11 },
      title: {
        text: plot.layout?.xaxis?.title || '',
        font: { color: isDark ? '#6a7080' : '#3a4252', size: 12 },
      },
      showline: true,
      linecolor: isDark ? '#3a4252' : '#c8ccd6',
      linewidth: 1,
    },
    yaxis: {
      ...plot.layout?.yaxis,
      gridcolor: isDark ? 'rgba(58, 66, 82,0.4)' : 'rgba(106, 112, 128,0.2)',
      gridwidth: 1,
      zerolinecolor: isDark ? 'rgba(106, 112, 128,0.5)' : 'rgba(106, 112, 128,0.5)',
      zerolinewidth: 1.5,
      tickfont: { color: isDark ? '#6a7080' : '#3a4252', size: 11 },
      title: {
        text: plot.layout?.yaxis?.title || '',
        font: { color: isDark ? '#6a7080' : '#3a4252', size: 12 },
      },
      showline: true,
      linecolor: isDark ? '#3a4252' : '#c8ccd6',
      linewidth: 1,
    },
    legend: {
      font: { color: isDark ? '#dde0e7' : '#0e1626', size: 11 },
      bgcolor: isDark ? 'rgba(14, 22, 38,0.9)' : 'rgba(244, 240, 227,0.9)',
      bordercolor: isDark ? '#3a4252' : '#dde0e7',
      borderwidth: 1,
      ...plot.layout?.legend,
    },
    shapes: plot.layout?.shapes,
    annotations: plot.layout?.annotations?.map(a => ({
      ...a,
      font: {
        ...a.font,
        color: isDark ? a.font?.color : a.font?.color,
      },
    })),
    margin: { t: 45, r: 25, b: 55, l: 60 },
    height,
    autosize: true,
    showlegend: true,
    datarevision: `${plot.id}-${plot.title}-${Date.now()}`,
    uirevision: plot.id,
  }), [plot, isDark, height]);

  const config = {
    responsive: true,
    displayModeBar: true,
    modeBarButtonsToRemove: ['lasso2d', 'select2d'],
    displaylogo: false,
  };

  return (
    <div className="sr-plot-card">
      <Plot
        data={plot.data || []}
        layout={layout}
        config={config}
        useResizeHandler={true}
        style={{ width: '100%', height: '100%' }}
      />
    </div>
  );
}

/* -----------------------------------------------------------------------
   Main Component
   ----------------------------------------------------------------------- */
function SamplingReconstructionViewer({ metadata, plots, currentParams }) {
  const theme = useTheme();

  if (!plots || plots.length === 0) {
    return (
      <div className="sr-viewer">
        <div className="sr-viewer-empty">
          <p>Loading Sampling & Reconstruction simulation...</p>
        </div>
      </div>
    );
  }

  const samplingInfo = metadata?.sampling_info;
  const quality = metadata?.reconstruction_quality;

  const samplingPlot = plots.find(p => p.id === 'sampling');
  const spectrumPlot = plots.find(p => p.id === 'spectrum');
  const reconstructionPlot = plots.find(p => p.id === 'reconstruction');
  const errorPlot = plots.find(p => p.id === 'error');

  const hasReconData = reconstructionPlot && reconstructionPlot.data?.length > 0;

  return (
    <div className="sr-viewer">
      {/* 1. Nyquist Gauge */}
      <NyquistGauge samplingInfo={samplingInfo} theme={theme} />

      {/* 2. Info cards */}
      <SamplingInfoCards samplingInfo={samplingInfo} />

      {/* 3. Dual plots: Time + Frequency */}
      <div className="sr-dual-plots">
        {samplingPlot && (
          <div className="sr-plot-half">
            <SRPlot plot={samplingPlot} theme={theme} height={340} />
          </div>
        )}
        {spectrumPlot && (
          <div className="sr-plot-half">
            <SRPlot plot={spectrumPlot} theme={theme} height={340} />
          </div>
        )}
      </div>

      {/* 4. Reconstruction comparison */}
      {hasReconData && (
        <div className="sr-reconstruction-section">
          <ReconstructionBadges quality={quality} currentParams={currentParams} />
          <SRPlot plot={reconstructionPlot} theme={theme} height={300} />
        </div>
      )}

      {/* 5. Error plot */}
      {errorPlot && errorPlot.data?.length > 0 && (
        <div className="sr-error-row">
          <SRPlot plot={errorPlot} theme={theme} height={250} />
        </div>
      )}
    </div>
  );
}

export default SamplingReconstructionViewer;
