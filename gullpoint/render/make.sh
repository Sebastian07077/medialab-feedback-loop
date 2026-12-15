#!/usr/bin/env bash
# One command: episode JSON -> finished MP4 ($0: Kokoro voices, local render).
# usage: make.sh episodes/epNN.json <workdir> [hud.json]   (env: KOKORO_MODELS, NODE_MODULES)
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); CD=${CODEDRAWN:-/mnt/project-files/video-pipeline/codedrawn}
S=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); W=$2; mkdir -p "$W"
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$S")
if [ -n "${3:-}" ]; then cp "$3" "$W/hud.json"; else python3 -c "import json,sys;print(json.dumps({'day':json.load(open(sys.argv[1]))['day']}))" "$S" > "$W/hud.json"; fi
"$D/build.sh"
python3 -I "$CD/tts_cd.py" "$S" "$W" "${KOKORO_MODELS:-$CD/models}"
python3 -I "$D/mix.py" "$S" "$W"
python3 -I "$CD/captions_cd.py" "$S" "$W"
node "$D/render.mjs" "$S" "$W" "$W/hud.json" --fps 30
ffmpeg -loglevel error -y -i "$W/video_noaudio.mp4" -i "$W/mix.wav" -vf "ass=$W/captions.ass" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -af "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89" -shortest -movflags +faststart "$W/$ID.mp4"
echo "$W/$ID.mp4"
