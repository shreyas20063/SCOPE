#!/usr/bin/env python3
"""Reskin codemod #2: hairline rules instead of shadowed cards.

For every CSS rule whose selector is not an overlay (modal, dropdown, tooltip,
toast, drawer, ...):
  * box-shadow: drop the soft/drop-shadow layers; keep inset layers and
    spread-only focus rings (0 0 0 Npx colour). Nothing left -> none.
  * text-shadow: none (neon glows).
Overlays keep their shadows: they float above the page and need the cue.
Line endings are preserved; prints a per-file count.

Usage: python -I flatten_shadows.py [--dry-run] FILE...
"""
import pathlib
import re
import sys

OVERLAY = re.compile(
    r"modal|dropdown|tooltip|toast|popover|popup|menu|drawer|dialog|overlay|flyout|"
    r"hub-panel|lightbox|notification|autocomplete|suggest|context-|fullscreen|sheet|fab",
    re.I,
)
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")
RING = re.compile(r"^\s*0(px)?\s+0(px)?\s+0(px)?\s+[\d.]+px\b")


def split_layers(value):
    parts, depth, cur = [], 0, ""
    for ch in value:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def flatten(value):
    v = value.strip()
    if v in ("none", "inherit", "initial", "unset") or v.startswith("var("):
        return value
    important = "!important" in v
    v = v.replace("!important", "").strip()
    keep = [p.strip() for p in split_layers(v) if "inset" in p or RING.match(p)]
    out = ", ".join(keep) if keep else "none"
    return " " + out + (" !important" if important else "")


def process(text, stats):
    def rule_sub(m):
        selector, body = m.group(1), m.group(2)
        if OVERLAY.search(selector):
            return m.group(0)

        def decl_sub(d):
            prop, val = d.group(1), d.group(2)
            if prop == "box-shadow":
                new = flatten(val)
            else:  # text-shadow
                new = " none" if val.strip() not in ("none",) else val
            if new.strip() != val.strip():
                stats[prop] = stats.get(prop, 0) + 1
            return f"{prop}:{new}"

        body2 = re.sub(r"(box-shadow|text-shadow)\s*:([^;]*)", decl_sub, body)
        return selector + "{" + body2 + "}"

    return RULE.sub(rule_sub, text)


def main(argv):
    dry = "--dry-run" in argv
    total = {}
    for f in [a for a in argv if a != "--dry-run"]:
        p = pathlib.Path(f)
        with open(p, encoding="utf-8", newline="") as fh:
            src = fh.read()
        stats = {}
        out = process(src, stats)
        if out != src:
            # Lines may merge (multi-line values) but never gain a bare LF in a CRLF file
            if "\r\n" in src:
                assert out.count("\n") == out.count("\r\n"), f
            if not dry:
                with open(p, "w", encoding="utf-8", newline="") as fh:
                    fh.write(out)
            print(f"{f}: {stats}")
            for k, v in stats.items():
                total[k] = total.get(k, 0) + v
    print("TOTAL", total)


if __name__ == "__main__":
    main(sys.argv[1:])
