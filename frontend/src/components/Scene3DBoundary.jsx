/**
 * Scene3DBoundary — contains a Three.js scene's failure to its own card.
 *
 * Creating a WebGL context throws where WebGL is unavailable (hardware
 * acceleration off, locked-down lab machines, some headless browsers). The
 * scenes build their renderer in an effect, so the error used to climb to the
 * plots-section ErrorBoundary and replace the whole simulation (info panel and
 * every 2D plot) with "Something went wrong" (BUG-183). Here only the 3D view
 * is replaced, by a notice; the plots and controls keep working.
 */
import React from 'react';
import ErrorBoundary from './ErrorBoundary';

function Unavailable({ error, minHeight }) {
  const webgl = /webgl/i.test(error?.message || '');
  return (
    <div className="scene3d-unavailable" role="status" style={{ minHeight }}>
      <div className="scene3d-unavailable__eyebrow">3D view unavailable</div>
      <p className="scene3d-unavailable__text">
        {webgl
          ? 'This browser could not start WebGL (hardware acceleration may be turned off).'
          : 'The 3D view could not be drawn.'}{' '}
        The plots and controls on this page still work.
      </p>
    </div>
  );
}

export default function Scene3DBoundary({ children, minHeight = 240 }) {
  return (
    <ErrorBoundary fallback={(error) => <Unavailable error={error} minHeight={minHeight} />}>
      {children}
    </ErrorBoundary>
  );
}
