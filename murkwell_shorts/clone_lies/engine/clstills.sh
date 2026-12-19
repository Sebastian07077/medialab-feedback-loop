#!/usr/bin/env bash
# usage: ngstills.sh "t1,t2,..." name
cd /tmp/sn && ./clbuild.sh && echo '{}' > /tmp/cl/work/story.json && echo '{}' > /tmp/cl/work/hud.json && rm -f /tmp/cl/work/still_*.jpg && PAGE=cl.html NODE_MODULES=/tmp/nm/node_modules timeout 900 node render.mjs /tmp/cl/work/story.json /tmp/cl/work /tmp/cl/work/hud.json --stills "$1" --label dev 2>&1 | grep -v "^still" | tail -8
ls /tmp/cl/work/still_*.jpg | sort -t_ -k2 -n > /tmp/cl/l.txt; n=$(wc -l < /tmp/cl/l.txt); args=""; for f in $(cat /tmp/cl/l.txt); do args="$args -i $f"; done
ffmpeg -loglevel error -y $args -filter_complex "hstack=$n,scale=$((n*270)):-1" /tmp/cl/work/$2.jpg
