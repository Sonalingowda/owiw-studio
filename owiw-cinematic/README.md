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
 
After approving the visual boards, run `bash render_all.sh`. The default is 540x960 source frames at native 30 fps, exported at 1080x1920; set OWIW_W=1080 OWIW_H=1920 for native full-size frames, at much greater cost. Quality needs actual shot-motion review. Outputs are work/erases_part1.mp4, work/erases_part2.mp4 and work/erases_combined.mp4 only after successful rendering. Resuming the command reuses matching complete frame checkpoints and cached speech. Do not confuse stills or audio-only files with an exported video.

See CHECKLIST.md and HANDOFF.md for verified results, remaining work, and the UI integration boundary.

For a short **actual-motion QA** clip, render a manually selected shot using `show.py --preview-frames`, then use `python export_video.py --help` for the explicit partial export. The normal build requires every real frame, including both split variants, and verifies the finished MP4 before publishing. It streams composition to FFmpeg without duplicating hundreds of edited PNGs.

## Local studio API
Start `python engine_api.py` from this folder after setup and model verification. Run the independent studio-ui gateway on port 8767 (in a separate checkout). Click Load approved episode, then Generate Video. Only the approved two-part episode is available; arbitrary script generation is not implemented. The worker returns real line/frame counts; completed part MP4s are individually verified, and the combined export is checked before it appears. This can take hours on CPU. Check `work/jobs/<job-id>/worker.log` for errors. Use the normal Mac Blender build with denoising; on this headless QA machine `OWIW_DENOISE=0` is necessary and grain remains.
