# The Town That Chooses Who Enters 2027
Owner locked this script on 31 Dec 2026. The exact spoken dialogue is in `ticket_episode.py` and the two generated story JSONs. Both original Erases Its Past files remain untouched. The final silent action and exact end caption are separate from the narration. Visual-only ticket labels use Mara, Arjun and Elias (the sweeper); those names do not change the spoken script.

## Run on the Mac
From the repository, with the existing virtual environment activated, Blender and FFmpeg installed and the two existing verified Kokoro files accessible:

```sh
export OWIW_MODEL_DIR=/path/to/existing/models
bash owiw-cinematic/render_ticket_episode.sh
```

The script defaults to native 1080×1920, 30 fps, 128 Cycles samples, approved block-v2 Niko, and the existing narrator configuration. No new voice. Leave OWIW_MODEL_DIR unset if the files are in the normal `owiw-cinematic/models/` directory. The script detects the standard Mac Blender installation. There is a 5 GiB free-space guard and rendered frames are cleared after a verified part export; MP4 outputs are retained. It is not a sub-20-minute guarantee. For quick local review, override dimensions and samples explicitly.

## Verification / checklist
- ✅ Exact dialogue implemented as two separate scene programs, 13 + 16 beats; regression tests check locked data and ending.
- ✅ Physical tickets, party set, sweeper, golden door, mansion, vehicles, phone and estate sets implemented and built by Blender.
- ✅ All 29 scene builds and rigid-leg assertions passed; 35 host unit tests passed.
- ✅ Actual review frames rendered, including 1080×1920 estate and reveal stills at 32 samples; not final-quality animation. Native CPU timing was roughly one minute per frame for selected scenes.
- ⚠️ Narration: existing Kokoro voice unchanged. Live generation was blocked by an unexpected dependency telemetry/privacy issue; audio for this script is not verified. No substitute or older narration attached.
- ⬜ Both complete 1080×1920/30 fps MP4s: not rendered; CPU time and narration blocker.
- ⬜ Full motion, captions, loudness and final visual QA: pending. Preview stills reveal rough party seating and low-poly city detail; kiss is a posed embrace, jacket reveal and key transfer are approximate, final fireworks and phone action need motion QA. Some low-sample previews are visibly noisy. Final camera and three-ticket insert adjustments are scene-build tested only.

4/7 tasks complete (57% of this episode-specific checklist, not render percentage).
