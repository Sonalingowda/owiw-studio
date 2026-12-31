# Handoff
**Do not copy this folder over `owiw-free/` in GitHub.** The repo has moved on (commit 4ba981c, newyear.py and more).
Add it as a new folder (e.g. `owiw-cinematic/`) and merge deliberately. Historical Claude snapshot; the continuation now lives on cinematic-engine.

## Run
    pip install -r requirements.txt            # Python 3.13, FFmpeg
    python hero.py work/hero                   # reference shot 1 (resumable)
    python story.py                            # regenerate story JSON
    python build.py stories/erases_part1.json --stills
    python board.py 1,2,3,4                    # look panels into reports/
On Apple Silicon set OWIW_GPU=1 (untested). Make the final MP4 of hero.py frames:
grade each with `python grade.py in.png out.png`, then
`ffmpeg -framerate 12 -i %04d.png -vf scale=1080:1920,fps=30 -c:v libx264 -pix_fmt yuv420p shot.mp4`

## Decisions
Characters and town are built in code, so they are identical across shots. Cycles, animation on twos (12 fps).
Narrator voice settings live in build.py (VOICE, PITCH): do not change. make.py supplies helpers to build.py.
episode.py, sets.py, show.py's older sets and patch*.py are earlier work.

## Known issues
- hero.py (shot 1) uses a narrower street than world.py, though tower and shops are the same builders.
- One shot in motion: `OWIW_SHOTS=3 python show.py stories/erases_part1.json work/erases_part1/timing.json out_dir`
- Crowd instances are static; only foreground actors move.
- Part 1 shots 0,2,4,6,8,13 and all of part 2 are unchecked since the street change. compare.py builds the reference-vs-render sheet (needs the reference image path).

## Next
Finish checklist 7 and 9, then 12 to 14 in order, one low-resolution still per shot before any full render.

## Continuation (ChatGPT, standalone cinematic-engine branch)
Original ZIP files are under owiw-cinematic/; older main engine remains untouched. Keep studio-ui separate.
New changes: optional OWIW_DENOISE=0 for Blender builds without OIDN (QA only; grain remains), default 30 actual render frames per second (OWIW_FPS=12 for cheaper motion QA), Blender executable support with --python-exit-code, source/timing/settings fingerprint and PNG end marker/size validation, pinned Kokoro model checksums. render_all.sh exports both parts and concatenates them only when both genuinely succeed. The voice stays am_puck / pitch ratio 1.10, no fallback. Visual changes in show.py are experimental until checked.

Tested: Blender 4.3.2 initial low-res stills, Python compileall, shell syntax, 2 checkpoint tests. No full movie, no Mac benchmark, no UI integration. See CHECKLIST.md for verified tasks. Source scripts do not embed model weights or private audio files. Python 3.12 worked for dependencies locally; Blender bundled Python used for rendering, and the original requirements pin is preserved for Python 3.13. Use OWIW_BLENDER=/Applications/Blender.app/Contents/MacOS/Blender on Mac if not on PATH. If local model files exist, set OWIW_MODEL_DIR. Models download from the exact release in make.py. For production use denoising, test 540x960 or higher on Mac; 1080x1920 export currently upscales unless actual render resolution is set that high. Native 30fps is significantly more expensive than Claude's earlier 12fps animation; lower OWIW_FPS for quick QA, not as a quality claim. Narration captions remain approximate (weighted text), not forced alignment.

For the standalone Blender executable path, install just `pip install -r requirements-host.txt` in a Python 3.12+ virtual environment (no bpy wheel needed); otherwise use the original requirements.txt for bpy-in-Python. On Mac set OWIW_BLENDER to the app executable.

Audio progress: Part 1 narration exported and ffprobe verified at 62.8 s. Part 2 exported and verified at 65.667 s. Both match their shot timelines (14 and 13 shots). The initial mix peaked at full scale; latest build scales the combined mix to about 0.95 without hard clipping (both PCM mixes verified). New audio cache stores exact text, model digests, pitch and speed keys; bounded CPU ONNX threads, per-shot log and metadata. No model files or temporary audio are committed. Test for paper release: `blender -b --python-exit-code 1 --python tests/scene_smoke.py` (passed). New camera reframing and targeted Part 2 stills were rendered and inspected; full motion and final polish remain pending. `--visual-stills` explicitly performs script-timed visual QA, not a final export. 
Part 2's revised normalized mix was verified at peak 0.949982. Both approved scripts' narration strings are byte-for-byte equivalent to Claude's JSON narration; the persistent cast/world builders are unchanged. Part 1 verified at peak 0.950012; both regenerated with speech cache and narration metadata.

Latest QA: targeted part 2 shots 4,5 (both variants),7,8,9,10,12 rendered. Collision flash shrunk so the two wishes remain visible; statue and final text reframed. Part 1 shots 5,7,11 revised and re-rendered. Still reviews remain visibly noisy (low samples, disabled denoise), and there is no completed video. Eevee Next returned EGL_BAD_MATCH in this headless environment and was stopped; verify actual M1/Metal instead.
The 2027 text now uses a compositor overlay rather than occluded world geometry; the statue silhouette still requires stronger staging. Bell grip and hand fade passed scene checks but need moving-shot review.

