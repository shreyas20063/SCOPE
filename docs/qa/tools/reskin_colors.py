#!/usr/bin/env python3
"""One-shot reskin codemod: legacy Tailwind palette -> SCOPE textbook palette.

Reads frontend/src/theme/colorMap.json (the same table the runtime Plotly theme
uses) and rewrites colour literals and font stacks in the given files.

  CSS: hex -> var(--token) when the target is a named token, else hex;
       rgb()/rgba() triples remapped with the alpha kept; font-family stacks
       collapsed onto var(--font-mono) / var(--font-body).
  JSX/JS: hex and rgb()/rgba() triples remapped as literals (Plotly and inline
       SVG cannot use CSS variables); fontFamily/family strings normalised.

Line endings are preserved byte-for-byte (several files are CRLF; see
MISTAKE-011). Unknown colours are left alone and reported.

Usage: python -I reskin_colors.py [--dry-run] FILE...
"""
import collections
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
TABLE = json.loads((ROOT / "frontend/src/theme/colorMap.json").read_text(encoding="utf-8"))
CMAP = {k.lower(): v.lower() for k, v in TABLE["map"].items()}
TOKENS = {k.lower(): v for k, v in TABLE["tokens"].items()}

HEX_RE = re.compile(r"#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])")
RGB_COMMA_RE = re.compile(r"(rgba?)\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})\s*(,\s*[\d.]+%?\s*)?\)")
RGB_SPACE_RE = re.compile(r"(rgba?)\(\s*(\d{1,3})\s+(\d{1,3})\s+(\d{1,3})\s*(/\s*[\d.]+%?\s*)?\)")
CSS_FONT_RE = re.compile(r"(font-family\s*:\s*)([^;}{]+)")
JS_FONT_RE = re.compile(r"""\b(fontFamily|family)(\s*:\s*)(['"])(.*?)\3""")

MONO_HINTS = ("fira code", "cascadia", "jetbrains mono", "sf mono", "consolas", "monaco",
              "menlo", "courier", "inconsolata", "liberation mono", "monospace", "--font-mono")
BODY_HINTS = ("inter", "-apple-system", "system-ui", "sans-serif", "segoe ui", "roboto")


def hex_of(r, g, b):
    return "#%02x%02x%02x" % (int(r), int(g), int(b))


def triple(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def classify_font(value):
    v = value.lower()
    if "--font-display" in v or "--font-body" in v or "--font-primary" in v or v.strip() == "inherit":
        return None
    if any(h in v for h in MONO_HINTS):
        return "mono"
    if any(h in v for h in BODY_HINTS):
        return "body"
    return None


def rewrite(text, is_css, stats, unknown):
    def hex_sub(m):
        raw = m.group(1).lower()
        if len(raw) == 8:
            base, alpha = "#" + raw[:6], raw[6:]
        else:
            base, alpha = "#" + raw, None
        tgt = CMAP.get(base)
        if tgt is None:
            if len(raw) != 3:  # 3-digit hex outside the table is usually not a colour
                unknown[base] += 1
            return m.group(0)
        stats["hex"] += 1
        if alpha is not None:
            return tgt + alpha
        if is_css and tgt in TOKENS:
            return "var(%s)" % TOKENS[tgt]
        return tgt

    def rgb_sub(m, sep):
        fn, r, g, b, tail = m.groups()
        key = hex_of(r, g, b)
        tgt = CMAP.get(key)
        if tgt is None:
            if key not in ("#000000",):
                unknown[key] += 1
            return m.group(0)
        stats["rgb"] += 1
        R, G, B = triple(tgt)
        if sep == ",":
            return "%s(%d, %d, %d%s)" % (fn, R, G, B, (tail or ""))
        return "%s(%d %d %d%s)" % (fn, R, G, B, (" " + tail.strip()) if tail else "")

    text = HEX_RE.sub(hex_sub, text)
    text = RGB_COMMA_RE.sub(lambda m: rgb_sub(m, ","), text)
    text = RGB_SPACE_RE.sub(lambda m: rgb_sub(m, " "), text)

    if is_css:
        def font_sub(m):
            kind = classify_font(m.group(2))
            if kind is None:
                return m.group(0)
            stats["font"] += 1
            trail = re.search(r"\s*(!important)?\s*$", m.group(2)).group(0)
            return m.group(1) + ("var(--font-mono)" if kind == "mono" else "var(--font-body)") + trail
        text = CSS_FONT_RE.sub(font_sub, text)
    else:
        def jsfont_sub(m):
            key, colon, q, value = m.groups()
            kind = classify_font(value)
            if kind is None:
                return m.group(0)
            stats["font"] += 1
            inner = '"' if q == "'" else "'"
            if kind == "mono":
                stack = f"{inner}JetBrains Mono{inner}, ui-monospace, monospace"
            else:
                stack = f"{inner}EB Garamond{inner}, Georgia, serif"
            return f"{key}{colon}{q}{stack}{q}"
        text = JS_FONT_RE.sub(jsfont_sub, text)
    return text


def main(argv):
    dry = "--dry-run" in argv
    files = [a for a in argv if a != "--dry-run"]
    unknown = collections.Counter()
    total = collections.Counter()
    for f in files:
        p = pathlib.Path(f)
        with open(p, encoding="utf-8", newline="") as fh:
            src = fh.read()
        stats = collections.Counter()
        out = rewrite(src, p.suffix == ".css", stats, unknown)
        total.update(stats)
        if out != src:
            # Guard: line structure must be untouched (no CRLF<->LF churn)
            assert src.count("\r\n") == out.count("\r\n") and src.count("\n") == out.count("\n"), f
            if not dry:
                with open(p, "w", encoding="utf-8", newline="") as fh:
                    fh.write(out)
            print(f"{'would rewrite' if dry else 'rewrote'} {f}: {dict(stats)}")
    print("TOTAL", dict(total))
    if unknown:
        print("UNMAPPED (left as-is):", " ".join(f"{k}:{v}" for k, v in unknown.most_common()))


if __name__ == "__main__":
    main(sys.argv[1:])
