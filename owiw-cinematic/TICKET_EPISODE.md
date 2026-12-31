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

## Follow-up visual and storage polish
- The spoken lines in both parts were compared directly with commit `88462014e95cf36cea6c5eec9f1a74333e5d39fb`. All 29 line values are unchanged; a fixed hash regression test locks this result.
- Reblocked the mansion and car views; added classical portico, roof, balconies, trim and planted beds. A real 1080×1920, 48-sample frame confirmed the wider mansion view. This remains a stylized block world, not photorealism.
- Rebuilt the street bench as a slatted seat and aligned Niko to it (still needs full shot motion QA). In the key handover, the prop tracks the giver's actual elbow/hand and transfers to the receiving hand during contact; Blender pose assertions measured hand distance under 0.04 world units at the midpoint and exact attached endpoints. Both rigs remain knee-free.
- Captions now use short phrases in the lower third, with keyword highlights; timing remains estimated within each actual speech span.
- When `OWIW_KEEP_FRAMES=0` (default launcher), production encodes and validates each shot into an H.264 segment before deleting only that shot's source frames. Joins checked segments with the original normalized narration mix, verifies the native final MP4, then removes the segment cache. No upscaling or frame substitution. Synthetic export fixtures verified frame count, audio duration, cleanup and missing-frame refusal. The 5 GiB guard stays enabled. Real full-episode segmented export remains pending because the approved voice run and long render are blocked.
- Latest host suite: 39 passing tests. The full episode checklist remains 4/7 (57%): no completed full episode or verified narration is claimed.

- ✅ Production launcher now explicitly selects Cycles and denoising and clears inherited fast-CPU settings. `test_ticket_launcher.py` passed with deliberately conflicting environment values; this verifies launcher configuration, not a full render.

- ✅ Opening-only narrated review: recovered one exact existing speech-cache line matching locked script, am_puck, pitch 1.10 and model fingerprint; 9.52375s speech. Rendered 117 distinct native 270×480 frames at 12 fps; 9.75s H.264/AAC MP4 decoded without errors, measured −14.68 LUFS and −1.02 dBTP. Caption timing is estimated, low-sample grain remains. No new speech service calls, no full episode claim. The other 27 nonempty narration lines remain unavailable here. Full host suite after launcher fix: 40 tests passed. Full-episode checklist remains 4/7, not a render percentage. No generated media committed.

- ✅ Added an explicit portable narration checkpoint (`generate_ticket_audio.sh` on the user's Mac; `OWIW_NARRATION_ROOT=/absolute/path/to/work bash render_ticket_episode.sh` to reuse). Validates story digest, declared voice recipe and model fingerprints, WAV integrity, sample rate, timing and shot count before rendering. New bundles include metadata and no network synthesis is called during imports. Fixtures tested; 46 host tests passed. This does not prove the authenticity of a supplied WAV, generate missing speech in this environment, or complete the episode. No generated media committed.

- ✅ Rendered locked Part 1 shots 2–3 as a visual-only continuation at provisional scripted durations (4s and 5s): 108 distinct native 270×480 Blender frames, 12 fps, nine-second H.264 MP4, decoded without errors; post-denoised for review. Checked ticket text and expression in sampled frames. No narration, final-quality render or timing-alignment claim. Together with the earlier narrated opening, three of 29 shots have full-length motion review; full episode checklist is still 4/7. No generated media committed.


## 1 Jan 2027 — verified full narration
- ✅ Synthesized all 28 spoken lines with the existing local Kokoro model, `am_puck` and pitch 1.10; segment 16 in Part 2 is the intentional silent final scene. Both original story files match the review branch Git blob hashes; no dialogue, cast, or voice recipe changes.
- ✅ Both portable narration bundles pass `read_bundle` validation at production 30 fps: Part 1 = 63.300 s / 1,899 planned frames; Part 2 = 68.333 s / 2,050 planned frames, 24 kHz mono PCM. Measured premux integrated loudness −14.65 and −14.67 LUFS, true peaks −0.76 and −1.17 dBTP respectively; final video mux has its own peak limiter and final AAC peak still needs checking. All 46 host tests passed.
- ✅ Rejoined previously rendered opening and ticket shots to the exact new narration timing, with lower-third captions. The initial verified review is 217 actual source frames at 12 fps (270×480), 18.083 s, H.264/AAC; no generated image or interpolated motion used. This is a low-resolution review, not the final episode.
- ⚠️ Native 1080×1920 / 128-sample production attempt failed before the first frame: the installed cloud Blender 4.3.2 build lacks OpenImageDenoise. Do not silently turn off final-quality denoising. Use the existing production launcher on an OIDN-capable Blender installation, optionally importing the new validated narration bundle with `OWIW_NARRATION_ROOT`. No full episode MP4 yet; the native render gate and full audiovisual QA remain pending.
- Episode checklist advances to 5/7 verified milestones (71%, not percentage of rendered frames). Generated media remains outside Git.

- ✅ Rendered the fourth scene as 48 additional genuine 270×480 frames at 12 fps in 3m 25.675s (12 Cycles samples, OIDN unavailable). Assembled the first four scenes into a 22.083s, 265-frame narrated review, with per-shot spatial/temporal noise reduction before captions. Measured preview audio −14.74 LUFS and −1.03 dBTP. Raised only ticket-insert captions to a lower safe position below the printed names and re-ran all 46 host tests. Native 30fps animation and full quality are still pending; tested cloud preview rate implies that full-resolution production is a substantially longer task. No generated media committed.
