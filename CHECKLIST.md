# OWIW implementation checklist

Progress = ✅ tasks / every listed status task. Only verified tasks are completed. This is engineering progress, not a monetization or cinematic-quality score.

**Overall: 13/34 completed (38.2%).**

## Phase 1 — baseline and reproducibility
- ✅ [01] Inspect prior GitHub and all four supplied ZIPs; compare revisions. Source baseline main 7059f7c, latest sets from task 3; retain approved Niko geometry.
- ✅ [02] Preserve the exact approved narrator sample and timing via hash-checked local import. Both hash checks passed using uploaded ZIP.
- ✅ [03] Create a local Blender/FFmpeg CLI, no paid API calls. 2.917s actual Blender-to-MP4 smoke test passed.
- ✅ [04] Validate scene schemas, timing, cast, action and audio length. Five Python unittest cases passed.
- ✅ [05] Exclude private audio, caches, generated renders and model binaries from Git. Ignore rules and explicit source-only commit manifest.
## Phase 2 — character performance
- ✅ [06] Preserve Niko's approved base geometry, colors and identity; add ankle pivots at original rest transforms. Rendered baseline and revised stills; no new identity asset.
- ✅ [07] Keyframe expressions, blink and gaze. Six original-story low-res stills rendered; actual street sequence rendered.
- 🔄 [08] Purposeful planted-foot gait / run, weight transfer: planar IK implemented; street smoke rendered; contact accuracy and run need motion QA.
- 🔄 [09] Two-character reach and phone handoff: world-space arm IK implemented, stills rendered; consecutive-frame interaction verification pending.
- ✅ [10] Make shopkeeper silhouette readable with brighter charcoal and separate lights, preserve hood identity. Revised shop still visually inspected: hood, coat and arms now readable.
- ⬜ [11] Add full-body rig constraints, foot contact correction and more natural hand articulation.
- ⬜ [12] Validate consistent characters across all new episode camera angles.
## Phase 3 — town and sets
- ✅ [13] Integrate supplied deterministic street, shop and home sets. Six initial stills rendered without Blender errors.
- ✅ [14] Animated snowfall and moving street vehicle/residents: actual 35-frame street rendered with added vehicle and two distinct residents.
- 🔄 [15] Transparent jars, moving wisps and brighter shop lighting: integrated; motion and final look QA pending.
- ⬜ [16] Extend world to consistent square, bell tower, mountain dam and pedestrian routes.
- ⬜ [17] Complete water, erosion, disappearing residents and restoration effects for confirmed episode.
- ⬜ [18] Build reusable crowd blocking, landmark map, and full weather/time-of-day presets.
## Phase 4 — cinematic direction and story
- ✅ [19] Structured camera position/movement options, shot-specific blocking, depth-of-field option. Original story stills and tracking-shot MP4 generated.
- 🔄 [20] Import confirmed two-part script word-for-word with shot durations, visual beats and emotional metadata.
- ⬜ [21] Direct and verify action/camera alignment across every shot of Parts 1 and 2.
- ⬜ [22] Implement deliberate shot cuts, flashbacks, split screen, countdown, abrupt cliffhanger and final reveal.
- ⬜ [23] Review script causality and preserve the surprise (no statue/dam reveal in Part 1).
## Phase 5 — narration and audio
- ✅ [24] No voice fallback; approved WAV required and validated against duration. Original preview audio import and smoke output verified.
- ✅ [25] Burn readable phrase captions and preserve narration track. Smoke MP4: 540×960, H.264/AAC, 70 exported frames, full decode passed.
- 🔄 [26] Exact caption cue ingestion and licensed local SFX mix implemented; exact cue/mix integration tests pending.
- ⚠️ [27] Generate/record new approved-voice narration for both parts; approved new WAVs unavailable and no verified offline voice model installed.
- ⬜ [28] Emotion/pace/emphasis performance audit and precise word alignment for full episode.
## Phase 6 — local product and delivery
- ⬜ [29] Connect local web UI to real validated render queue, progress/logs and MP4.
- ⬜ [30] Connect a free local story model to structured prompt-to-story validation without hallucinated capabilities.
- ⬜ [31] Verify failure states, resume, cancellation and rendering on M1 Air 8GB.
- ⬜ [32] Render and inspect a lightweight test of the confirmed new story.
- ⬜ [33] Render both full episodes with approved narration, captions and editing.
- ⬜ [34] Final human playback approval, quality review and monetization-safe originality audit.

## Verification log
- Linux Blender 4.3.2 / FFmpeg: original-story six draft stills, and 35 native frames at 12fps exported to 70 frames at 24fps. Duration 2.9167s; H.264 540×960 and AAC. Full decode succeeded.
- Five Python tests pass. Audio SHA-256 and timing SHA-256 verified against the uploaded approved asset.
- No M1 test, full episode or confirmed new narration claimed.
