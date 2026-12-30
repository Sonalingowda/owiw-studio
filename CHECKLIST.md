# OWIW implementation checklist

Progress = ✅ tasks / every listed status task. Only verified tasks are completed. This is engineering progress, not a monetization or cinematic-quality score.

**Overall: 24/35 completed (68.6%).**

## Phase 1 — baseline and reproducibility
- ✅ [01] Inspect prior GitHub and all four supplied ZIPs; compare revisions. Source baseline main 7059f7c, latest sets from task 3; retain approved Niko geometry.
- ✅ [02] Preserve the exact approved narrator sample and timing via hash-checked local import. Both hash checks passed using uploaded ZIP.
- ✅ [03] Create a local Blender/FFmpeg CLI, no paid API calls. 2.917s actual Blender-to-MP4 smoke test passed.
- ✅ [04] Validate scene schemas, timing, cast, action and audio length. Five Python unittest cases passed.
- ✅ [05] Exclude private audio, caches, generated renders and model binaries from Git. Ignore rules and explicit source-only commit manifest.
## Phase 2 — character performance
- ✅ [06] Preserve Niko's approved base geometry, colors and identity; add ankle pivots at original rest transforms. Rendered baseline and revised stills; no new identity asset.
- ✅ [07] Keyframe expressions, blink and gaze. Six original-story low-res stills rendered; actual street sequence rendered.
- 🔄 [08] Purposeful planted-foot gait / run, weight transfer: planar IK implemented; 71 walking and 44 running stance-frame pairs measured zero ankle displacement; natural acceleration, weight transfer and cinematic motion QA remain.
- 🔄 [09] Two-character reach and phone handoff: world-space arm IK implemented; phone prop changes world position at three measured frames. Continuous contact and visual handover QA remain.
- ✅ [10] Make shopkeeper silhouette readable with brighter charcoal and separate lights, preserve hood identity. Revised shop still visually inspected: hood, coat and arms now readable.
- ⬜ [11] Add full-body rig constraints, foot contact correction and more natural hand articulation.
- ✅ [12] Validate consistent characters across all new episode camera angles: 15 principal-character instances across 12 shots match base local mesh/curve geometry and material base-color digests; all 12 revised draft shots inspected.
## Phase 3 — town and sets
- ✅ [13] Integrate supplied deterministic street, shop and home sets. Six initial stills rendered without Blender errors.
- ✅ [14] Animated snowfall and moving street vehicle/residents: actual 35-frame street rendered with added vehicle and two distinct residents.
- ✅ [15] Transparent jars, moving wisps and brighter shop lighting: integrated; revised stills inspected and wisp rotation numerically verified.
- 🔄 [16] Extend world to consistent square, bell tower, mountain dam and pedestrian routes. Square/dam reused geometry implemented; all twelve visual beats previewed; full layout/lighting polish pending.
- 🔄 [17] Original stylized wave wall, cracks, hand transparency and restoration blocking rendered as draft stills; curled 12.5-unit wave mesh with animated foam/spray, material-based crowd disappearance, alarm and restoration tested; eight houses grouped and keyframed to sink/disappear and restore at identical coordinates; stylized debris and separate counter-wish papers tested. Physical fluid simulation and polished cinematic effects remain pending.
- ✅ [18] Build reusable square crowd blocking, landmark map, and weather/time-of-day presets: deterministic slots, clock/bell/statue coordinates, day/night/snow/storm presets, schema guard and measured snow/rain motion. Other sets retain their existing environment setup.
## Phase 4 — cinematic direction and story
- ✅ [19] Structured camera position/movement options, shot-specific blocking, depth-of-field option. Original story stills and tracking-shot MP4 generated.
- ✅ [20] Import confirmed two-part script word-for-word with shot durations, visual beats and emotional metadata. Both 60s target arrays and part boundaries verified by unit tests.
- 🔄 [21] Direct and verify action/camera alignment across every shot of Parts 1 and 2. All 12 draft stills rendered and inspected; revised 12-beat montage, wave and statue framing, bell fall and repair travel checked; close-up timing, expressive poses and full-time motion QA pending.
- 🔄 [22] Beat-specific cameras, clock, bell, dam repair and cloth reveal blocking implemented; end text/black cut support added, true split-screen draft still rendered, end-card export decoded; cloth reveal and reported statue projection tested; full continuity review pending.
- ✅ [23] Preserve surprise: part 1 has no dam repair or statue-reveal action; unit test passes. Causality: bell → dam inspection → repair → town survives; counter-wish erases Niko’s wish.
## Phase 5 — narration and audio
- ✅ [24] No voice fallback; approved WAV required and validated against duration. Original preview audio import and smoke output verified.
- ✅ [25] Burn readable phrase captions and preserve narration track. Smoke MP4: 540×960, H.264/AAC, 70 exported frames, full decode passed.
- ✅ [26] Exact caption cue ingestion and licensed local SFX mix implemented; 35-frame preview encoded with two timed cues and a silent test fixture, full decode passed.
- ✅ [27] Generate narration for both parts with recovered approved local recipe: official int8 Kokoro model and voice-pack digests pinned; am_puck, speed .92, pitch 1.10. The reproduced prior line matches approved WAV at 0.999958 high-pass waveform correlation and original .15s lead. All 12 exact-script takes generated and assembled without cutting spoken audio.
- 🔄 [28] Approved-take assembly supports pauses and bounded pitch-preserving tempo adjustment; silent fixture and refusal tests pass. 12 actual verified-voice takes assembled with measured timings, bounded pitch-preserving speedup and phrase cues. Part 1 60s, Part 2 62.1667s; precise word alignment and expressive performance review remain pending.
## Phase 6 — local product and delivery
- ✅ [29] Local browser studio connected to validated real render queue, progress/logs and MP4. HTTP integration: actual 35-frame render, completed status, byte-range HTTP 206, MP4 download and decode pass.
- 🔄 [30] Optional local Ollama prompt-to-JSON endpoint implemented and structure validator tested; live Ollama model unavailable, end-to-end story generation unverified.
- 🔄 [31] Invalid input and narration mismatch unit tests pass; resume manifest, cancellation route and one-job queue implemented. M1, actual cancellation and interrupted resume QA pending.
- ✅ [32] Lightweight confirmed-story test: six previsualization stills and one-second silent clock-square MP4 (24 native frames, 540×960), decoded successfully.
- ✅ [33] Render both complete first-cut episodes with approved narration, captions and editing. 720 native frames per part at 270×480/12fps, retimed and upscaled to 540×960/24fps H.264/AAC. Both separate files (60.000s and 62.167s) and combined 122.210s review MP4 passed full decoding and non-silent audio checks. Visual polish and human review remain in task 34.
- ⬜ [34] Final human playback approval, quality review and monetization-safe originality audit.
- ✅ [35] Produce clean full-HD finishing exports from both approved first cuts. Scene-aware motion interpolation, spatial/temporal denoise, caption/cut protection, constant frame-rate repair and original AAC packet preservation. Both parts and combined export verified with FFmpeg/ffprobe; no native-1080p or full-quality animation claim.

