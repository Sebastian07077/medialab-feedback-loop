#!/usr/bin/env bash
# usage: sheet4.sh "t1,t2,..." name [width]  -> /tmp/e4/name.jpg
cd /tmp/e4/work && rm -f still_*.jpg && PAGE=ep4.html NODE_MODULES=/tmp/nm/node_modules timeout 1800 node /tmp/sn/render.mjs story.json /tmp/e4/work hud.json --stills "$1" --label dev 2>&1 | grep -v "^still" | tail -5
ls still_*.jpg | sort -t_ -k2 -n > l.txt; n=$(wc -l < l.txt); args=""; for f in $(cat l.txt); do args="$args -i $f"; done
ffmpeg -loglevel error -y $args -filter_complex "hstack=$n,scale=$((n*${3:-300})):-1" /tmp/e4/$2.jpg
