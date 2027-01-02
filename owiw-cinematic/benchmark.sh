#!/usr/bin/env bash
# Benchmark one shot under several render settings. Writes only to ~/Desktop/owiw_bench.
# Usage: OWIW_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender ./benchmark.sh [story.json]
# Optional: FRAMES=10 (default) to change frame count.
set -euo pipefail
cd "$(dirname "$0")"
BL="${OWIW_BLENDER:?set OWIW_BLENDER to the Blender binary}"
FRAMES="${FRAMES:-10}"
STORY="${1:-work/stories/town_chooses_2027_part1.json}"
[ -f "$STORY" ] || { mkdir -p work/stories; python3 -c "from script.parser import write_story; write_story('inbox/town_chooses_2027_part1.txt','work/stories')"; STORY=work/stories/town_chooses_2027_part1.json; }
case "$(uname -s)" in
  Darwin) TIME_ARGS=(-l) ;;
  Linux) TIME_ARGS=(-v) ;;
  *) echo "ERROR: benchmark supports macOS or Linux, got $(uname -s)" >&2; exit 2 ;;
esac
OUT="${OWIW_BENCH_OUT:-$HOME/Desktop/owiw_bench}"; rm -rf "$OUT"; mkdir -p "$OUT"
python3 -c "import json,sys;s=json.load(open(sys.argv[1]));json.dump([float(x['seconds']) for x in s['shots']],open(sys.argv[2],'w'))" "$STORY" "$OUT/timing.json"
run() {
  local name="$1"; shift
  local d="$OUT/$name"; mkdir -p "$d"
  local t0 t1; t0=$(python3 -c 'import time; print(time.time())')
  { env "$@" OWIW_SHOTS=0 /usr/bin/time "${TIME_ARGS[@]}" "$BL" -b --python-exit-code 1 --python show.py -- \
      "$STORY" "$OUT/timing.json" "$d" --preview-frames "$FRAMES" ; } > "$d/log.txt" 2> "$d/time.txt"
  local status=$?
  t1=$(python3 -c 'import time; print(time.time())')
  local frames; frames=$(find "$d" -maxdepth 1 -name '*.png' -type f | wc -l | tr -d ' ')
  local peak; peak=$(grep -iE 'maximum resident set size|maximum resident set size \(kbytes\)' "$d/time.txt" 2>/dev/null | awk '{print $1; exit}')
  local bytes; bytes=$(du -sk "$d" | awk '{print $1 * 1024}')
  local total per; total=$(awk -v a="$t0" -v b="$t1" 'BEGIN {printf "%.3f", b-a}')
  per=$(awk -v t="$total" -v n="$frames" 'BEGIN {if (n) printf "%.3f", t/n; else print "n/a"}')
  echo "$name | exit=$status | frames=$frames | total=${total}s | ${per}s/frame | peak_kb=${peak:-n/a} | output_bytes=$bytes"
}
echo "Benchmark: $FRAMES frames, shot 0, $STORY"
run cycles12_cpu   OWIW_ENGINE=CYCLES OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=12
run cycles6_cpu    OWIW_ENGINE=CYCLES OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=6
run cycles12_gpu   OWIW_ENGINE=CYCLES OWIW_GPU=1 OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=12
run eevee_draft    OWIW_ENGINE=BLENDER_EEVEE OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=12
python3 - "$OUT" <<'PY'
import glob, os, sys
from PIL import Image, ImageDraw
root = sys.argv[1]
names = ('cycles12_cpu', 'cycles6_cpu', 'cycles12_gpu', 'eevee_draft')
tiles = []
for name in names:
    paths = sorted(glob.glob(os.path.join(root, name, '*.png')))
    if not paths: continue
    image = Image.open(paths[0]).convert('RGB'); image.thumbnail((270, 480))
    tile = Image.new('RGB', (270, 520), 'white')
    tile.paste(image, ((270 - image.width) // 2, 30)); ImageDraw.Draw(tile).text((8, 8), name, fill='black')
    tiles.append(tile)
if len(tiles) != 4: raise SystemExit('comparison requires one still from each successful configuration')
comparison = Image.new('RGB', (1080, 520), 'white')
for i, tile in enumerate(tiles): comparison.paste(tile, (i * 270, 0))
comparison.save(os.path.join(root, 'compare.png'))
print('Comparison: ' + os.path.join(root, 'compare.png'))
PY
echo "Results and stills: $OUT"
