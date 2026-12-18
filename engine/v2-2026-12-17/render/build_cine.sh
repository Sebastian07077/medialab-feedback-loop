#!/usr/bin/env bash
# page_cine.html = the Day 2 page (build.sh) + CINE 1.0 cameras (cine.part + d02_cine.part). page.html is untouched.
cd "$(dirname "$0")" && { cat base.part fx.part helpers.part cast.part motion.part motion2.part props.part particles.part weather.part cine.part; head -n -2 gull.part; cat d02.part d02_cine.part; tail -n 2 gull.part; } > page_cine.html
