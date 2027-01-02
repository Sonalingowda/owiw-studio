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

## OWIW story conversion and local UI

The repeatable bridge is `town_story_adapter.py`. It reads the compiled OWIW
story JSON plus the existing local audio/timing directory and emits a Town Story
Engine `plan.json`, `story.py`, captions timing and `vo.wav` without editing the
source script or `script/validator.py`:

```sh
python town_story_adapter.py work/stories/town_chooses_2027_part1.json \
  work/town_chooses_2027_part1 owiw_part1_draft
cd vendor/town-story-engine
python make_video.py check owiw_part1_draft
python bounce/tools/story_render.py bounce/clips/owiw_part1_draft \
  --res 540x960 --samples 8 --jobs 1 --grade none
```

`studio_ui.py` provides a loopback-only local Script → Kokoro → plan →
Town Story Engine → MP4 workflow at `http://127.0.0.1:8767`. It validates the
OWIW script format, uses one worker, reports job state, supports retrying failed
jobs, and serves the generated MP4. The page and POST queue path were smoke
tested. A full UI job was not claimed complete because the current local
Kokoro/ONNX runtime stalled during fresh narration synthesis; the two episode
proxies used the already-produced approved Kokoro audio successfully. It is a
local renderer, not a cloud placeholder:

```sh
python studio_ui.py --port 8767
```

The current adapter output is a technical proxy. Its bundled-avatar mappings are
explicitly provisional: Niko→`principal`, Mara slot→`lily`, ex slot→`kai`, and
sweeper→`gary`. They are visually distinct and stable for pipeline testing but
are not approved OWIW character conversions. The supplied reference image was
not present as a workspace file during this run, and no Mara source asset exists
in the repository. Do not publish these proxy videos as final character-approved
episodes.

Measured proxy outputs from the two approved scripts:

| Part | Duration | Resolution/fps | Frames | H.264/AAC | Loudness | Render wall time |
|---|---:|---|---:|---|---:|---:|
| Part 1 | 78.75 s | 540×960 / 24 | 1,890 | verified | −14.5 LUFS | 423.81 s |
| Part 2 | 78.90 s | 540×960 / 24 | 1,892 | verified | −14.6 LUFS | 1,348.38 s |

Both files decoded successfully with FFmpeg. Native 1080×1920 final renders and
episode-exports uploads remain blocked until the approved character/reference
conversion is supplied and the proxy passes visual approval.
