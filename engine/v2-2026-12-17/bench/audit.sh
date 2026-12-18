#!/usr/bin/env bash
# Engine audit: every bench scene, one still per second -> contact sheet, the shot planner's choices, and the main
# character's peak arm speed/acceleration (snaps). Writes OUTDIR/report.md + OUTDIR/<scene>_sheet.jpg.
# usage: bash audit.sh OUTDIR [page] [scenes...]     (~10 min per scene on 4 cores; run alone, not beside a render)
set -e
here="$(cd "$(dirname "$0")" && pwd)"; OUT="${1:-/tmp/audit}"; PAGE="${2:-bench_after.html}"; shift 2 || true
SCENES=("${@:-ferry chase interact aerial night}"); [ $# -eq 0 ] && SCENES=(ferry chase interact aerial night)
export NODE_MODULES=${NODE_MODULES:-/tmp/nm/node_modules}
declare -A WHO=([ferry]=kip [chase]=juno [interact]=kip [aerial]=kip [night]=ansel)
declare -A DUR=([ferry]=10 [chase]=8 [interact]=8 [aerial]=8 [night]=8)
mkdir -p "$OUT"; cd "$here"
echo "# Engine audit $(TZ=America/New_York date '+%Y-%m-%d %H:%M ET')  page=$PAGE" > "$OUT/report.md"
for sc in "${SCENES[@]}"; do
  d="$OUT/$sc"; rm -rf "$d"; mkdir -p "$d"; pf=""; [ "$sc" = ferry ] && pf="--planfile audio/ferry_plan.json"
  st=$(python3 -c "print(','.join(str(t+.5) for t in range(${DUR[$sc]})))")
  js="(()=>{const d=JSON.parse(armTrace('${WHO[$sc]}',0,${DUR[$sc]},30));let vs=0,ac=0,at=0;for(let i=2;i<d.length;i++)for(const j of [1,2]){const v1=(d[i][j]-d[i-1][j])*30,v0=(d[i-1][j]-d[i-2][j])*30;vs=Math.max(vs,Math.abs(v1));const a=Math.abs(v1-v0)*30;if(a>ac){ac=a;at=d[i][0]}}return JSON.stringify({maxSpeed:+vs.toFixed(1),maxAccel:Math.round(ac),at})})()"
  node bench.mjs "$d" $pf --page "$PAGE" --scene $sc --motion 2 --look 2 --stills "$st" --plan '{"clean":true}' --dump-plan 1 --eval "$js" > "$d/log.txt" 2>&1 || true
  python3 - "$d" "$OUT/${sc}_sheet.jpg" <<'EOF'
import sys, glob
from PIL import Image
fs = sorted(glob.glob(sys.argv[1] + '/still_*.jpg'), key=lambda p: float(p.split('_')[-1][:-4]))
if fs:
    ims = [Image.open(f) for f in fs]; w, h = ims[0].size; s = 4
    o = Image.new('RGB', (w // s * min(len(ims), 8), h // s * ((len(ims) + 7) // 8)))
    for i, im in enumerate(ims): o.paste(im.resize((w // s, h // s)), ((i % 8) * w // s, (i // 8) * h // s))
    o.save(sys.argv[2], quality=85)
EOF
  python3 - "$d/log.txt" "$sc" >> "$OUT/report.md" <<'EOF'
import sys, json
log = open(sys.argv[1]).read(); sc = sys.argv[2]; print(f"\n## {sc}")
for l in log.splitlines():
    if l.startswith('EVAL '): m = json.loads(json.loads(l[5:]) if l[5:].startswith('"') else l[5:]); print(f"- arms: peak speed {m['maxSpeed']} rad/s, peak accel {m['maxAccel']} rad/s2 at {m['at']} s" + ("  ** SNAP? (> 600)" if m['maxAccel'] > 600 else ''))
    if l.startswith('SHOT_PLAN '):
        for k, v in json.loads(l[10:]).items(): print(f"- plan {k}: yaw {v['yaw']} pitch {v['pitch']} fov x{v['fovK']} | {v['why'][0]}" + ("  ** sliver" if ' sl1' in v['why'][0] else ''))
n = log.count('still '); print(f"- stills rendered: {n}" + ("" if n else "  ** RENDER FAILED, see log"))
EOF
done
echo "done $OUT/report.md"
