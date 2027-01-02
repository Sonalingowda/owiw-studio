# Town Story Engine integration

OWIW vendors the selected upstream project at `vendor/town-story-engine/`.

- Upstream: https://github.com/CocajolaOffical/town-story-engine
- Imported commit: `709befbdfc002d8065014fffa1e86fe174f5b930`
- License: upstream MIT (`vendor/town-story-engine/LICENSE`)
- Additional bundled-asset notices: `vendor/town-story-engine/assets/sfx/LICENSES.md` and `vendor/town-story-engine/assets/textures/LICENSES.md`

## Verified Mac demo

The upstream demo was staged from `examples/demo/` and rendered in a fresh ignored clip directory with one Blender process at a time:

```sh
cd vendor/town-story-engine
python make_video.py check demo
python bounce/tools/story_render.py bounce/clips/<name> --res 540x960 --samples 8 --jobs 1
```

On the OWIW MacBook Air M1 (8 GB, Blender 4.5.16), the five-segment demo completed in 388.90 seconds at 540x960 and 24 fps. Peak RSS was 730,628,096 bytes. The resulting MP4 was 4,499,394 bytes, 15.12 seconds, H.264 video with AAC audio, and decoded successfully with FFmpeg.

The vendored renderer required two Blender 4.5 compatibility fixes in `bounce/render/blender_render.py`: it now selects `BLENDER_EEVEE_NEXT` when exposed, and it builds compositor nodes on the scene compositor tree using the supported glare properties. The original render look settings and scene assets were not changed.

## OWIW character boundary

Town Story Engine represents characters as Roblox/R6 recipe JSON plus bundled avatar meshes, faces, clothing and accessories. OWIW Niko is currently a separate procedural Blender rig in `cast.py`; no Mara source asset or reference is present in this checkout. The upstream demo therefore remains an upstream-character validation only. Niko/Mara must not be mapped to generic upstream avatars without an approved conversion and visual comparison. The existing OWIW Blender pipeline remains the fallback until that conversion is completed and an OWIW story preview passes inspection.

Generated clips, frames, logs and local settings remain ignored and are not part of the repository import.
