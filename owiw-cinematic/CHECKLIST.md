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
- ✅ Completed — Seven supporting/resident variants now use one-piece hip-only legs; Blender tested all 31 actions per variant and 25 walking poses for valid support contact. Original Niko geometry unchanged.
- 🔄 In Progress — Procedural cobblestone, stone, wood and stucco materials, shop facade geometry, benches, dusk lighting and crowd blocking implemented in persistent square. Real 360×640 establishing and shop-facing draft stills rendered. Native 1080×1920, 128-sample Cycles establishing still completed in 10m 16.62s on cloud CPU. Shop view crops shoes; automated framing check did not pass. Noise remains without OIDN; mountains overly geometric. Interiors and final art approval pending.
- 🔄 In Progress — Single-piece supporting-cast motions tested; Niko ground contact, bell attachment, hand fade and all 31 action regression checks passed. Full multi-shot motion review and denoiser verification pending.
- ⬜ Pending — Verify narration preset, captions, and real MP4 export with revised assets; check full suite and local M1 performance.
- ✅ Completed — Integrated candidate engine and UI on isolated review branch; real new single-script and approved two-part API smoke passed, including MP4 retrieval. Main/Claude branch is unchanged.
- ⬜ Pending — Generate and inspect a full episode before delivery.

Review milestone: 7/11 tasks (64%); the total expanded to cover the remaining production work. Not a whole-project completion percentage.

2026-12-30: Requested full visual fixes. Rendering workspace failed to connect after waiting; GitHub confirmed the last tested revision is intact. No untested engine or asset changes made. Resume the blocked tasks when Blender execution is available.

2026-12-31: Native establishing still verified as a valid 1080×1920 PNG, directly output by show.py (frame 27 of a two-second test). No upscaling or image synthesis. SHA-256 5df23b7080bb740c09b0bae3f0c191f0f65c67f47f37e6c4b34a9dbaba85a293. Actual 10m16.62s render time is a cloud CPU result, not an M1 estimate. Still-only verification; complete episode not rendered.


## 2026-12-31 — New Year town aerial review
- Verified 140 existing house positions are identical between day and night; 1,064 instanced street bulbs, connected streets and seven animated firework groups; festival scene integration and Python syntax checks passed.
- Rendered an actual native 1440×900 Cycles still at frame 46, 48 samples, no denoiser, with the isolated block-v2 Niko avatar unchanged. Wide framing is for town inspection, not episode export.
- Remaining: detailed outskirts, interiors, street-level visual reviews and full motion/episode validation. Town milestone is not marked complete; overall checklist remains 6/11.


## 2026-12-31 — New Year street-level review
- Verified actual 720×1280 native portrait Cycles frame 46 from new_year_street_review.json; 48 samples, 58.10 seconds render time, PNG verified and visually inspected. Niko block-v2 geometry untouched. Same persistent town used from a lower camera, foreground Niko and 15 supporting residents.
- Denoiser unavailable in this Blender build; 24-sample denoise attempt failed, rerender succeeded without denoising. Residual grain and simplistic mountain silhouettes remain. This is an inspection still, not a motion or final episode test. Overall milestone remains 6/11.


## 2026-12-31 — New Year street motion review
- Reusable tracking-shot fixture and silent QA encoder: `stories/new_year_motion_review.json`, `review_festival_motion.py`. Niko remains unchanged; 4 moving characters, independent crowd reactions and fireworks.
- Blender integration test `tests/festival_motion_scene.py` passed on all 48 timeline frames: rigid hip-only legs, floor support, four walking paths, minimum actor-root separation 1.63 m, minimum Niko framing margin 3.7%, exact tracking offset and eased camera translation.
- Actual 48 unique Blender-rendered 270×480 PNGs at 24 fps; FFmpeg encoded and ffprobe decoded 48 frames, 2.000 s, silent, native size, no frame interpolation. Low 6-sample Cycles quality; FFmpeg spatial nlmeans for review only, visible residual grain. Three sampled decoded frames inspected. No narrator settings altered, no full episode or final resolution validated. Overall checklist remains 6/11.
- Reproduce from `owiw-cinematic/`: set `OWIW_FPS=24 OWIW_W=270 OWIW_H=480 OWIW_SAMPLES=6 OWIW_DENOISE=0 OWIW_NIKO_AVATAR=block-v2`; pass `[2]` JSON duration file to `show.py` with the fixture and frame directory, then `python review_festival_motion.py <frame-directory> <preview.mp4>`. Run the scene test with Blender background mode and `OWIW_FPS=24`.


