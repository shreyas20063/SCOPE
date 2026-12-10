/**
 * ModulationViewer Component
 *
 * Custom viewer for Modulation Techniques simulation matching PyQt5 version.
 * Features three demo modes: AM, FM/PM, FDM with audio playback.
 */

import React, { useState, useCallback, useRef, useEffect, memo } from 'react';
import Plot from './ThemedPlot';
import './ModulationViewer.css';

function useTheme() {
  const [theme, setTheme] = useState(() =>
    document.documentElement.getAttribute('data-theme') || 'dark'
  );
  useEffect(() => {
    const obs = new MutationObserver(() =>
      setTheme(document.documentElement.getAttribute('data-theme') || 'dark')
    );
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
    return () => obs.disconnect();
  }, []);
  return theme;
}

/**
 * Tab navigation bar
 */
const TABS = [
  { id: 'am', label: 'Amplitude Modulation', color: '#1d3f6e' },
  { id: 'fm_pm', label: 'Frequency & Phase', color: '#2a6b42' },
  { id: 'fdm', label: 'Freq Division Mux', color: '#a06f0c' },
];

const TabBar = memo(function TabBar({ activeTab, onTabChange }) {
  return (
    <div className="modulation-tab-bar">
      {TABS.map(tab => (
        <button
          key={tab.id}
          className={`modulation-tab-btn ${activeTab === tab.id ? 'active' : ''}`}
          onClick={() => onTabChange(tab.id)}
          style={{ '--tab-color': tab.color }}
        >
          <span className="tab-label">{tab.label}</span>
        </button>
      ))}
    </div>
  );
});

/**
 * Audio Player component with play/pause controls
 */
const AudioPlayer = memo(function AudioPlayer({ audioData, label, color }) {
  const audioRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);

  // Reload audio when data changes
  useEffect(() => {
    if (audioRef.current && audioData) {
      // Stop current playback
      audioRef.current.pause();
      audioRef.current.currentTime = 0;
      setIsPlaying(false);
      // Load new audio data
      audioRef.current.load();
    }
  }, [audioData]);

  const handlePlay = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.play();
      setIsPlaying(true);
    }
  }, []);

  const handlePause = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      setIsPlaying(false);
    }
  }, []);

  const handleEnded = useCallback(() => {
    setIsPlaying(false);
  }, []);

  if (!audioData) {
    return <div className="audio-player-placeholder">No audio</div>;
  }

  return (
    <div className="modulation-audio-player" style={{ borderColor: color }}>
      <audio
        ref={audioRef}
        src={audioData}
        preload="auto"
        onEnded={handleEnded}
      />
      <button
        className={`audio-play-btn ${isPlaying ? 'playing' : ''}`}
        onClick={isPlaying ? handlePause : handlePlay}
        style={{ backgroundColor: color }}
      >
        {isPlaying ? (
          <svg viewBox="0 0 24 24" width="20" height="20">
            <rect x="6" y="4" width="4" height="16" fill="currentColor" />
            <rect x="14" y="4" width="4" height="16" fill="currentColor" />
          </svg>
        ) : (
          <svg viewBox="0 0 24 24" width="20" height="20">
            <polygon points="5,3 19,12 5,21" fill="currentColor" />
          </svg>
        )}
      </button>
      <span className="audio-label">{label}</span>
    </div>
  );
});

/**
 * Audio Controls Panel
 */
const AudioControls = memo(function AudioControls({ audioData, demoMode }) {
  if (!audioData) return null;

  if (demoMode === 'am' || demoMode === 'fm_pm') {
    return (
      <div className="audio-controls-panel">
        <h4 className="audio-title">Audio Playback</h4>
        <div className="audio-buttons-row">
          <AudioPlayer
            audioData={audioData.original}
            label="Original"
            color="#2a6b42"
          />
          <AudioPlayer
            audioData={audioData.modulated}
            label="Modulated"
            color="#a06f0c"
          />
          <AudioPlayer
            audioData={audioData.recovered}
            label="Recovered"
            color="#1d3f6e"
          />
        </div>
      </div>
    );
  } else if (demoMode === 'fdm') {
    return (
      <div className="audio-controls-panel">
        <h4 className="audio-title">Audio Playback</h4>
        <div className="audio-buttons-row">
          <AudioPlayer
            audioData={audioData.multiplexed}
            label="Multiplexed"
            color="#a06f0c"
          />
          <AudioPlayer
            audioData={audioData.demodulated}
            label="Demodulated"
            color="#1d3f6e"
          />
        </div>
      </div>
    );
  }

  return null;
});

/**
 * Waveform Plots Display - vertical layout matching PyQt5
 */
