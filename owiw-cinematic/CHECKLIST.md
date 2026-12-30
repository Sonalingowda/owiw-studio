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


## Experimental character review branch
- ✅ Candidate mesh shell changes and cast-review still rendered in Blender 4.3.2.
- ✅ Run clearance, rope grip and hand fade integration tests pass.
- ⬜ Owner visual approval, close likeness to original reference, and extreme-pose deformation checks.
- ⬜ Full production render / Mac benchmark; do not merge before review.
