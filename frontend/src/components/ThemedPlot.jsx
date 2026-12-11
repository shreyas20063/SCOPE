/**
 * ThemedPlot — drop-in replacement for react-plotly.js's <Plot>.
 *
 * Every chart in SCOPE renders through this component so the textbook theme
 * (src/theme/plotTheme.js) applies uniformly, including to colours that the
 * backend puts into the figures. Update semantics match react-plotly exactly:
 * the themed figure is recomputed when data/layout identity or `revision`
 * changes, which is what react-plotly itself uses to decide to call
 * Plotly.react (viewers that mutate a layout in place and bump `revision`
 * still update). The phone breakpoint is the one other input: on narrow
 * screens legends move below the plot so they never cover the traces.
 */
import React, { useEffect, useMemo, useState } from 'react';
import BasePlot from 'react-plotly.js';
import { themeFigure } from '../theme/plotTheme';

const NARROW_QUERY = '(max-width: 640px)';

function useNarrowScreen() {
  const [narrow, setNarrow] = useState(
    () => typeof window !== 'undefined' && !!window.matchMedia && window.matchMedia(NARROW_QUERY).matches
  );
  useEffect(() => {
    if (typeof window === 'undefined' || !window.matchMedia) return undefined;
    const mq = window.matchMedia(NARROW_QUERY);
    const onChange = () => setNarrow(mq.matches);
    mq.addEventListener?.('change', onChange);
    return () => mq.removeEventListener?.('change', onChange);
  }, []);
  return narrow;
}

const ThemedPlot = React.forwardRef(function ThemedPlot({ data, layout, revision, ...rest }, ref) {
  const narrow = useNarrowScreen();
  const themed = useMemo(
    () => themeFigure(data, layout, { narrow }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [data, layout, revision, layout?.datarevision, narrow]
  );
  return <BasePlot ref={ref} {...rest} revision={revision} data={themed.data} layout={themed.layout} />;
});

export default ThemedPlot;
