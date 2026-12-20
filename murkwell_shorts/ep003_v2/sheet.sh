#!/usr/bin/env bash
# usage: sheet.sh "t1,t2,..." name  -> /tmp/e3/work/name.jpg
cd /tmp/e3/work && rm -f still_*.jpg && PAGE=ep3.html NODE_MODULES=/tmp/nm/node_modules timeout 1800 node /tmp/sn/render.mjs story.json /tmp/e3/work hud.json --stills "$1" --label dev 2>&1 | grep -v "^still" | tail -3
ls still_*.jpg | sort -t_ -k2 -n > l.txt; n=$(wc -l < l.txt); args=""; for f in $(cat l.txt); do args="$args -i $f"; done
ffmpeg -loglevel error -y $args -filter_complex "hstack=$n,scale=$((n*360)):-1" $2.jpg
