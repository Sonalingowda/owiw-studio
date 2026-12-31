# OWIW checklist: "The Town That Erases Its Past" (target: the 3 reference images)
Completion: 9 of 14 done (64%).

| # | Task | Status | Test / files / remaining |
|---|------|--------|--------------------------|
|1|Reusable block characters (locked cast + residents)|✅|Lineup and expression sheet rendered. cast.py. No facial rig beyond brows/eyes/mouth.|
|2|Story data for both parts, narration timing|✅|`build.py --audio-only`: 63.0s and 65.8s. story.py. Longer than 60s; trim lines or speed.|
|3|Persistent town, sound bed, one-word captions|✅|One still per shot rendered at 270x480 (town look has changed since). world.py, bright.py, build.py. Audio not listened to.|
|4|Reference shot 1: festival street walk|✅|3s clip rendered. hero.py, grade.py. Flatter and simpler than the reference (stone detail, fabric, faces, crowd variety).|
|5|One shared festival street, shops and tower for all shots|✅|Stills of part 1 shots 1,3,5,7,9,12 rendered. world.py imports hero.py builders. hero.py's own camera shot keeps its narrower street.|
|6|Umbrella shot (reference panel 2)|✅|6s clip rendered: torn and new umbrella dissolve into sparks. show.py. No glasses on the old man, no glass-like umbrella material.|
|7|Fall and bell (panel 3)|🔄|Still rendered with bell, post and rope. He does not visibly grip the rope; laughing onlookers not framed.|
|8|Wish slot with brass gears (panel 4)|✅|Still rendered; gears rotate (motion not rendered yet). show.py `gears`. Orange cast, simpler metalwork than reference.|
|9|Red clock window, fading hand (panel 5)|🔄|Window, ghost town and red tint rendered. Ghost town is line art; fading hand barely reads.|
|10|Wave with volume and spray (panel 6)|✅|4s clip rendered: displaced water, foam crest, moving spray. world.py `water`. Less towering than the reference; dam not visible behind it.|
|11|Dam, workers, crack (part 2 panel 2)|✅|Still of the running crew rendered: crack, helmets, vests, scaffold. No motion render; repair close-up unchecked after the last camera change.|
|12|Alternate timeline window, girl's wish (panels 3, 4)|⬜||
|13|Statue, unveiling, 2027 (panels 5, 6)|⬜|Basic version exists.|
|14|Full renders, combined 2-minute video, 30 fps export|⬜|Depends on 5-13.|

Historical Claude push: ⚠️ Blocked (403). ChatGPT continuation is on cinematic-engine.

## Script-in/video-out compiler (2026-12-30)

| Item | Status | Evidence |
|---|---|---|
| Plain-text script parser | ✅ | `script/parser.py`; blank lines split shots, `NIKO:` and untagged lines are narration, bracketed directions compile to scene JSON. |
| Validation | ✅ | `python3 script/check.py file.txt`; unknown actions/characters/locations, and missing or overlong narration fail non-zero. Story-specific ages, relationship and genre terms are not technical errors. |
| Common action library | ✅ | `show.py:pose`; 23 public actions have keyed pose branches and `tests/test_action_library.py`. |
| Per-shot cache | ✅ | `script/cache.py`; checkpoints live under `work/<slug>/shots/<shot_id>/` and retain prior frames. |
| One-command entry point | 🔄 | `python3 make.py script.txt --preview` / `--final`; Blender and Kokoro export integration remains environment-dependent. |

This checkout currently lacks Blender and the Python `soundfile` dependency, so no CPU timing or narrated MP4 claim is made from this environment.

