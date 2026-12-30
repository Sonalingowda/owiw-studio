#!/bin/bash
# Renders Part 1, Part 2 and the combined video at 1080x1920, 30 fps. Safe to stop and rerun: finished frames are kept.
set -e
cd "$(dirname "$0")"
python story.py
python build.py stories/erases_part1.json
python build.py stories/erases_part2.json
printf "file 'erases_part1.mp4'\nfile 'erases_part2.mp4'\n" > work/list.txt
ffmpeg -v error -y -f concat -safe 0 -i work/list.txt -c copy work/erases_full.mp4
echo "DONE: work/erases_full.mp4"
