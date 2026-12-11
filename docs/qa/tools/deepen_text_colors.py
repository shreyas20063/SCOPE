#!/usr/bin/env python3
"""Reskin codemod #3: text drawn in pale/light hue variants -> full-strength ink.

The light variants (--c-steel-light, --accent-pale, ...) were chosen as bright
text on the old dark background; on paper they fail contrast. Only the CSS
`color:` property is rewritten (backgrounds, borders, fills and strokes keep
their tints). Line endings preserved.
"""
import pathlib, re, sys
DEEPEN = {
    "--c-steel-light": "--c-steel", "--c-steel-pale": "--c-steel",
    "--c-brick-light": "--c-brick", "--c-brick-pale": "--c-brick",
    "--c-forest-light": "--c-forest", "--c-forest-pale": "--c-forest",
    "--c-ochre-light": "--c-ochre-deep", "--c-ochre-pale": "--c-ochre-deep", "--c-ochre": "--c-ochre-deep",
    "--c-plum-light": "--c-plum", "--c-plum-pale": "--c-plum",
    "--c-berry-light": "--c-berry", "--c-berry-pale": "--c-berry",
    "--accent-light": "--accent-deep", "--accent-pale": "--accent-deep",
    "--c-indigo-light": "--c-indigo", "--c-sienna-light": "--c-sienna",
    "--rule-2": "--ink-2", "--rule": "--ink-3", "--ink-4": "--ink-3",
}
DECL = re.compile(r"(?<![\w-])(color\s*:\s*)([^;{}]+)")
total = 0
for f in sys.argv[1:]:
    p = pathlib.Path(f)
    s = p.read_text(encoding="utf-8")
    raw = open(p, encoding="utf-8", newline="").read()
    def sub(m):
        global total
        val = m.group(2)
        # only plain var(--token) values (optionally with a fallback / !important)
        mm = re.match(r"\s*var\((--[\w-]+)(\s*,[^)]*)?\)(\s*!important)?\s*$", val)
        if not mm or mm.group(1) not in DEEPEN:
            return m.group(0)
        total += 1
        return m.group(1) + f"var({DEEPEN[mm.group(1)]})" + (mm.group(3) or "")
    out = DECL.sub(sub, raw)
    if out != raw:
        with open(p, "w", encoding="utf-8", newline="") as fh:
            fh.write(out)
print("rewrote", total, "color declarations")