## ChatGPT continuation audit (separate from Claude's inherited 9/14)
Completion: 9/10 (90%) — do not combine with the historical percentage above.
- ✅ Recover and inspect original ZIP, preserve character sources and locked story.
- ✅ Restore exact Kokoro release weights and voice recipe; checksum both model files. No alternate voice.
- ✅ Render Blender 4.3.2 visual QA with optional denoiser off: part 1 shots 5,10,11 and part 2 shot 4, before latest visual changes (180×320 stills, not final).
- ✅ Source-aware cache and PNG checkpoint validation: 2 Python tests passed.
- ✅ Syntax check for all source modules and render_all.sh.
- ✅ Both full narration mixes generated with the original recipe. Verified duration, sample rate, shot count, non-silence, finite waveform samples and peaks ~0.95 after normalization.
- ✅ Rope attachment and gradual hand fade implemented; Blender scene tests verified cord attachment and both hand meshes reaching zero opacity. Moving-shot visual approval remains pending.
- ✅ Targeted Part 2 still QA: all seven selected shots and split variant rendered and reviewed, including revised collision/statue/finale framing. Artistic motion and final quality approval remain pending under the full motion task.
- 🔄 Full shot motion QA, artistic improvements and complete narrated MP4 exports (30 actual frames/sec). Added distance-driven walking/running IK and character-tracking camera; motion tests passed. Verified a 2.000-second, 216×384 motion QA MP4 with 24 actual Blender-rendered frames at 12fps and original narration audio; full movie and final grading remain pending.
- ✅ Real local API wired to independent UI gateway; abbreviated two-part live smoke rendered actual Blender frames with Kokoro, exported both parts and combined MP4, and verified byte-range retrieval via the gateway. Production browser/Safari and full episode remain pending; arbitrary scripts still unsupported.

### Latest verified results
- Part 1 narration+sound mix: 62.800 seconds, PCM mono 24 kHz (ffprobe). Part 2 narration+sound mix: 65.667 seconds, PCM mono 24 kHz (ffprobe).
- Voice smoke: exact am_puck / 1.10 recipe, 3 seconds, output non-silent; bounded CPU threads.
- Revised bell and fading-hand stills rendered successfully; visual inspection still shows weak grip and hand framing. Bell reframe rendered; it still crops Niko too tightly. Hand reframe remains under review.
- Split timeline renders both dry/flooded variants. Scene smoke test verified the girl's held paper goes invisible after release; full motion/render and slot alignment remain unverified.
- Added a pencil, write-to-slot movement, free wish paper and shot audio cache. No change to narration wording or locked character source.
- Verified: both scripts' narration strings and all of cast.py, hero.py, world.py, bright.py exactly match the uploaded ZIP. No new protagonist, world or voice substituted.
- Part 2 cached re-render after no-clipping normalization: peak 0.949982 (PCM), verified. Part 1 also verified after normalization: peak 0.950012.

- Eevee Next headless test failed EGL initialization; no faster backend claim. CPU Cycles QA is grainy with denoising off; production requires a denoiser-capable Blender or verified M1 graphics.
- Remaining artistic defects: final statue staging needs a stronger silhouette and fuller framing. 2027 moved to composited text, not fireworks physically forming digits. Low-resolution Cycles stills remain visibly grainy. Do not treat QA as production approval.

### Current animation/export milestone
- Three analytic gait tests, two checkpoint tests and two streaming-export tests passed (7 total). Blender scene tests separately passed ground clearance, bell cord attachment and both hands fading to zero.
- Streaming compositing sends actual PNG frames to FFmpeg, verifies audio/video streams, dimensions, native frame rate, frame count and timing, and atomically publishes only validated exports. Missing or corrupt frames fail; partial clips must be explicitly labeled previews.
- Camera-only story changes preserve the exact approved narration. No cast/hero/world source changes. Tracking camera follows Niko’s actual root trajectory; final statue composition still needs work.

### Local API milestone
- Real v1 job adapter: loopback only, persistent job IDs and request deduplication, exclusive worker, checkpoint-aware resume and clean retry. Status reports actual line/frame counts and only reports ready files after export verification.
- Engine capability is explicitly approved-episode-only; accepts the exact canonical narration with locked presets, 60-second target (actual duration follows speech). No arbitrary prompt compiler.
- 10 Python tests pass. Live smoke: two 2-second test-only scene programs, genuinely rendered by Blender at 2fps and 144×256, approved Kokoro voice and real FFmpeg assembly. Both direct API and independent UI HTTP gateway passed end-to-end including 206 range. These fixtures are not the final episode.
- Recovery state and checkpoint retention/clean retry covered by state-only tests; full interrupted render/restart exercise and Safari playback still pending.
- Final shot reblocked: Niko and the bronze statue both visible from head to feet; supporting residents moved behind them. Actual 270×480, 32-sample still reviewed. Grain and final animated review remain pending.


