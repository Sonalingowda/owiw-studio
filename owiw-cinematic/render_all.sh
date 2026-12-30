#!/usr/bin/env bash
# Run with the approved Kokoro voice and only genuine rendered frames.
set -euo pipefail
cd "$(dirname "$0")"
PYTHON="${OWIW_PYTHON:-python3}"
export OWIW_FPS="${OWIW_FPS:-30}"
export OWIW_W="${OWIW_W:-540}" OWIW_H="${OWIW_H:-960}" OWIW_SAMPLES="${OWIW_SAMPLES:-32}"
command -v ffmpeg >/dev/null
"$PYTHON" -c 'import numpy, soundfile, PIL, kokoro_onnx'
for part in 1 2; do
  "$PYTHON" build.py "stories/erases_part${part}.json"
done
printf "file 'erases_part1.mp4'\nfile 'erases_part2.mp4'\n" > work/concat.txt
ffmpeg -v error -y -f concat -safe 0 -i work/concat.txt -c copy -movflags +faststart work/erases_combined.mp4
