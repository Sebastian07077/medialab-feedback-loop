#!/usr/bin/env bash
# One command: episode JSON + current world state -> finished MP4.
# usage: make.sh episodes/epNN.json <workdir>      (env: KOKORO_MODELS, NODE_MODULES; ELEVENLABS_API_KEY optional)
set -euo pipefail
D=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$D/.." && pwd); CD=${CODEDRAWN:-$ROOT/../../video-pipeline/codedrawn}
[ -d "$CD" ] || CD=/mnt/project-files/video-pipeline/codedrawn
S=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); W=$2; mkdir -p "$W"
ID=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['id'])" "$S")
(cd "$ROOT" && python3 -m lanternfall hud) > "$W/hud.json"        # numbers on screen come only from the world state
"$D/build.sh"
python3 -I "$CD/tts_cd.py" "$S" "$W" "${KOKORO_MODELS:-$CD/models}"
python3 -I "$D/mix.py" "$S" "$W"
python3 -I "$CD/captions_cd.py" "$S" "$W"
sed -i 's/AI-assisted animation · AI voices/AI-assisted animation · AI voices/' "$W/captions.ass"
node "$D/render.mjs" "$S" "$W" "$W/hud.json" --fps 30
ffmpeg -loglevel error -y -i "$W/video_noaudio.mp4" -i "$W/mix.wav" -vf "ass=$W/captions.ass" -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -ar 48000 -af "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89" -shortest -movflags +faststart "$W/$ID.mp4"
echo "$W/$ID.mp4"