const WaveformPlots = memo(function WaveformPlots({ plots }) {
  const isDark = useTheme() === 'dark';
  if (!plots || plots.length === 0) return null;

  return (
    <div className="modulation-plots-section">
      <div className="plots-grid">
        {plots.map((plot, index) => (
          <div key={plot.id || index} className="plot-card">
            <Plot
              data={plot.data}
              layout={{
                ...plot.layout,
                uirevision: plot.layout?.uirevision || plot.id || `modulation-${index}`,
                title: {
                  text: plot.title,
                  font: { size: 14, color: isDark ? '#dde0e7' : '#0e1626', family: '"EB Garamond", Georgia, serif' },
                  x: 0.5,
                  xanchor: 'center',
                },
                paper_bgcolor: isDark ? 'rgba(14, 22, 38,0)' : 'rgba(244, 240, 227,0.98)',
                plot_bgcolor: isDark ? 'rgba(14, 22, 38, 0.6)' : '#f4f0e3',
                font: { color: isDark ? '#dde0e7' : '#0e1626', size: 12 },
                margin: { l: 60, r: 25, t: 40, b: 50 },
                height: 180,
                xaxis: {
                  ...plot.layout?.xaxis,
                  title: {
                    text: plot.layout?.xaxis?.title || 'Time (s)',
                    font: { size: 12, color: '#6a7080' },
                    standoff: 10,
                  },
                  gridcolor: 'rgba(106, 112, 128, 0.2)',
                  zerolinecolor: 'rgba(106, 112, 128, 0.4)',
                  tickfont: { size: 10, color: '#6a7080' },
                  showgrid: true,
                  showline: true,
                  linecolor: 'rgba(106, 112, 128, 0.3)',
                },
                yaxis: {
                  ...plot.layout?.yaxis,
                  title: {
                    text: plot.layout?.yaxis?.title || 'Amplitude',
                    font: { size: 12, color: '#6a7080' },
                    standoff: 5,
                  },
                  gridcolor: 'rgba(106, 112, 128, 0.2)',
                  zerolinecolor: 'rgba(106, 112, 128, 0.4)',
                  tickfont: { size: 10, color: '#6a7080' },
                  showgrid: true,
                  showline: true,
                  linecolor: 'rgba(106, 112, 128, 0.3)',
                },
                shapes: plot.layout?.shapes,
                showlegend: false,
              }}
              config={{
                responsive: true,
                displayModeBar: false,
              }}
              style={{ width: '100%', height: '180px' }}
            />
          </div>
        ))}
      </div>
    </div>
  );
});

/**
 * AM Demo Content
 */
const AMDemoContent = memo(function AMDemoContent({ plots, audioData }) {
  return (
    <div className="demo-content am-content">
      <div className="demo-layout">
        <div className="plots-area">
          <WaveformPlots plots={plots} />
        </div>
        <div className="side-panel">
          <AudioControls audioData={audioData} demoMode="am" />
        </div>
      </div>
    </div>
  );
});

/**
 * FM/PM Demo Content
 */
const FMPMDemoContent = memo(function FMPMDemoContent({ plots, audioData }) {
  return (
    <div className="demo-content fm-content">
      <div className="demo-layout">
        <div className="plots-area">
          <WaveformPlots plots={plots} />
        </div>
        <div className="side-panel">
          <AudioControls audioData={audioData} demoMode="fm_pm" />
        </div>
      </div>
    </div>
  );
});

/**
 * FDM Demo Content
 */
const FDMDemoContent = memo(function FDMDemoContent({ plots, audioData }) {
  return (
    <div className="demo-content fdm-content">
      <div className="demo-layout">
        <div className="plots-area">
          <WaveformPlots plots={plots} />
        </div>
        <div className="side-panel">
          <AudioControls audioData={audioData} demoMode="fdm" />
        </div>
      </div>
    </div>
  );
});

/**
 * Main ModulationViewer Component
 */
function ModulationViewer({ metadata, plots, currentParams, onParamChange }) {
  const theme = useTheme();
  const isDark = theme === 'dark';
  // Prioritize currentParams since it's updated immediately on user interaction,
  // while metadata only updates after API response (fixes glitch when adjusting sliders)
  const demoMode = currentParams?.demo_mode || metadata?.demo_mode || 'am';
  const audioData = metadata?.audio_data;

  // Handle tab change by updating the demo_mode parameter
  const handleTabChange = useCallback((newMode) => {
    if (onParamChange) {
      onParamChange('demo_mode', newMode);
    }
  }, [onParamChange]);

  if (!metadata) {
    return (
      <div className="modulation-viewer-empty">
        <p>Loading Modulation simulation...</p>
      </div>
    );
  }

  return (
    <div className="modulation-viewer">
      {/* Tab Navigation */}
      <TabBar activeTab={demoMode} onTabChange={handleTabChange} />

      {/* Tab Content */}
      <div className="tab-content">
        {demoMode === 'am' && (
          <AMDemoContent plots={plots} audioData={audioData} />
        )}
        {demoMode === 'fm_pm' && (
          <FMPMDemoContent plots={plots} audioData={audioData} />
        )}
        {demoMode === 'fdm' && (
          <FDMDemoContent plots={plots} audioData={audioData} />
        )}
      </div>
    </div>
  );
}

export default ModulationViewer;
