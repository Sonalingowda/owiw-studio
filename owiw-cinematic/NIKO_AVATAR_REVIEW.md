# Niko visual review — block-v2

This is an original, reusable OWIW block-style avatar candidate, not an external game model or independent concept image. `avatar_niko.py` builds the same geometry used in engine shots. The existing Niko remains the default until the owner approves the new look. No town, voice, other cast, or script changes.

## Reproduce the actual model and three stills

From `owiw-cinematic/`:

```sh
"$OWIW_BLENDER" -b -t 4 --python-exit-code 1 -P review_niko_avatar.py -- /tmp/niko-review
```

This produces the Blender scene, front, three-quarter and action poses. It uses the same `show.make_actor` and `show.pose` functions as the renderer. The scene contains a two-second keyed walking action plus a separate portrait pose at frame 49. On systems lacking OpenImageDenoise, set `OWIW_DENOISE=0` for this review only.

To opt into the candidate in the existing engine, set `OWIW_NIKO_AVATAR=block-v2`. Cache fingerprints include both the selected avatar and avatar source. Unset it to return to the original. Not merged or enabled by default.

## Verification
- Python syntax checks passed.
- Actual Blender 4.3.2 render: three views and serialized .blend.
- Existing real Blender motion scene assertions passed with the candidate: planted-ankle clearance/swing, bell-rope hand connection, both hands fading.
- Cache-key test: changing candidate setting changes key.
- Not tested: complete episode export, visual assessment of full-speed animation or Apple Silicon performance. The existing shot engine and voice pipeline were not rewritten.

Next: approve the visual direction, evaluate a short purposeful movement clip, then rebuild supporting cast and town. Do not render a full story before visual approval.
