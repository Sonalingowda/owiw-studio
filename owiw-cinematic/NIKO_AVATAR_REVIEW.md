# Niko visual review — block-v2

This is an original, reusable OWIW block-style avatar (owner approved 2026-12-30), not an external game model or independent concept image. `avatar_niko.py` builds the same geometry used in engine shots. The approved block-v2 is the default on the isolated niko-avatar-review branch. This initial approval concerned Niko only; subsequent candidate changes are documented below. The narrator and episode scripts remain untouched. Owner clarified after the first motion review: each leg must be one solid block, moving only as a whole at the hip. This also sets the design direction for future supporting characters.

## Reproduce the actual model and three stills

From `owiw-cinematic/`:

```sh
"$OWIW_BLENDER" -b -t 4 --python-exit-code 1 -P review_niko_avatar.py -- /tmp/niko-review
```

This produces the Blender scene, front, three-quarter and action poses. It uses the same `show.make_actor` and `show.pose` functions as the renderer. The scene contains a two-second keyed walking action plus a separate portrait pose at frame 49. On systems lacking OpenImageDenoise, set `OWIW_DENOISE=0` for this review only.

The reviewed branch defaults to `block-v2`. Cache fingerprints include both the selected avatar and avatar source. To return to the original set `OWIW_NIKO_AVATAR=legacy`. The branch has not been merged into the production engine.

## Verification
- Python syntax checks passed.
- Actual Blender 4.3.2 render: three views and serialized .blend.
- Existing real Blender motion scene assertions passed with the candidate: rigid leg ground contact/swing, bell-rope hand connection, both hands fading.
- Cache-key test: changing candidate setting changes key.
- Default selection and explicit legacy fallback passed in Blender.
- Motion smoke test: 48 unique Blender frames, 270×480, 24 fps, 2.0 seconds. Root traveled 1.5 m, facial expression changed from happy to surprised; sampled frames visually inspected. No audio or episode export. Full cinematic motion quality and Apple Silicon performance remain unverified. The existing shot engine and voice pipeline were not rewritten.

## Rigid leg revision
- One continuous trouser mesh per side, shoe and details parented directly to each hip; no knee/ankle objects.
- New rigid swinging gait, with support height and whole-leg lift. Sitting and falling use hip-only poses; kneel is a stylized bow. Explicitly selected legacy Niko retains old animation; the other cast now use hip-only legs.
- All Niko action poses checked in Blender; actual run scene passes support/clearance, rope grip and fade. Four analytic gait tests pass.
- Reproduce using `review_niko_motion.py`. It exports a low-resolution motion check and reusable Blender scene. Not a complete episode quality check.

Next: owner reviews revised motion, then design supporting cast and town. Do not merge or start full story production until integration is verified.

## 2026-12-31 — Town and supporting cast candidate

- All named supporting actors plus girl and resident use continuous legs; clothes and character identity preserved, hairstyles made into sculpted block-shaped meshes. `avatar_niko.py` remains byte-identical to the approved commit.
- Seven actor variants × 31 actions and 25 walking poses per variant passed Blender checks; ground clearance tolerance 0.026 m. Four analytic gait checks and one renderer cache invalidation check passed.
- Shared square uses procedural physically lit texture/roughness/bump for stone, wet cobbles, wood and slate, deeper shop facades and benches; fixed layout. Night sky no longer includes toy-like cloud balls or the balloon prop. Still a stylized environment, not photorealism.
- Actual renderer review scene is `stories/town_texture_review.json`. It is a test fixture, not a new episode. Save a timing file with `[2,2]` and render with:

```sh
OWIW_NIKO_AVATAR=block-v2 OWIW_FPS=30 OWIW_W=1080 OWIW_H=1920 OWIW_SAMPLES=128 "$OWIW_BLENDER" -b -t 4 --python-exit-code 1 -P show.py -- stories/town_texture_review.json timing.json /tmp/owiw-town-review --stills
```
Set `OWIW_DENOISE=0` only if the Blender build lacks OpenImageDenoise. The preview settings use an explicit 128-sample override; no change to production export defaults or claimed performance. Actual 360×640 establishing and shop-facing stills rendered. Native 1080×1920 establishing still rendered at 128 samples in 10m16.62s, frame 27. No upscaling, image synthesis or post-editing. Denoising off on this build; some grain remains, with geometric mountain silhouettes. Shop angle crops shoes and proposed correction did not pass framing check; further art/framing revisions pending. This branch is not merged.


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
