#!/usr/bin/env bash
# page.html = shared code-drawn base (from Lanternfall) + 2D helpers + cast + Gull Point world/HUD
cd "$(dirname "$0")" && cat base.part helpers.part cast.part motion.part gull.part > page.html
# trailer page: same world + trailer builds/shots, inserted before the closing script tag
head -n -1 page.html > page_trailer.html && cat trailer.part civ.part >> page_trailer.html && echo '</script></body></html>' >> page_trailer.html
