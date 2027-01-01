#!/usr/bin/env bash
# One command: script -> video.  Usage:
#   ./run_video.sh inbox/<name>.txt            (preview, 540x960, fast)
#   ./run_video.sh inbox/<name>.txt final      (1080x1920, slow)
# Scripts stay local in inbox/ (git-ignored). Output is copied to ~/Desktop/OWIW_Videos/.
set -euo pipefail
cd "$(dirname "$0")"
src="${1:?usage: ./run_video.sh inbox/<name>.txt [final]}"
mode="${2:-preview}"
name="$(basename "$src" .txt)"
if [ -n "${OWIW_PYTHON:-}" ]; then
  PYTHON="$OWIW_PYTHON"
elif [ -x "$HOME/Desktop/owiw-studio/.venv/bin/python" ]; then
  PYTHON="$HOME/Desktop/owiw-studio/.venv/bin/python"
else
  PYTHON="$(command -v python3)"
fi
if [ -z "${OWIW_BLENDER:-}" ] && [ -x "/Applications/Blender.app/Contents/MacOS/Blender" ]; then
  export OWIW_BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
fi
mkdir -p work/stories
"$PYTHON" -c "from script.parser import write_story; import sys; write_story(sys.argv[1], 'work/stories')" "$src"
if [ "$mode" = "final" ]; then
  export OWIW_W=1080 OWIW_H=1920 OWIW_SAMPLES="${OWIW_SAMPLES:-32}"
else
  export OWIW_W=540 OWIW_H=960 OWIW_SAMPLES="${OWIW_SAMPLES:-12}"
fi
"$PYTHON" build.py "work/stories/$name.json"
out="$HOME/Desktop/OWIW_Videos"; mkdir -p "$out"
cp "work/$name.mp4" "$out/${name}_${mode}.mp4"
echo "DONE: $out/${name}_${mode}.mp4"
