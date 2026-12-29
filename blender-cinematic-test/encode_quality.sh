#!/usr/bin/env bash
# Run after the complete 144-frame sequence has rendered.
set -euo pipefail
cd "$(dirname "$0")"
for ((i=1;i<=144;i++)); do printf -v f 'quality_frames/frame_%04d.png' "$i"; test -s "$f"; done
ffmpeg -hide_banner -loglevel warning -y -framerate 24 -i quality_frames/frame_%04d.png -frames:v 144 \
  -vf "nlmeans=s=6:p=7:r=11,hqdn3d=1.2:1.2:2.5:2.0,scale=540:960:flags=lanczos,subtitles=story-preview.srt:force_style='FontName=DejaVu Sans,FontSize=18,Bold=1,Outline=2,Shadow=0,MarginV=47,Alignment=2'" \
  -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -movflags +faststart OWIW_Memory_Shop_Clean_Test.mp4
