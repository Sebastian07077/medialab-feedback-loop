#!/usr/bin/env bash
# usage: dmstills.sh "t1,t2,..." name
cd /tmp/sn && ./dm2build.sh && rm -f /tmp/dm2/work/still_*.jpg && PAGE=dm2.html NODE_MODULES=/tmp/nm/node_modules timeout 900 node render.mjs /tmp/dm2/work/story.json /tmp/dm2/work /tmp/dm2/work/hud.json --stills "$1" --label dev 2>&1 | grep -v "^still" | tail -8
ls /tmp/dm2/work/still_*.jpg | sort -t_ -k2 -n > /tmp/dm2/l.txt; n=$(wc -l < /tmp/dm2/l.txt); args=""; for f in $(cat /tmp/dm2/l.txt); do args="$args -i $f"; done
ffmpeg -loglevel error -y $args -filter_complex "hstack=$n,scale=$((n*270)):-1" /tmp/dm2/work/$2.jpg
