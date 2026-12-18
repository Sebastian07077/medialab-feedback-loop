#!/usr/bin/env bash
# bench.html = the live Gull Point engine (render/*.part) + motion2.part (if present) + bench.part
# Usage: bash build.sh [srcdir]   (srcdir defaults to ../render; pass a frozen snapshot to rebuild an old engine)
here="$(cd "$(dirname "$0")" && pwd)"; R="${1:-$here/../render}"
{ cat "$R"/base.part "$R"/fx.part "$R"/helpers.part "$R"/cast.part "$R"/motion.part
  [ -f "$R/motion2.part" ] && cat "$R/motion2.part"
  [ -f "$R/cine.part" ] && cat "$R/cine.part"
  [ -f "$R/props.part" ] && cat "$R/props.part"
  [ -f "$R/particles.part" ] && cat "$R/particles.part"
  [ -f "$R/weather.part" ] && cat "$R/weather.part"
  head -n -2 "$R"/gull.part; cat "$R"/d02.part; cat "$here"/bench.part "$here"/scenes.part; [ -f "$here/cine_bench.part" ] && cat "$here/cine_bench.part"; tail -n 2 "$R"/gull.part; } > "$here/${OUT:-bench.html}"
echo "built $here/${OUT:-bench.html} from $R"
