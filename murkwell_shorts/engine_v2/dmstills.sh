#!/usr/bin/env bash
# usage: dmstills.sh "t1,t2,..." name
cd /tmp/sn && ./dmbuild.sh && rm -f /tmp/dm/work/still_*.jpg && PAGE=dm.html NODE_MODULES=/tmp/nm/node_modules timeout 900 node render.mjs /tmp/dm/work/story.json /tmp/dm/work /tmp/dm/work/hud.json --stills "$1" --label dev 2>&1 | grep -v "^still" | tail -8
ls /tmp/dm/work/still_*.jpg | sort -t_ -k2 -n > /tmp/dm/l.txt; n=$(wc -l < /tmp/dm/l.txt); args=""; for f in $(cat /tmp/dm/l.txt); do args="$args -i $f"; done
ffmpeg -loglevel error -y $args -filter_complex "hstack=$n,scale=$((n*270)):-1" /tmp/dm/work/$2.jpg
