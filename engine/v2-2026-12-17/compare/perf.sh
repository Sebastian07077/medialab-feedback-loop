#!/bin/bash
# Engine timing on an idle machine (4 vCPU, no GPU). Output: /tmp/bench/perf.log
L=/tmp/bench/perf.log; : > $L; cd /mnt/project-files/gull-point/engine/bench; export NODE_MODULES=/tmp/nm/node_modules
echo "load_before $(cat /proc/loadavg)" >> $L
for pg in bench_baseline.html:1:1 bench_after.html:2:2; do IFS=: read p m l <<< "$pg"
  s=$(date +%s.%N); node bench.mjs /tmp/bench/perf_tmp --page $p --scene ferry --motion $m --look $l --from 4 --to 6 --out perf.mp4 > /dev/null 2>&1; e=$(date +%s.%N)
  echo "threejs $p 60frames_s $(echo "$e - $s" | bc)" >> $L; done
B=/opt/bpyenv/bin/python; C=/mnt/project-files/craft/engine/compare/blender_bench.py
for job in BLENDER_WORKBENCH:1 BLENDER_EEVEE:32 CYCLES:32 CYCLES:128; do IFS=: read en sm <<< "$job"
  $B $C $en $sm /tmp/bench/bl_full_${en}_$sm.png 100 2>&1 | grep RENDER_SECONDS >> $L; done
G=/opt/godot/Godot_v4.5.1-stable_linux.x86_64; export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
for n in 1 61; do rm -rf /tmp/gd_out; mkdir -p /tmp/gd_out; s=$(date +%s.%N)
  xvfb-run -a -s "-screen 0 1080x1920x24" $G --path /opt/godot/bench --rendering-driver vulkan --resolution 1080x1920 --write-movie /tmp/gd_out/f.png --fixed-fps 30 --quit-after $n > /dev/null 2>&1; e=$(date +%s.%N)
  echo "godot_forward_plus_lavapipe frames $n s $(echo "$e - $s" | bc)" >> $L; done
echo "ALLDONE $(date -u +%T)" >> $L
