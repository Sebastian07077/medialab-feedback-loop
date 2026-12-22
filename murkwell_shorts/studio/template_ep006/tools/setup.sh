#!/usr/bin/env bash
# Start a new episode from the Ep006 engine.  usage: bash setup.sh EPISODE_DIR   (a new, empty folder on the local disk)
# Makes EPISODE_DIR/{engine,work,out,render}: engine/ is ready to build, work/ holds the Ep006 example until you replace it.
set -euo pipefail
here=$(cd "$(dirname "$0")/.." && pwd); [ $# -eq 1 ] || { echo "usage: bash setup.sh EPISODE_DIR"; exit 1; }
[ ! -e "$1" ] || [ -z "$(ls -A "$1")" ] || { echo "$1 is not empty"; exit 1; }
mkdir -p "$1"/{engine,work,out,render}; dir=$(cd "$1" && pwd)
cp "$here"/parts/*.part "$here"/tools/* "$dir/engine/"; cp "$here"/example_ep006/* "$dir/work/"
# the scripts were written for fixed folders: point them at this episode
sed -i "s#/tmp/sn#$dir/engine#g; s#/tmp/e6#$dir#g; s#/tmp/nm/node_modules#$dir/engine/node_modules#g" "$dir"/engine/*.{py,mjs,sh}
cd "$dir/engine"; npm install --no-audit --no-fund --silent three@0.170.0 three-mesh-bvh@0.9.0
pw=$(node -p "require('path').dirname(require.resolve('playwright/package.json'))"); ln -sfn "$pw" node_modules/playwright; ln -sfn "$(dirname "$pw")/playwright-core" node_modules/playwright-core
bash ep6build.sh; echo "ready: $dir/engine ($(wc -c < ep6.html) bytes)"
