#!/usr/bin/env bash
# Run with the approved Kokoro voice and only genuine rendered frames.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${OWIW_PYTHON:-python3}"
export OWIW_FPS="${OWIW_FPS:-30}"
export OWIW_W="${OWIW_W:-1080}" OWIW_H="${OWIW_H:-1920}" OWIW_SAMPLES="${OWIW_SAMPLES:-32}"
command -v ffmpeg >/dev/null
"$PYTHON" -c 'import numpy, soundfile, PIL, kokoro_onnx'
for part in 1 2; do
  "$PYTHON" build.py "stories/erases_part${part}.json"
done
"$PYTHON" combine.py work/erases_part1.mp4 work/erases_part2.mp4 work/erases_combined.mp4