## Verification log
- Linux Blender 4.3.2 / FFmpeg: original-story six draft stills, and 35 native frames at 12fps exported to 70 frames at 24fps. Duration 2.9167s; H.264 540×960 and AAC. Full decode succeeded.
- Twelve Python tests pass. Audio SHA-256 and timing SHA-256 verified against the uploaded approved asset.
- No M1 test, full episode or confirmed new narration claimed.

- Confirmed story: two 60s timelines, 143 and 178 words. Final beats require over 240 WPM at target durations; flag for voice timing review without rewriting approved lines. Six draft scene stills and 24-frame silent hook; not a finished film. Exact caption and SFX fixture encode passed.

- Local HTTP integration: real Blender render from uploaded original audio excerpt, 35 source frames, completed state, HTTP 206 partial content, downloaded MP4 decoded. Approved take assembly unit tests pass; optional local Ollama untested.

- Motion QA: Blender evaluated 71 walking and 44 running planted stance pairs with zero measured ankle displacement; animated snowfall, wisp rotation and three phone positions passed. All 12 draft scene stills rendered with split-screen composition; end-card MP4 decoded. Draft montage review found wave and statue framing need further work. Twelve Python tests pass.

Split-screen motion smoke: six composited PNG frames (180×320, 24 fps) verified, with distinct consecutive frames.

