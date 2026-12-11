#!/usr/bin/env python3
"""Tiny helper for docs/qa/QA_LOG.md.

  qalog.py status <sim_id> <status> [bugs] [notes]
  qalog.py bug <markdown-file>          # appends the entry under "## Bugs"
  qalog.py decision <markdown-text>     # appends to "## Needs decision"
"""
import pathlib
import re
import sys

LOG = pathlib.Path(__file__).resolve().parents[1] / "QA_LOG.md"


def status(sim_id, state, bugs="", notes=""):
    text = LOG.read_text(encoding="utf-8")
    pat = re.compile(r"^\|\s*(\d+)\s*\|\s*`" + re.escape(sim_id) + r"`\s*\|([^|]*)\|([^|]*)\|[^|]*\|[^|]*\|[^|]*\|[ \t]*$", re.M)
    m = pat.search(text)
    if not m:
        sys.exit(f"no row for {sim_id}")
    row = f"| {m.group(1)} | `{sim_id}` | {m.group(2).strip()} | {m.group(3).strip()} | {state} | {bugs} | {notes} |"
    LOG.write_text(text[:m.start()] + row + text[m.end():], encoding="utf-8")


def append_under(heading, block):
    text = LOG.read_text(encoding="utf-8")
    i = text.index(heading)
    j = text.find("\n## ", i + len(heading))
    j = len(text) if j == -1 else j
    section = text[i:j].rstrip("\n")
    text = text[:i] + section + "\n\n" + block.strip("\n") + "\n\n" + text[j:].lstrip("\n")
    LOG.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "status":
        status(*sys.argv[2:])
    elif cmd == "bug":
        append_under("## Bugs", pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"))
    elif cmd == "decision":
        text = LOG.read_text(encoding="utf-8")
        n = len(re.findall(r"^\d+\. ", text.split("## Needs decision")[1].split("\n## ")[0], re.M)) + 1
        append_under("## Needs decision", f"{n}. {sys.argv[2]}")
    else:
        sys.exit(__doc__)
