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
[ -f "$src" ] || { echo "ERROR: script not found: $src" >&2; exit 2; }
case "$mode" in preview|final) ;; *) echo "ERROR: mode must be preview or final: $mode" >&2; exit 2 ;; esac
if [ -n "${OWIW_PYTHON:-}" ]; then
  PYTHON="$OWIW_PYTHON"
elif [ -x "$HOME/Desktop/owiw-studio/.venv/bin/python" ]; then
  PYTHON="$HOME/Desktop/owiw-studio/.venv/bin/python"
else
  PYTHON="$(command -v python3)"
fi
if [ -z "$PYTHON" ] || [ ! -x "$PYTHON" ]; then echo "ERROR: Python 3.10 interpreter not found; set OWIW_PYTHON" >&2; exit 2; fi
"$PYTHON" -c 'import sys; raise SystemExit("ERROR: Python 3.10 is required, got %s" % sys.version.split()[0]) if sys.version_info[:2] != (3, 10) else None'
if [ -z "${OWIW_BLENDER:-}" ] && [ -x "/Applications/Blender.app/Contents/MacOS/Blender" ]; then
  export OWIW_BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
fi
[ -n "${OWIW_BLENDER:-}" ] && [ -x "$OWIW_BLENDER" ] || { echo "ERROR: Blender executable not found; set OWIW_BLENDER" >&2; exit 2; }
command -v ffmpeg >/dev/null 2>&1 || { echo "ERROR: ffmpeg not found on PATH" >&2; exit 2; }
command -v ffprobe >/dev/null 2>&1 || { echo "ERROR: ffprobe not found on PATH" >&2; exit 2; }
model_dir="${OWIW_MODEL_DIR:-$(dirname "$0")/models}"
for model in kokoro-v1.0.int8.onnx voices-v1.0.bin; do
  [ -s "$model_dir/$model" ] || { echo "ERROR: missing model weight: $model_dir/$model" >&2; exit 2; }
done
free_kib="$(df -Pk . | awk 'NR==2 {print $4}')"
[ "${free_kib:-0}" -ge 10485760 ] || { echo "ERROR: less than 10 GiB free on the render volume (${free_kib:-0} KiB)" >&2; exit 2; }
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
