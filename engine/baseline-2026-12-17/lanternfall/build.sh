#!/usr/bin/env bash
# page.html = shared code-drawn helpers (base.part, from video-pipeline/codedrawn) + 2D helpers + Lanternfall world/UI
cd "$(dirname "$0")" && cat base.part fx.part helpers.part lantern.part > page.html
