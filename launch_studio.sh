#!/usr/bin/env bash
# Launch the engine and its same-checkout UI; no paid APIs.
set -euo pipefail
cd "$(dirname "$0")"
if [[ -n "${OWIW_PYTHON:-}" ]]; then PYTHON="$OWIW_PYTHON"
elif [[ -x .venv/bin/python ]]; then PYTHON="$PWD/.venv/bin/python"
else PYTHON=python3; fi
if [[ -z "${OWIW_BLENDER:-}" && -x /Applications/Blender.app/Contents/MacOS/Blender ]]; then
  export OWIW_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
fi
case "${1:---preview}" in
  --preview) export OWIW_W=270 OWIW_H=480 OWIW_FPS=24 OWIW_SAMPLES=8 ;;
  --final) export OWIW_W=1080 OWIW_H=1920 OWIW_FPS=30 OWIW_SAMPLES=128 ;;
  *) echo "Usage: bash launch_studio.sh [--preview|--final]" >&2; exit 2 ;;
esac
export OWIW_NIKO_AVATAR=block-v2 OWIW_CINEMATIC_GLOW=1
export OWIW_KEEP_FRAMES="${OWIW_KEEP_FRAMES:-0}" OWIW_MIN_FREE_GB="${OWIW_MIN_FREE_GB:-5}"
export OWIW_TTS_THREADS="${OWIW_TTS_THREADS:-2}"
export OWIW_THREADS="${OWIW_THREADS:-4}"
export OWIW_MODEL_DIR="${OWIW_MODEL_DIR:-$PWD/owiw-cinematic/models}"
"$PYTHON" -c 'import onnxruntime; onnxruntime.disable_telemetry_events(); import numpy,soundfile,PIL,kokoro_onnx,certifi' || {
  echo "Install dependencies: $PYTHON -m pip install -r owiw-cinematic/requirements-host.txt" >&2; exit 1;
}
"$PYTHON" owiw-cinematic/engine_api.py --port 8766 &
engine=$!
trap 'kill "$engine" 2>/dev/null || true; if [[ -n "${ui:-}" ]]; then kill "$ui" 2>/dev/null || true; fi' EXIT INT TERM
"$PYTHON" studio-ui/server.py --port 8767 &
ui=$!
echo "OWIW Studio: http://127.0.0.1:8767 ($OWIW_W x $OWIW_H, $OWIW_FPS fps)"
if command -v open >/dev/null 2>&1; then open http://127.0.0.1:8767; fi
wait "$ui"
