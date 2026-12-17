#!/usr/bin/env bash
# page.html = shared code-drawn base + look layer + 2D helpers + cast + motion + Gull Point world/HUD + episode shots (epNN parts)
cd "$(dirname "$0")" && { cat base.part fx.part helpers.part cast.part motion.part motion2.part props.part particles.part weather.part; head -n -2 gull.part; cat d02.part; tail -n 2 gull.part; } > page.html
