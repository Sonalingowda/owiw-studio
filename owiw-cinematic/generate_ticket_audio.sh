#!/usr/bin/env bash
# Run locally with the previously installed, verified Kokoro model files.
# No downloads are initiated by this launcher; keep the machine offline if desired.
set -euo pipefail
cd "$(dirname "$0")"
export OWIW_MODEL_DIR="${OWIW_MODEL_DIR:-$PWD/models}"
export OWIW_FPS="${OWIW_FPS:-30}"
export OWIW_WORK_ROOT="${OWIW_WORK_ROOT:-$PWD/work}"
for name in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
  if [[ ! -f "$OWIW_MODEL_DIR/$name" ]]; then
    echo "Missing existing model $OWIW_MODEL_DIR/$name. No download attempted." >&2
    exit 1
  fi
done
PYTHON="${OWIW_PYTHON:-python3}"
for n in 1 2; do
  "$PYTHON" build.py "stories/town_chooses_2027_part${n}.json" --audio-only
done
echo "Transfer audio.wav and narration.json from each episode directory:"
echo "$OWIW_WORK_ROOT/town_chooses_2027_part1"
echo "$OWIW_WORK_ROOT/town_chooses_2027_part2"
