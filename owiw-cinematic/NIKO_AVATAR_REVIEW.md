# Niko visual review — block-v2

This is an original, reusable OWIW block-style avatar (owner approved 2026-12-30), not an external game model or independent concept image. `avatar_niko.py` builds the same geometry used in engine shots. The approved block-v2 is the default on the isolated niko-avatar-review branch. No town, voice, other cast, or script changes. Owner clarified after the first motion review: each leg must be one solid block, moving only as a whole at the hip. This also sets the design direction for future supporting characters.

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
- New rigid swinging gait, with support height and whole-leg lift. Sitting and falling use hip-only poses; kneel is a stylized bow. Legacy characters retain their old animation.
- All Niko action poses checked in Blender; actual run scene passes support/clearance, rope grip and fade. Four analytic gait tests pass.
- Reproduce using `review_niko_motion.py`. It exports a low-resolution motion check and reusable Blender scene. Not a complete episode quality check.

Next: owner reviews revised motion, then design supporting cast and town. Do not merge or start full story production until integration is verified.