## Ground-contact motion and export milestone
motion.py solves two-link legs and plants the stance foot relative to distance traveled; show.py preserves approved mesh geometry and attaches ankle pivots for walking/running actors. A camera follows the actor root in Part 1 shot 9. Blender tests: tests/motion_scene.py covers ankle clearance, the rope attached to hand, and continuous hand opacity. Run `PYTHONPATH=.deps python -m unittest discover -s tests -p "test_*.py"` in the existing QA environment, or without PYTHONPATH in the installed venv. Export now streams composition directly through FFmpeg and validates using ffprobe before atomic replacement. For actual-frame QA use show.py with --preview-frames and export_video.py --help. The preview limit is not a production-complete result. No full episode export or M1 performance test yet.

Actual running preview exported: shot 9, 24 real frames, 12fps, 216×384, 2 seconds, audio and video duration both verified by ffprobe. Grain is visible, and this is deliberately only a motion check, not publication quality.

## Real local engine API
Run `python engine_api.py` in the installed environment with the verified voice models and Blender/FFmpeg installed. The v1 adapter is loopback only, independent of studio-ui. It accepts only the exact approved scene program via canonical narration text; no generic prompt compiler. Each job stores an immutable story copy and log under work/jobs, uses one rendering worker, and resumes valid checkpoints. Ctrl+C stops the current subprocess group and marks the job failed/resumable. Start the UI gateway separately on 8767 (studio-ui branch); the UI now loads the approved episode from capabilities. Actual duration can exceed the target. Neither branch has been merged or deployed.
Verified with ten Python tests and `PYTHONPATH=.deps python tests/live_smoke.py`; with `OWIW_UI_DIR=../ui-work/studio-ui` the same test goes through the real UI HTTP gateway. The smoke uses short test-only scene programs, real Blender/Kokoro and combined FFmpeg MP4, not the actual two-minute episode. No browser or M1 test.
Final shot camera and crowd blocking reworked; a 270×480 still with 32 samples shows Niko next to the statue rather than hiding either figure. No character geometry or narration wording changed. CPU renderer remains noisy without OIDN.

## Text workflow

Write one shot per paragraph. Put narration on `NIKO:` lines or leave it untagged. Add a direction as:

    [walk] niko, ziggy | town square | wide

Actions: `walk`, `run`, `talk`, `sit`, `stand`, `hug`, `laugh`, `cry`, `point`, `wave`, `look`, `hold`, `write`, `cheer`, `fall`, `shrug`, `nod`, `lean`, `kneel`, `read`, `eat`, `drink`, `phone`.

Locations: `town square`, `residential street`, `school`, `supermarket`, `forest`, `lab`, `carnival`, `clinic`, `bakery`, `lake ferry`, `bus stop`, `shop`, `house`.

Run `python3 script/check.py my_story.txt` first. Then `python3 make.py my_story.txt --preview` for 270x480 previews or `python3 make.py my_story.txt --final` for 1080x1920/30fps. Use `--force` to ignore a shot checkpoint. Cache keys include the shot JSON, render environment and source modules used by the renderer; editing one shot leaves other shot keys unchanged. Per-shot timing is written to `work/<slug>/shots/<shot_id>/timing.json` and the summary report to `reports/<slug>_report.md`.

The new compiler preserves the locked `am_puck`/1.10 narrator settings in the report contract, but this checkout cannot publish a measured narrated MP4 until Blender, Kokoro ONNX, and the host audio dependencies are installed. No preview/final timing or LUFS number is claimed here.

## Candidate cast and town review (2026-12-31)
The isolated review branch has knee-free supporting cast and persistent square material/lighting upgrades. Niko's approved avatar source and narrator are unmodified. See NIKO_AVATAR_REVIEW.md for actual renderer commands and CHECKLIST.md for completed tests. Do not treat the still-only review or incomplete MP4 assembly as an integrated production-ready video generator. Next: assess high-resolution frames, refine interior art, verify moving shots, production denoising and M1, restore full assembly on the chosen engine branch and verify UI integration.

Native review still: 1080×1920, 128 Cycles samples, 10m16.62s cloud CPU; native PNG verified, not an episode. Remaining issues: OIDN unavailable here, residual grain, simplistic mountains, shop-facing angle crops shoes, no final motion or M1 validation. Keep final sample override explicit until production configuration and performance are validated.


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


## 31 Dec 2026 — locked golden-ticket New Year episode
New default: **The Town That Chooses Who Enters 2027**. Exact spoken dialogue stored in two JSONs; prior story retained. See `owiw-cinematic/TICKET_EPISODE.md` for 4/7 verified tasks (57%), actual still review, 35 passing unit tests, all 29 scene builds and the full-render/audio blockers. No finished MP4 claimed.


### Golden-ticket visual and storage follow-up
39 host tests pass. Original dialogue matches the locked commit. Wider native mansion view, verified hand-to-hand key transfer, slatted street bench, lower-third estimated caption phrases, and bounded per-shot encoding with verified cleanup implemented. Full narrated MP4 and final motion QA remain pending. See `owiw-cinematic/TICKET_EPISODE.md`.
