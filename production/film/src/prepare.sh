#!/bin/bash
set -euo pipefail
source env.sh
mkdir -p work qa blender deliverables
"$B" -b --factory-startup "${YMY_MODEL:-../圆明园·秋日盛景.blend}" -t 3 --python-exit-code 1 -P src/film.py
