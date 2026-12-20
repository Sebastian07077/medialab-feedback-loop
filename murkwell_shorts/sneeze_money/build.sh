#!/usr/bin/env bash
cd "$(dirname "$0")" && cat base.part fx.part helpers.part motion.part motion2.part sn_core.part sn_sets.part sn_shots.part sn_main.part > page.html