## Niko block-v2 visual review (isolated candidate branch)
- ✅ Completed — Original reusable geometry with existing engine pivot/expression contract; three actual renders generated.
- ✅ Completed — Blender motion assertions for rigid leg ground contact, swing clearance, bell grip, hand fade passed.
- ✅ Completed — Avatar choice and source included in shot cache key; distinct keys verified.
- ✅ Completed — Owner approved Niko V2 on 2026-12-30; candidate is default on review branch, legacy fallback tested.
- ✅ Completed — Technical motion smoke test exported: 48 unique frames, 24 fps, 270×480, 2 seconds. All 31 Niko action poses use rigid legs (owner requested no knee bending); analytic gait tests pass. Updated clip pending owner motion approval.
- ⬜ Pending — Supporting cast redesign and coherent town redesign after approval.

Candidate milestone: 5/6 tasks (83%); not a whole-project or episode completion percentage.

## Locked golden-ticket New Year episode — 31 Dec 2026
See [TICKET_EPISODE.md](TICKET_EPISODE.md) for the 7-task checklist, tests, render command, and explicit remaining blockers. 4/7 completed (57%); no finished episode claimed. Approved script preserved; prior Erases Its Past scripts retained.

### Golden-ticket follow-up
- ✅ Verified original dialogue hashes against the locked commit.
- ✅ Verified animated key handover contact in Blender, including rigid legs.
- ✅ Verified storage-bounded segmented encoder on synthetic multi-shot fixtures; complete episode still pending.
- ✅ Verified short lower-third caption grouping/timing logic; speech alignment remains estimated.
- ✅ Rendered revised mansion geometry at native 1080×1920 (48 samples). Visual preview only.
- ⚠️ Approved voice runtime and full episode export remain blocked; no substitute audio.

- ✅ Production launcher now explicitly selects Cycles and denoising and clears inherited fast-CPU settings. `test_ticket_launcher.py` passed with deliberately conflicting environment values; this verifies launcher configuration, not a full render.

- ✅ Opening-only narrated review: recovered one exact existing speech-cache line matching locked script, am_puck, pitch 1.10 and model fingerprint; 9.52375s speech. Rendered 117 distinct native 270×480 frames at 12 fps; 9.75s H.264/AAC MP4 decoded without errors, measured −14.68 LUFS and −1.02 dBTP. Caption timing is estimated, low-sample grain remains. No new speech service calls, no full episode claim. The other 27 nonempty narration lines remain unavailable here. Full host suite after launcher fix: 40 tests passed. Full-episode checklist remains 4/7, not a render percentage. No generated media committed.

- ✅ Added an explicit portable narration checkpoint (`generate_ticket_audio.sh` on the user's Mac; `OWIW_NARRATION_ROOT=/absolute/path/to/work bash render_ticket_episode.sh` to reuse). Validates story digest, declared voice recipe and model fingerprints, WAV integrity, sample rate, timing and shot count before rendering. New bundles include metadata and no network synthesis is called during imports. Fixtures tested; 46 host tests passed. This does not prove the authenticity of a supplied WAV, generate missing speech in this environment, or complete the episode. No generated media committed.

- ✅ Rendered locked Part 1 shots 2–3 as a visual-only continuation at provisional scripted durations (4s and 5s): 108 distinct native 270×480 Blender frames, 12 fps, nine-second H.264 MP4, decoded without errors; post-denoised for review. Checked ticket text and expression in sampled frames. No narration, final-quality render or timing-alignment claim. Together with the earlier narrated opening, three of 29 shots have full-length motion review; full episode checklist is still 4/7. No generated media committed.
