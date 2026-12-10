/**
 * Textbook theme for every Plotly figure (applied by components/ThemedPlot.jsx).
 *
 * Paper background, ink axes, hairline dotted grid, JetBrains Mono chrome,
 * Fraunces italic titles, the printed-ink colourway for traces. Colours that
 * plots set themselves (frontend or backend) are mapped onto the palette by
 * role rather than replaced, so a plot's own colour semantics survive.
 *
 * themeFigure never mutates its inputs (Plotly writes back into the objects
 * it is given) and is idempotent: theming a themed figure changes nothing.
 */
import {
  PAPER, INK, INK_2, INK_3, INK_4, RULE, ACCENT, COLORWAY,
  FONT_DISPLAY, FONT_MONO, mapColor, inkOnPaper, parseColor, luminance, formatColor,
} from './palette';

const GRID = 'rgba(200, 204, 214, 0.75)';  // --rule at 75%
const LEGEND_BG = 'rgba(244, 240, 227, 0.88)';

const isObj = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

function mapEach(value, fn) {
  if (typeof value === 'string') return fn(value);
  if (Array.isArray(value)) return value.map((v) => (typeof v === 'string' ? fn(v) : v));
  return value;
}

const lineRole = (v) => mapEach(v, (c) => inkOnPaper(c));
const textRole = (v) => mapEach(v, (c) => inkOnPaper(c, { text: true }));
const fillRole = (v) => mapEach(v, mapColor);

/** Background: transparent stays transparent, hues are mapped, neutrals become paper. */
function bgRole(value) {
  const c = parseColor(value);
  if (!c) return PAPER;
  if (c.a === 0) return value;
  const mapped = parseColor(mapColor(value));
  const L = luminance(mapped);
  const max = Math.max(mapped.r, mapped.g, mapped.b);
  const min = Math.min(mapped.r, mapped.g, mapped.b);
  if (max - min < 40 || L < 0.1) return PAPER;
  return formatColor(mapped);
}

function font(base, { family = FONT_MONO, color, size, keepColorIfHue = false } = {}) {
  const f = isObj(base) ? { ...base } : {};
  f.family = family;
  if (color !== undefined) {
    if (keepColorIfHue && f.color) {
      const c = parseColor(mapColor(f.color));
      const hue = c && Math.max(c.r, c.g, c.b) - Math.min(c.r, c.g, c.b) >= 40;
      f.color = hue ? textRole(f.color) : color;
    } else {
      f.color = color;
    }
  } else if (f.color) {
    f.color = textRole(f.color);
  }
  if (size !== undefined && f.size === undefined) f.size = size;
  return f;
}

function title(t, fontOpts) {
  if (t === undefined || t === null) return t;
  const obj = typeof t === 'string' ? { text: t } : { ...t };
  obj.font = font(obj.font, fontOpts);
  return obj;
}

function axis(ax) {
  if (!isObj(ax)) return ax;
  const a = { ...ax };
  if (a.showgrid !== false) {
    a.gridcolor = GRID;
    if (a.griddash === undefined) a.griddash = 'dot';
  }
  a.zerolinecolor = a.zerolinecolor ? lineRole(a.zerolinecolor) : INK_4;
  if (a.zerolinecolor && parseColor(a.zerolinecolor) && luminance(parseColor(a.zerolinecolor)) < 0.02) {
    a.zerolinecolor = INK_4;
  }
  a.linecolor = a.linecolor ? lineRole(a.linecolor) : INK_3;
  // Plotly turns the axis line on whenever linecolor is given, and heatmaps
  // default to outside ticks. A bare axis (no tick labels, no grid) is an
  // image frame: keep it clean unless the figure asks for a line or ticks.
  if (a.showticklabels === false && a.showgrid === false && a.showline === undefined) {
    a.showline = false;
    if (a.ticks === undefined) a.ticks = '';
  }
  if (a.tickcolor) a.tickcolor = lineRole(a.tickcolor);
  // Axis label colours that are hues (dual-axis plots) are kept, mapped.
  a.tickfont = font(a.tickfont, { color: INK_3, keepColorIfHue: true });
  if (a.color) a.color = textRole(a.color);
  if (a.title !== undefined) a.title = title(a.title, { color: INK_2, keepColorIfHue: true });
  if (a.titlefont) a.titlefont = font(a.titlefont, { color: INK_2, keepColorIfHue: true });
  if (a.backgroundcolor) a.backgroundcolor = bgRole(a.backgroundcolor);
  if (a.spikecolor) a.spikecolor = lineRole(a.spikecolor);
  return a;
}

