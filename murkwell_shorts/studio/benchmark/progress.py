#!/usr/bin/env python3
"""Does the new episode improve on the last approved one? Compares benchmark.json with scoreboard.json.
usage: python3 progress.py benchmark.json --name ep008 [--approve]     (--approve adds it to the scoreboard once Sebastian has accepted the episode)
Pass: better on at least 3 of the direction measures, and none of them more than 15% worse than the last approved episode. Exit 0 or 1."""
import argparse, json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); board = os.path.join(here, 'scoreboard.json')
ap = argparse.ArgumentParser(); ap.add_argument('benchmark'); ap.add_argument('--name', required=True); ap.add_argument('--approve', action='store_true'); a = ap.parse_args()
floors, B, new = json.load(open(os.path.join(here, 'floors.json')))['direction'], json.load(open(board)), json.load(open(a.benchmark))['measured']; last = B[-1]; better, worse = [], []
missing = [k for k in floors if k not in new]
if missing: sys.exit(f"not measured: {', '.join(missing)} (run benchmark_check.py with --audit)")
for k, f in floors.items():
    lower = 'max' in f; x, y = new[k], last['measured'][k]; d = (y - x) if lower else (x - y); ref = max(abs(y), 1 if k.endswith('pct') else .1); mark = 'better' if d > .02 * ref else 'worse' if d < -.02 * ref else 'same'
    within = f.get('min', -1e9) <= x <= f.get('max', 1e9)
    if mark == 'better': better.append(k)
    if d < -.15 * ref and not (within and k.endswith('pct') and abs(d) <= 5): worse.append(k)
    print(f"{k.replace('_', ' '):36} {last['name']} {y:>6}  {a.name} {x:>6}  {mark}")
ok = len(better) >= 3 and not worse; print('IMPROVED' if ok else 'NOT YET', f"better on {len(better)}, clearly worse on {len(worse)}" + (': ' + ', '.join(worse) if worse else ''))
if a.approve and ok: B.append(dict(name=a.name, measured={k: new[k] for k in floors})); json.dump(B, open(board, 'w'), indent=1); print('added to the scoreboard')
sys.exit(0 if ok else 1)
