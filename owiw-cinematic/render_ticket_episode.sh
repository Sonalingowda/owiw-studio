#!/usr/bin/env bash
# Render the exact locked golden-ticket episode, both parts, in actual native vertical frames.
set -euo pipefail
cd "$(dirname "$0")"
export OWIW_W="${OWIW_W:-1080}" OWIW_H="${OWIW_H:-1920}" OWIW_FPS="${OWIW_FPS:-30}" OWIW_SAMPLES="${OWIW_SAMPLES:-128}"
# Do not inherit the fast/no-denoise settings from an earlier review run.
export OWIW_ENGINE=CYCLES OWIW_DENOISE=1
unset OWIW_FAST_CPU
export OWIW_NIKO_AVATAR=block-v2 OWIW_CINEMATIC_GLOW=1
export OWIW_KEEP_FRAMES=0 OWIW_MIN_FREE_GB=5
export OWIW_EXPORT_W="$OWIW_W" OWIW_EXPORT_H="$OWIW_H"
if [[ -z "${OWIW_BLENDER:-}" && -x /Applications/Blender.app/Contents/MacOS/Blender ]]; then
  export OWIW_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
fi
PYTHON="${OWIW_PYTHON:-python3}"
for n in 1 2; do
  if [[ -n "${OWIW_NARRATION_ROOT:-}" ]]; then
    "$PYTHON" build.py "stories/town_chooses_2027_part${n}.json" --narration-dir "$OWIW_NARRATION_ROOT/town_chooses_2027_part${n}"
  else
    "$PYTHON" build.py "stories/town_chooses_2027_part${n}.json"
  fi
done
echo "Both verified MP4s: ${OWIW_WORK_ROOT:-$PWD/work}/town_chooses_2027_part{1,2}.mp4"
