#!/usr/bin/env bash
# Engine v2 showcase: four benchmark scenes in a storm, cut together with their own foley, ambience, rain and thunder.
# usage: bash showcase.sh OUTDIR [page]      (renders segments, mixes audio per scene, concatenates, muxes)
set -e
here="$(cd "$(dirname "$0")" && pwd)"; OUT="${1:-/tmp/bench/showcase}"; PAGE="${2:-bench_after.html}"; mkdir -p "$OUT"
export NODE_MODULES=${NODE_MODULES:-/tmp/nm/node_modules}
# scene  from  to  flashes (scene time)
SEGS=("aerial 3.0 8.0 [6.9]" "ferry 3.4 10.0 [4.6,8.9]" "interact 2.2 6.0 []" "chase 0.6 6.8 [3.0]" "night 1.2 8.0 []")
cd "$here"; i=0; : > "$OUT/list.txt"
for s in "${SEGS[@]}"; do read sc f t fl <<< "$s"; i=$((i+1))
  pf=""; [ "$sc" = ferry ] && pf="--planfile audio/ferry_plan.json"
  if [ ! -f "$OUT/seg$i.mp4" ]; then
    node bench.mjs "$OUT" $pf --page "$PAGE" --scene $sc --motion 2 --look 2 --from $f --to $t --plan "{\"clean\":true,\"storm\":{\"flashes\":$fl}}" --out seg$i.mp4 > "$OUT/seg$i.log" 2>&1
  fi
  python3 bench_mix.py $sc after "$OUT/seg$i.full.wav" "{\"flashes\":$fl}" > /dev/null
  echo "file 'seg$i.mp4'" >> "$OUT/list.txt"; echo "$OUT/seg$i.full.wav $f $t" >> "$OUT/audio.txt.tmp"
done
mv "$OUT/audio.txt.tmp" "$OUT/audio.txt"
python3 - "$OUT" <<'EOF'
import sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
out = sys.argv[1]; parts = []
for line in open(f'{out}/audio.txt'):
    p, f, t = line.split(); x, sr = sf.read(p); x = x[int(float(f) * sr):int(float(t) * sr)]
    fade = int(.012 * sr); r = np.linspace(0, 1, fade)[:, None] if x.ndim > 1 else np.linspace(0, 1, fade)
    x[:fade] *= r; x[-fade:] *= r[::-1]; parts.append(x)
y = np.concatenate(parts)
sys.path.insert(0, '/mnt/project-files/video-pipeline/pipeline'); import loudgate   # -16 LUFS, no moment > +4 LU, -2 dBTP
y = loudgate.tame(y, sr); print('loudness', loudgate.report(y, sr))
sf.write(f'{out}/showcase.wav', y.astype(np.float32), sr); print('audio', round(len(y) / sr, 2), 's')
EOF
ffmpeg -y -loglevel error -f concat -safe 0 -i "$OUT/list.txt" -c copy "$OUT/showcase_video.mp4"
ffmpeg -y -loglevel error -i "$OUT/showcase_video.mp4" -i "$OUT/showcase.wav" -c:v copy -c:a aac -b:a 256k -shortest "$OUT/gullpoint_engine_v2_showcase.mp4"
python3 "$here/qc_audio.py" "$OUT/gullpoint_engine_v2_showcase.mp4" || echo "QC FAILED: check the mix before sending"
echo "done $OUT/gullpoint_engine_v2_showcase.mp4"