function colorscale(cs) {
  if (!Array.isArray(cs)) return cs;
  return cs.map((stop) => (Array.isArray(stop) ? [stop[0], mapColor(stop[1])] : stop));
}

function colorbar(cb) {
  if (!isObj(cb)) return cb;
  const c = { ...cb };
  c.tickfont = font(c.tickfont, { color: INK_3 });
  c.outlinecolor = RULE;
  if (c.title !== undefined) c.title = title(c.title, { color: INK_2 });
  if (c.bgcolor) c.bgcolor = 'rgba(0,0,0,0)';
  return c;
}

function annotation(an) {
  if (!isObj(an)) return an;
  const a = { ...an };
  let darkBg = false;
  if (a.bgcolor) {
    const bg = parseColor(a.bgcolor);
    if (bg && bg.a > 0) {
      const mapped = parseColor(mapColor(a.bgcolor));
      const neutral = Math.max(mapped.r, mapped.g, mapped.b) - Math.min(mapped.r, mapped.g, mapped.b) < 40;
      if (neutral) {
        // Legacy dark label boxes become paper labels.
        a.bgcolor = formatColor({ ...parseColor(PAPER), a: Math.max(bg.a, 0.85) });
      } else {
        a.bgcolor = formatColor(mapped);
        darkBg = bg.a > 0.5 && luminance(mapped) < 0.25;
      }
    }
  }
  if (a.bordercolor) a.bordercolor = lineRole(a.bordercolor);
  if (a.arrowcolor) a.arrowcolor = lineRole(a.arrowcolor);
  const f = isObj(a.font) ? { ...a.font } : {};
  if (!f.family || /inter|sans|fira|courier|mono|system/i.test(f.family)) f.family = FONT_MONO;
  if (f.color) f.color = darkBg ? mapColor(f.color) : textRole(f.color);
  else f.color = INK_2;
  a.font = f;
  return a;
}

function shape(sh) {
  if (!isObj(sh)) return sh;
  const s = { ...sh };
  if (isObj(s.line)) {
    s.line = { ...s.line };
    if (s.line.color) s.line.color = lineRole(s.line.color);
  }
  if (s.fillcolor) s.fillcolor = fillRole(s.fillcolor);
  return s;
}

function trace(tr) {
  if (!isObj(tr)) return tr;
  const t = { ...tr };
  if (isObj(t.line)) {
    t.line = { ...t.line };
    if (t.line.color) t.line.color = lineRole(t.line.color);
    if (t.line.colorscale) t.line.colorscale = colorscale(t.line.colorscale);
  }
  if (isObj(t.marker)) {
    const m = { ...t.marker };
    if (m.color !== undefined) m.color = lineRole(m.color);
    if (isObj(m.line)) {
      m.line = { ...m.line };
      if (m.line.color !== undefined) {
        // Light outlines separate markers from the background: keep them paper.
        m.line.color = mapEach(m.line.color, (c) => {
          const p = parseColor(mapColor(c));
          return p && luminance(p) > 0.6 ? formatColor({ ...parseColor(PAPER), a: p.a }) : inkOnPaper(c);
        });
      }
    }
    if (m.colorscale) m.colorscale = colorscale(m.colorscale);
    if (m.colorbar) m.colorbar = colorbar(m.colorbar);
    t.marker = m;
  }
  if (t.fillcolor) t.fillcolor = fillRole(t.fillcolor);
  if (t.colorscale) t.colorscale = colorscale(t.colorscale);
  if (t.colorbar) t.colorbar = colorbar(t.colorbar);
  if (isObj(t.textfont)) t.textfont = font(t.textfont, {});
  if (t.color && typeof t.color === 'string') t.color = lineRole(t.color);
  for (const key of ['error_x', 'error_y']) {
    if (isObj(t[key]) && t[key].color) t[key] = { ...t[key], color: lineRole(t[key].color) };
  }
  if (isObj(t.hoverlabel)) t.hoverlabel = { ...t.hoverlabel, bgcolor: INK, bordercolor: INK, font: { ...(t.hoverlabel.font || {}), family: FONT_MONO, color: PAPER } };
  // Surface/mesh contours and table cells
  if (isObj(t.contours) && t.type === 'surface') t.contours = { ...t.contours };
  if (isObj(t.header) && isObj(t.header.fill)) t.header = { ...t.header, fill: { ...t.header.fill, color: fillRole(t.header.fill.color) } };
  if (isObj(t.cells) && isObj(t.cells.fill)) t.cells = { ...t.cells, fill: { ...t.cells.fill, color: fillRole(t.cells.fill.color) } };
  return t;
}