## 2026-12-31 — Cinematic terrain and continuity review
- Verified real Blender Cycles frame: 720×1280, frame 46, 96 samples, 2m40.11s on cloud CPU; opt-in subtle compositor glow, no OIDN available on this build. Not an image-generation asset. No full-resolution performance claim for M1.
- Replaced simple cone mountains with deterministic irregular terrain mesh and rock/snow material zones; softened daylight lighting. Preserved town placement and character/voice presets.
- Optional world_start offset maintains world and actor time across cuts; two-shot review fixture demonstrates shared timeline. Verified coincident poses and firework positions at the cut instant, not yet rendered as a complete two-shot video.
- Landscape and festival scene regressions passed (140 houses, 1,064 bulbs, seven firework groups); two cache tests passed. Glow included in cache/signature. Approved narrator settings preserved.
- Remaining: render and watch the actual two-shot sequence, full episode, verify end-to-end audio and Mac performance. Overall review completion unchanged (6/11).


## 2026-12-31 — Local studio integration
- Verified two-shot review: 96 distinct Blender PNGs, 270×480, 24fps, four seconds, encoded MP4 decoded with exact count. Cut boundary and four decoded frames inspected; residual grain, no audio in this motion review. New review encoder rejects missing or duplicate frames (3 unit tests).
- Restored full native-resolution make.py pipeline from cinematic-engine, secure pinned model downloads, and integrated loudness check. Preserved approved am_puck / 1.10 and existing pacing. Fixed compiled text mood and travel/actor blocking. Actual new text smoke: 19 rendered frames, 90×160 at 12fps, 1.583s, original narration with estimated captions, encoded -14.79 LUFS, 16.40s on cloud CPU. Native final default 1080×1920/30fps/128 samples.
- Integrated existing scene compiler and studio-ui gateway into the isolated review branch; supported Narration/Visual scripts, single and two parts, true progress, recovery, downloads. Restored footprint geometry; corrected foot contact for rigid hip-only legs; all five example scenes built successfully in Blender. Not a generic prompt engine: unsupported directions are rejected, not fabricated. No paid API.
- 30 engine unit tests, 9 gateway tests, 6 JS model tests passed. Real abbreviated two-part API smoke plus separate new single-script API smoke completed with Blender, Kokoro, FFmpeg and MP4 byte-range retrieval. Landscape regression passed after integration. These are QA, not final episode exports. UI still requires browser/Mac playback verification.
- Added same-checkout launch_studio.sh and LOCAL_STUDIO.md. Default launcher preview 270×480/24fps; --final native 1080×1920/30fps. Models are not committed. Current frame caches remain for recovery; storage/performance on M1 still unverified. Full episode visual QA, denoising and render time remain pending.
- Review milestone: 7/11 tasks verified (64% rounded); isolated integration complete, no main/Claude branch merge. Not whole-project completion.


## 2026-12-31 — Storage and Mac compatibility
- Added 5 GiB minimum free-space guard in CLI/API and before each Blender frame. Low-space unit test confirms existing checkpoints are preserved; invalid threshold test passed. 32 engine tests passed.
- Launcher defaults to removing only generated source frames after a verified part export, retaining incomplete checkpoints and finished MP4s. Resume verifies and skips already-completed outputs. Part-level cleanup, not per-shot release; full live cleanup/recovery not verified. The live smoke's first attempt correctly hit the 5 GiB guard on a 4.9 GiB temporary filesystem; subsequent run was blocked by environment safety review of dependency telemetry. No production test claimed.
- Removed API's Python 3.11-only hashlib.file_digest call in favor of the existing streaming SHA-256 helper, compatible with Python 3.10. Reordered actual narration/animation stages.
- Generated both approved episode audio mixes with preserved am_puck / 1.10: 62.60s and 64.56s; measured -14.8 and -14.6 LUFS (FFmpeg ebur128). Not a full video render. Mac performance remains unverified.

- Privacy follow-up: explicitly request ONNX Runtime's telemetry opt-out before a voice session and during preflight/launcher startup. Mock-based assertion and Python/shell syntax checks passed. Runtime network behavior and live cleanup still need verification; no additional live inference attempted after the safety block.
