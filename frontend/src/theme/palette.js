/**
 * SCOPE textbook palette for JavaScript (Plotly, SVG, canvas).
 *
 * The values mirror frontend/src/styles/scope-tokens.css; the legacy-colour
 * table lives in ./colorMap.json, shared with the one-shot reskin codemod
 * (docs/qa/tools/reskin_colors.py) so CSS, JSX and backend-supplied plot
 * colours all land on the same palette.
 */
import table from './colorMap.json';

export const PAPER = '#f4f0e3';
export const PAPER_2 = '#ebe5d2';
export const PAPER_3 = '#ddd5b8';
export const INK = '#0e1626';
export const INK_2 = '#3a4252';
export const INK_3 = '#6a7080';
export const INK_4 = '#9aa0ad';
export const RULE = '#c8ccd6';
export const RULE_2 = '#dde0e7';
export const ACCENT = '#dc6a2a';
export const ACCENT_SOFT = '#f3d6bd';
export const NAVY = '#1d3f6e';
export const NAVY_SOFT = '#c8d3e3';

export const STEEL = '#4d7fb3';
export const PETROL = '#2f7c8a';
export const FOREST = '#2f7a4b';
export const BRICK = '#b8372f';
export const OCHRE = '#b5810f';
export const PLUM = '#6d4a9c';
export const BERRY = '#a8456f';
export const SIENNA = '#8b4a26';

export const FONT_DISPLAY = 'Fraunces, "EB Garamond", Georgia, serif';
export const FONT_BODY = '"EB Garamond", Georgia, serif';
/** Numbers and labels: the body serif (lining, tabular figures by default). */
export const FONT_DATA = '"EB Garamond", Georgia, serif';
export const FONT_MONO = FONT_DATA;   // legacy name

/** Default trace order: ink first, then the accents, then the data hues. */
export const COLORWAY = [INK, ACCENT, NAVY, FOREST, BRICK, PLUM, OCHRE, STEEL, BERRY, PETROL];

const LEGACY = Object.fromEntries(
  Object.entries(table.map).map(([k, v]) => [k.toLowerCase(), v.toLowerCase()])
);

/* Pale/light hue variants mapped back to a full-strength ink, for text drawn on paper. */
const DEEPEN = {
  '#7fa3c9': STEEL, '#a9c0da': STEEL, '#d26a62': BRICK, '#e2a39d': BRICK,
  '#5c9c72': FOREST, '#a4c9ae': FOREST, '#cf9e3a': '#a06f0c', '#d9b25a': '#a06f0c',
  '#9278bd': PLUM, '#c2b3da': PLUM, '#c77b9b': BERRY, '#ddb1c4': BERRY,
  '#e08a52': ACCENT, '#e9a979': ACCENT, '#7c80b8': '#4b4f9a', '#b06a3e': SIENNA,
};

const NAMED = {
  white: '#ffffff', black: '#000000', red: '#ef4444', blue: '#3b82f6', green: '#10b981',
  orange: '#f97316', yellow: '#fbbf24', purple: '#a855f7', magenta: '#ec4899', cyan: '#22d3ee',
  gray: '#808080', grey: '#808080', lightgray: '#d1d5db', lightgrey: '#d1d5db',
  darkgray: '#64748b', darkgrey: '#64748b', silver: '#cbd5e1', navy: '#1e3a5f', teal: '#14b8a6',
};

/**
 * Parse a CSS colour string into {r, g, b, a}. Returns null for anything that
 * is not a plain colour (numbers, arrays, 'transparent' handled as alpha 0).
 */
export function parseColor(input) {
  if (typeof input !== 'string') return null;
  const s = input.trim().toLowerCase();
  if (s === 'transparent') return { r: 0, g: 0, b: 0, a: 0 };
  const named = NAMED[s];
  if (named) return parseColor(named);
  let m = s.match(/^#([0-9a-f]{3})$/);
  if (m) {
    const [r, g, b] = m[1].split('').map((c) => parseInt(c + c, 16));
    return { r, g, b, a: 1 };
  }
  m = s.match(/^#([0-9a-f]{6})([0-9a-f]{2})?$/);
  if (m) {
    const n = parseInt(m[1], 16);
    return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255, a: m[2] ? parseInt(m[2], 16) / 255 : 1 };
  }
  m = s.match(/^rgba?\(\s*([\d.]+)\s*[,\s]\s*([\d.]+)\s*[,\s]\s*([\d.]+)\s*(?:[,/]\s*([\d.]+%?)\s*)?\)$/);
  if (m) {
    let a = 1;
    if (m[4] !== undefined) a = m[4].endsWith('%') ? parseFloat(m[4]) / 100 : parseFloat(m[4]);
    return { r: Math.round(+m[1]), g: Math.round(+m[2]), b: Math.round(+m[3]), a };
  }
  return null;
}

function hex2(n) {
  return Math.max(0, Math.min(255, Math.round(n))).toString(16).padStart(2, '0');
}

export function formatColor({ r, g, b, a }) {
  if (a === undefined || a >= 1) return `#${hex2(r)}${hex2(g)}${hex2(b)}`;
  return `rgba(${r}, ${g}, ${b}, ${+a.toFixed(3)})`;
}

function withAlpha(hex, a) {
  const c = parseColor(hex);
  return formatColor({ ...c, a });
}

/** Relative luminance (WCAG), 0 = black, 1 = white. */
export function luminance({ r, g, b }) {
  const lin = (v) => {
    const c = v / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

/** True for greys and paper/ink tones (low chroma). */
export function isNeutral({ r, g, b }) {
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  return max - min < 40;
}

/**
 * Map a legacy colour onto the textbook palette, keeping its alpha.
 * Colours that are not in the legacy table (including palette colours)
 * come back unchanged, so the mapping is idempotent.
 */
export function mapColor(input) {
  const c = parseColor(input);
  if (!c) return input;
  if (c.a === 0) return input;
  const key = `#${hex2(c.r)}${hex2(c.g)}${hex2(c.b)}`;
  const target = LEGACY[key];
  if (!target) return input;
  return withAlpha(target, c.a);
}

/**
 * Colour for something drawn ON paper (text, lines, markers). Legacy plots
 * assumed a dark background, so light neutrals become ink; text additionally
 * deepens pale hue variants so it stays legible.
 */
export function inkOnPaper(input, { text = false } = {}) {
  const mapped = mapColor(input);
  const c = parseColor(mapped);
  if (!c || c.a === 0) return mapped;
  const L = luminance(c);
  if (isNeutral(c)) {
    if (L > 0.68) return withAlpha(INK, c.a);
    if (L > 0.45) return withAlpha(INK_3, c.a);
    return mapped;
  }
  if (text) {
    const deep = DEEPEN[formatColor({ ...c, a: 1 })];
    if (deep) return withAlpha(deep, c.a);
  }
  return mapped;
}