const AXIS_KEY = /^(x|y)axis\d*$/;

/**
 * On phones a legend inside the plot area covers the data. Move it to a
 * horizontal row under the plot (Plotly grows the bottom margin for it).
 * Legends a plot already placed outside the plot area are left alone.
 */
function narrowLegend(lg, L) {
  const insideX = lg.x === undefined || (lg.x >= 0 && lg.x <= 1);
  const insideY = lg.y === undefined || (lg.y >= 0 && lg.y <= 1);
  if (!(insideX && insideY)) return lg;
  const hasXTitle = Object.keys(L).some((k) => /^xaxis\d*$/.test(k) && L[k] && L[k].title);
  return {
    ...lg,
    orientation: 'h',
    x: 0,
    xanchor: 'left',
    y: hasXTitle ? -0.42 : -0.2,
    yanchor: 'top',
  };
}

export function themeLayout(layout, { narrow = false } = {}) {
  const L = isObj(layout) ? { ...layout } : {};
  L.paper_bgcolor = L.paper_bgcolor !== undefined ? bgRole(L.paper_bgcolor) : PAPER;
  L.plot_bgcolor = L.plot_bgcolor !== undefined ? bgRole(L.plot_bgcolor) : PAPER;
  L.font = font(L.font, { color: INK_2, size: 11 });
  if (L.title !== undefined) {
    L.title = title(L.title, { family: FONT_DISPLAY, color: INK });
    L.title.font.style = 'italic';
    if (L.title.font.weight === undefined) L.title.font.weight = 600;
  }
  L.colorway = Array.isArray(L.colorway) ? L.colorway.map((c) => inkOnPaper(c)) : COLORWAY;

  for (const key of Object.keys(L)) {
    if (AXIS_KEY.test(key)) L[key] = axis(L[key]);
  }
  if (isObj(L.scene)) {
    const sc = { ...L.scene };
    for (const k of ['xaxis', 'yaxis', 'zaxis']) if (sc[k]) sc[k] = axis(sc[k]);
    if (sc.bgcolor) sc.bgcolor = bgRole(sc.bgcolor);
    L.scene = sc;
  }
  if (isObj(L.polar)) {
    const p = { ...L.polar };
    if (p.bgcolor !== undefined) p.bgcolor = bgRole(p.bgcolor);
    for (const k of ['radialaxis', 'angularaxis']) if (p[k]) p[k] = axis(p[k]);
    L.polar = p;
  }
  if (isObj(L.legend) || L.showlegend !== false) {
    const lg = isObj(L.legend) ? { ...L.legend } : {};
    lg.bgcolor = LEGEND_BG;
    lg.bordercolor = RULE;
    lg.font = font(lg.font, { color: INK_2, size: 10.5 });
    if (lg.title !== undefined) lg.title = title(lg.title, { color: INK_2 });
    L.legend = narrow && L.showlegend !== false ? narrowLegend(lg, L) : lg;
  }
  L.hoverlabel = {
    ...(isObj(L.hoverlabel) ? L.hoverlabel : {}),
    bgcolor: INK,
    bordercolor: INK,
    font: { family: FONT_MONO, color: PAPER, size: 11 },
  };
  if (Array.isArray(L.annotations)) L.annotations = L.annotations.map(annotation);
  if (Array.isArray(L.shapes)) L.shapes = L.shapes.map(shape);
  if (isObj(L.coloraxis)) {
    L.coloraxis = { ...L.coloraxis };
    if (L.coloraxis.colorscale) L.coloraxis.colorscale = colorscale(L.coloraxis.colorscale);
    if (L.coloraxis.colorbar) L.coloraxis.colorbar = colorbar(L.coloraxis.colorbar);
  }
  L.modebar = {
    ...(isObj(L.modebar) ? L.modebar : {}),
    bgcolor: 'rgba(0, 0, 0, 0)',
    color: INK_4,
    activecolor: ACCENT,
  };
  return L;
}

export function themeData(data) {
  if (!Array.isArray(data)) return data;
  return data.map(trace);
}

export function themeFigure(data, layout, opts = {}) {
  return { data: themeData(data), layout: themeLayout(layout, opts) };
}
