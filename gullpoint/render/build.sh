#!/usr/bin/env bash
# page.html = shared code-drawn base (from Lanternfall) + 2D helpers + cast + Gull Point world/HUD
cd "$(dirname "$0")" && cat base.part helpers.part cast.part motion.part gull.part > page.html
