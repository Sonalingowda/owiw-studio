# OWIW cinematic engine (recovered Claude continuation)
This is the original cinematic source recovered from OWIW_cinematic_project.zip, now isolated on the cinematic-engine branch. Approved character builders and the two-part New Year script remain intact. No cloud API, paid service or alternate narrator.

## Local run on Mac
Install Blender and FFmpeg, then use Python 3.12+:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-host.txt
export OWIW_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender
python build.py stories/erases_part1.json --audio-only
OWIW_FPS=12 OWIW_W=270 OWIW_H=480 OWIW_SAMPLES=8 python build.py stories/erases_part1.json --visual-stills
```
The first synthesis downloads the exact Kokoro model weights (approximately 115 MB), checked against SHA-256. Optional OWIW_MODEL_DIR points at existing weights. No fallback voice. Test Metal separately (OWIW_GPU=1), since this is not benchmarked on the M1 8GB.
 
After approving the visual boards, run `bash render_all.sh`. The default is native 1080x1920 source frames at 30 fps, exported at 1080x1920. Override OWIW_W and OWIW_H only for cheaper QA. Full native output may be very slow on an 8 GB M1. Quality needs actual shot-motion review. Outputs are work/erases_part1.mp4, work/erases_part2.mp4 and work/erases_combined.mp4 only after successful rendering. Resuming the command reuses matching complete frame checkpoints and cached speech. Do not confuse stills or audio-only files with an exported video.

See CHECKLIST.md and HANDOFF.md for verified results, remaining work, and the UI integration boundary.

For a short **actual-motion QA** clip, render a manually selected shot using `show.py --preview-frames`, then use `python export_video.py --help` for the explicit partial export. The normal build requires every real frame, including both split variants, and verifies the finished MP4 before publishing. It streams composition to FFmpeg without duplicating hundreds of edited PNGs.

## Local studio API
Start `python engine_api.py` from this folder after setup and model verification. Run the independent studio-ui gateway on port 8767 (in a separate checkout). Click Load approved episode, then Generate Video. Only the approved two-part episode is available; arbitrary script generation is not implemented. The worker returns real line/frame counts; completed part MP4s are individually verified, and the combined export is checked before it appears. This can take hours on CPU. Check `work/jobs/<job-id>/worker.log` for errors. Use the normal Mac Blender build with denoising; on this headless QA machine `OWIW_DENOISE=0` is necessary and grain remains.

## Owner acceptance run (Mac)
From the repository root, with the host dependencies installed and Blender executable set:
```bash
python3 -m unittest discover owiw-cinematic/tests
python3 owiw-cinematic/make.py owiw-cinematic/stories/erases_part1.json --preview
```
The complete preview defaults to 270×480 at 12 actual frames per second, outputs `owiw-cinematic/work/erases_part1_preview.mp4`, and writes `owiw-cinematic/reports/erases_part1_report.md` containing total elapsed time and measured encoded LUFS. The 20-minute target is unverified; use Metal only after verifying it on the Mac. Planned 60s can expand for narration. Preview and final resume only verified frame checkpoints. The new CLI applies compression and measured loudness targeting; `build.py` remains the legacy separate entry point. Plain-text scenes currently use square staging rather than arbitrary location generation.
