"""Compare numeric benchmark outputs against the QA baseline (ignores timing/metadata)."""
import json, math, sys
base = json.load(open(sys.argv[1])); cur = json.load(open(sys.argv[2]))
def flat(o, p=''):
    if isinstance(o, dict):
        for k, v in o.items():
            if k.endswith('elapsed_ms') or k in ('timestamp', 'duration_ms', 'runtime_ms'): continue
            yield from flat(v, f'{p}.{k}')
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from flat(v, f'{p}[{i}]')
    else:
        yield p, o
b = dict(flat(base.get('benchmarks', base))); c = dict(flat(cur.get('benchmarks', cur)))
diffs = []
for k in sorted(set(b) | set(c)):
    x, y = b.get(k), c.get(k)
    if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
        if not (math.isclose(x, y, rel_tol=1e-9, abs_tol=1e-12) or (math.isnan(x) and math.isnan(y))):
            diffs.append((k, x, y))
    elif x != y:
        diffs.append((k, x, y))
print(f"{len(b)} baseline values, {len(diffs)} differ")
for d in diffs[:20]: print("  ", d)
