#!/usr/bin/env bash
# Side-by-side before/after for one benchmark scene, plus each side muxed with its own sound.
# usage: bash compare.sh SCENE VIDDIR WAVDIR OUTDIR
#   VIDDIR/SCENE_before.mp4, SCENE_after.mp4 (from queue renders); WAVDIR/SCENE_before.wav, SCENE_after.wav (bench_mix.py)
# writes OUTDIR/SCENE_before.mp4, SCENE_after.mp4 (with sound) and SCENE_side_by_side.mp4 (after-sound; 1080x960)
set -e
sc=$1; V=$2; A=$3; O=$4; mkdir -p "$O"
for m in before after; do
  ffmpeg -y -loglevel error -i "$V/${sc}_$m.mp4" -i "$A/${sc}_$m.wav" -c:v copy -c:a aac -b:a 256k -shortest "$O/${sc}_$m.mp4"
done
ffmpeg -y -loglevel error -i "$V/${sc}_before.mp4" -i "$V/${sc}_after.mp4" -i "$A/${sc}_after.wav" \
  -filter_complex "[0:v]scale=540:960[a];[1:v]scale=540:960[b];[a][b]hstack=inputs=2,format=yuv420p[v]" \
  -map "[v]" -map 2:a -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 256k -shortest "$O/${sc}_side_by_side.mp4"
echo "built $O/${sc}_{before,after,side_by_side}.mp4"
python3 "$(dirname "$0")/qc_audio.py" "$O/${sc}_after.mp4" "$O/${sc}_before.mp4" || echo "QC FAILED: check the mix before sending"
