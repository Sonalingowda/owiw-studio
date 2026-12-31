#!/usr/bin/env bash
# Render the exact locked golden-ticket episode, both parts, in actual native vertical frames.
set -euo pipefail
PART=both
CHECK_ONLY=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --part)
      [[ $# -ge 2 ]] || { echo "Missing value for --part" >&2; exit 2; }
      PART="$2"; shift 2;;
    --check-only) CHECK_ONLY=1; shift;;
    *) echo "Usage: $0 [--part 1|2|both] [--check-only]" >&2; exit 2;;
  esac
done
case "$PART" in
  1|2) PARTS=("$PART");;
  both) PARTS=(1 2);;
  *) echo "Invalid --part value: $PART" >&2; exit 2;;
esac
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
"$PYTHON" ticket_preflight.py --part "$PART"
if [[ "$CHECK_ONLY" == 1 ]]; then exit 0; fi
for n in "${PARTS[@]}"; do
  if [[ -n "${OWIW_NARRATION_ROOT:-}" ]]; then
    "$PYTHON" build.py "stories/town_chooses_2027_part${n}.json" --narration-dir "$OWIW_NARRATION_ROOT/town_chooses_2027_part${n}"
  else
    "$PYTHON" build.py "stories/town_chooses_2027_part${n}.json"
  fi
done
for n in "${PARTS[@]}"; do
  echo "Verified MP4: ${OWIW_WORK_ROOT:-$PWD/work}/town_chooses_2027_part${n}.mp4"
done
