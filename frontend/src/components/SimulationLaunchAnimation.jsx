/**
 * SimulationLaunchAnimation — the loading cover shown while a simulation's
 * first state is fetched.
 *
 * Textbook theme: a paper sheet with the tool's name in the display face and a
 * thin tangerine rule that fills while loading. It finishes as soon as the
 * data is ready (plus a short fade), never on a fixed timer, so it adds no
 * delay to a fast load. A safety timeout still lifts it if the data never
 * arrives, so the page (and its error state) is never hidden indefinitely.
 *
 * Props (unchanged contract): simulationName, category, isDataReady, onComplete.
 */
import React, { useEffect, useRef, useState } from 'react';
import '../styles/SimulationLaunchAnimation.css';

const FADE_MS = 180;
const SAFETY_MS = 15000;

function SimulationLaunchAnimation({ simulationName, category, isDataReady, onComplete }) {
  const [leaving, setLeaving] = useState(false);
  const doneRef = useRef(false);

  useEffect(() => {
    const finish = () => {
      if (doneRef.current) return;
      doneRef.current = true;
      setLeaving(true);
      setTimeout(() => onComplete?.(), FADE_MS);
    };
    if (isDataReady) {
      finish();
      return undefined;
    }
    const safety = setTimeout(finish, SAFETY_MS);
    return () => clearTimeout(safety);
  }, [isDataReady, onComplete]);

  return (
    <div
      className={`sim-loader ${leaving ? 'sim-loader--leaving' : ''}`}
      role="status"
      aria-live="polite"
      aria-label={simulationName ? `Loading ${simulationName}` : 'Loading simulation'}
    >
      <div className="sim-loader__inner">
        <div className="sim-loader__eyebrow">{category || 'SCOPE'} · loading</div>
        <div className="sim-loader__title">
          {simulationName || 'Opening the tool'}<span className="stop">.</span>
        </div>
        <div className="sim-loader__rule"><span /></div>
      </div>
    </div>
  );
}

export default SimulationLaunchAnimation;
