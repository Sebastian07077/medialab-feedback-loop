#!/usr/bin/env bash
# The gate before any final render. Plan -> build check -> automatic director -> directed page -> audit -> stills to look at.
# usage: bash pre_render.sh PAGE.html WORKDIR scene_plan.json       (writes PAGE_directed.html and WORKDIR/direction/)
# exit 0: render PAGE_directed.html.   exit 1: the listed shots must be rewritten or restaged by whoever makes the episode, then run this again (at most three rounds). Don't ask Sebastian.
set -uo pipefail
t=$(cd "$(dirname "$0")" && pwd); page=$(realpath "$1"); work=$(realpath "$2"); plan=$(realpath "$3"); out="$work/direction"; mkdir -p "$out"; done_page="${page%.html}_directed.html"; bad=0
python3 "$t/plan_check.py" "$plan" | tee "$out/plan_check.txt"; [ "${PIPESTATUS[0]}" = 0 ] || { echo "STOP: answer the open questions in the plan first."; exit 1; }
node "$t/direct.mjs" "$page" "$work" --plan "$plan" --out "$out/direct_overrides.json" --report "$out/direction_report.json" | tee "$out/direct.txt"; [ "${PIPESTATUS[0]}" = 0 ] || bad=1
[ -s "$out/direct_overrides.json" ] || exit 1
python3 "$t/apply_direction.py" "$page" "$out/direct_overrides.json" "$done_page" || exit 1
node "$t/shot_audit.mjs" "$done_page" "$work" --plan "$plan" --out "$out/audit.json" | tee "$out/audit.txt"
times=$(python3 -c "import json,sys; print(','.join('%.2f' % (s['a'] + .7 * s['dur']) for s in json.load(open(sys.argv[1]))['shots']))" "$out/audit.json")
node "$t/board.mjs" "$done_page" "$work" "$out/stills" --times "$times" --scale .4 && echo "Look at every picture in $out/stills before rendering."
[ $bad = 0 ] && echo "GATE: PASS, render $(basename "$done_page")" || { echo "GATE: NOT YET, see STILL lines above"; exit 1; }
