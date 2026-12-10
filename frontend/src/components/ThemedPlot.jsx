/**
 * ThemedPlot — drop-in replacement for react-plotly.js's <Plot>.
 *
 * Every chart in SCOPE renders through this component so the textbook theme
 * (src/theme/plotTheme.js) applies uniformly, including to colours that the
 * backend puts into the figures. Update semantics match react-plotly exactly:
 * the themed figure is recomputed when data/layout identity or `revision`
 * changes, which is what react-plotly itself uses to decide to call
 * Plotly.react (viewers that mutate a layout in place and bump `revision`
 * still update).
 */
import React, { useMemo } from 'react';
import BasePlot from 'react-plotly.js';
import { themeFigure } from '../theme/plotTheme';

const ThemedPlot = React.forwardRef(function ThemedPlot({ data, layout, revision, ...rest }, ref) {
  const themed = useMemo(
    () => themeFigure(data, layout),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [data, layout, revision, layout?.datarevision]
  );
  return <BasePlot ref={ref} {...rest} revision={revision} data={themed.data} layout={themed.layout} />;
});

export default ThemedPlot;
