#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${OWIW_PYTHON:-python3}"
export OWIW_FPS="${OWIW_FPS:-30}"
export OWIW_W="${OWIW_W:-1080}" OWIW_H="${OWIW_H:-1920}"
export OWIW_SAMPLES="${OWIW_SAMPLES:-128}"
export OWIW_NIKO_AVATAR=block-v2
"$PYTHON" make.py stories/erases_part1.json --final
"$PYTHON" make.py stories/erases_part2.json --final
"$PYTHON" combine.py work/erases_part1_final.mp4 work/erases_part2_final.mp4 work/erases_combined_final.mp4
