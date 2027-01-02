#!/usr/bin/env bash
# Benchmark one shot under several render settings. Writes only to ~/Desktop/owiw_bench.
# Usage: OWIW_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender ./benchmark.sh [story.json]
# Optional: FRAMES=10 (default) to change frame count.
set -uo pipefail
cd "$(dirname "$0")"
BL="${OWIW_BLENDER:?set OWIW_BLENDER to the Blender binary}"
FRAMES="${FRAMES:-10}"
STORY="${1:-work/stories/town_chooses_2027_part1.json}"
[ -f "$STORY" ] || { mkdir -p work/stories; python3 -c "from script.parser import write_story; write_story('inbox/town_chooses_2027_part1.txt','work/stories')"; STORY=work/stories/town_chooses_2027_part1.json; }
TIMECMD=""; [ "$(uname -s)" = "Darwin" ] && TIMECMD="/usr/bin/time -l"
OUT="$HOME/Desktop/owiw_bench"; rm -rf "$OUT"; mkdir -p "$OUT"
python3 -c "import json,sys;s=json.load(open(sys.argv[1]));json.dump([float(x['seconds']) for x in s['shots']],open(sys.argv[2],'w'))" "$STORY" "$OUT/timing.json"
run() {
  local name="$1"; shift
  local d="$OUT/$name"; mkdir -p "$d"
  local t0 t1; t0=$(date +%s)
  { env "$@" OWIW_SHOTS=0 $TIMECMD "$BL" -b --python-exit-code 1 --python show.py -- \
      "$STORY" "$OUT/timing.json" "$d" --preview-frames "$FRAMES" ; } > "$d/log.txt" 2> "$d/time.txt"
  local status=$?
  t1=$(date +%s)
  local frames; frames=$(find "$d" -name "*.png" | wc -l | tr -d ' ')
  local peak; peak=$(grep -i "maximum resident set size" "$d/time.txt" 2>/dev/null | awk '{print $1}')
  local bytes; bytes=$(du -sk "$d" | awk '{print $1}')
  local per=$(( frames > 0 ? (t1 - t0) / frames : 0 ))
  echo "$name | exit=$status | frames=$frames | total=$((t1-t0))s | ~${per}s/frame | peak_bytes=${peak:-n/a} | folder_kb=$bytes"
}
echo "Benchmark: $FRAMES frames, shot 0, $STORY"
run cycles12_cpu   OWIW_ENGINE=CYCLES OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=12
run cycles6_cpu    OWIW_ENGINE=CYCLES OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=6
run cycles12_gpu   OWIW_ENGINE=CYCLES OWIW_GPU=1 OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=12
run eevee_draft    OWIW_ENGINE=BLENDER_EEVEE OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=12
echo "Results and stills: $OUT (compare the PNGs side by side for look)"
