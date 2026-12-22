#!/usr/bin/env bash
# full render split at scene starts, four at a time: seg7.sh TAG
cd __DIR__; rm -f render/$1.done
printf '%s\n' "35.311 46.362" "0 6.023" "6.023 15.531" "23.558 35.311" "46.362 58.055" "58.055 68.953" "15.531 23.558" "68.953 74.703" | xargs -P 4 -L 1 bash -c 'PAGE=${PAGE:-ep7_directed.html} node engine/render.mjs work/story.json work work/hud.json --from $1 --to $2 --out ../render/$0_$1.mp4 > render/$0_$1.log 2>&1' $1
echo ALLDONE > render/$1.done
