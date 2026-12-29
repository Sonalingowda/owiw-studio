#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
if [[ ! -x "$BLENDER" ]]; then
  echo "Install the Apple Silicon version of Blender 4.3+ from blender.org/download, then run this again."
  read -r -p "Press Enter to close."
  exit 1
fi
"$BLENDER" -b "$PWD/OWIW_Memory_Shop_Test.blend" --python "$PWD/mac_render.py"
read -r -p "Press Enter to close."