- Milestone 5: 16 Python tests pass; Blender motion checks passed for wave growth, spray, clock alarm, bell traversal, rope movement, dam workers, statue cover/visibility, and precipitation motion. 15 principal-cast geometry/color signatures match original base across all 12 beats. All 12 updated draft stills rendered and inspected, with separate bell framing correction. Silent 1-second wave/reveal animation smoke has 24 native frames, decoded H.264 540×960 at 24fps. Draft rendering only; not final footage.

- Milestone 6: recovered exact local Niko voice (approved reference correlation 0.999958), 12 new takes measured and fitted (no new voice), 20 Python tests, Blender destruction/restoration and two-paper movement tests passed. Full draft render in progress, no finished episode claimed here. Original procedural Foley (no music) and measured-shot phrase estimates added.

- Milestone 7: rendered all 1,440 native frames, assembled both narrations, estimated phrase captions and original Foley, and exported both parts plus combined review MP4. All three decoded without error: 60.000s / 62.167s / 122.210s (including AAC padding). Native 270×480 at 12fps, 3 samples; output 540×960 at 24fps via frame repetition and retiming. Part 1 montage checked, visible grain; no high-end visual quality claim. 20 unit tests passed again. Local M1 and human approval remain pending.


- Milestone 8: polished both first-cut MP4s with FFmpeg local denoise, 12→24fps motion-compensated interpolation, Lanczos upscaling to 1080×1920, source-caption-band and exact-cut frame protection. Fixed terminal timestamp gap; 1,440 and 1,492 video frames at constant 24fps; durations 60.000s and 62.1667s. Original AAC packet SHA-256 matches both inputs exactly. Combined film 2,932 frames, 122.2097s including audio padding. Representative comparisons reviewed, 3 new finishing tests passed; 1-second pre-caption interpolation integration test rendered 12 source frames into 24 output frames, decoded. Remaining: native high-quality re-render, more natural character animation, visual QA and M1 validation.


## Independent cinematic-engine continuation
See [owiw-cinematic/CHECKLIST.md](owiw-cinematic/CHECKLIST.md). The original engine checklist above is unchanged. Claude's imported cinematic engine is not merged into main.

## Owner Mac acceptance checklist (2026-12-30)
Standalone acceptance progress: **4/8 completed (50%)**. This is separate from older engine task totals.
- ✅ [1] Owner M1 Mac: host dependencies successfully installed in Python 3.10 venv, including soundfile.
- ✅ [2] Full discovered Python unit suite: 19/19 passed on Linux (17 existing + 2 regression tests). Restored imports that previously failed during real MP4 export. Owner terminal confirms 19/19 passed on the M1 in 48.976s.
- 🔄 [3] Real preview CLI: JSON/text entry now synthesizes approved voice, renders original Blender frames, resumes verified per-shot checkpoints, burns captions, verifies MP4. Linux smoke: 2.00s, four 90×160 frames at 2fps, 5.48s wall time; not the 60s Mac benchmark. Part 1 timing expands to 63s to avoid truncating words. Full motion render remains pending.
- 🔄 [4] Audio and time: normalized full 63.0s Part 1 audio-only AAC measures -14.81 LUFS; smoke MP4 -14.72 LUFS. M1 full-preview elapsed time and final full MP4 LUFS not measured. Target <20 minutes, -16 to -13 LUFS.
- ✅ [5] render_all.sh defaults to native 1080×1920 at 30fps; shell syntax validated. Actual final native render not run.
- ✅ [6] Part 2 shot index 9 [00:00]: rendered genuine 270×480 still at 12fps timeline, frame 23, 16 samples. Visually verified readable digits, slot and two wishes after camera reframe. Grain remains because headless denoising is unavailable.
- ⚠️ [7] Owner's exact new script text not supplied in this request. The text path was tested with a deliberately short test-only script, not an approved episode. Arbitrary locations still use square staging, no general-purpose environment claim.
- 🔄 [8] Verified fixes committed and pushed individually; remaining Mac benchmark, full render and owner script require follow-up.

- Mac preview attempt stopped at SSL certificate verification while downloading the model; no full render timing. Added a verified TLS CA bundle, Python 3.10 streaming hash and temporary download cleanup. New 20/20 Linux tests pass (including mocked TLS/download and corruption rejection), both genuine cached models verified; owner must rerun to confirm the actual Mac network download.
