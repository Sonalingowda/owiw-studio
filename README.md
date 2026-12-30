# OWIW Studio — Our World Is Weird

A local-first prototype for original, vertically framed animated stories. Niko is the sole narrator. The character designs are locked to [the approved reference sheet](dist/reference/locked-cast.png).

**Status: tested local scene-to-video pipeline; full cinematic episode still in progress.** The new `owiw-free/` Blender pipeline renders structured scenes with approved supplied audio, captions, and actual animated frames. The local render queue has passed an end-to-end smoke test. The hosted studio remains a preview interface; it does not run Blender remotely. See [CHECKLIST.md](CHECKLIST.md) for verified progress.

## Run locally

Python 3.10+ is required. Optional FFmpeg and Ollama support the older local APIs.

```sh
python3 server.py
```

Open http://127.0.0.1:8765. The interface allows a story prompt, a saved production request, and preview/download of a local portrait video. It does not claim to render one without a connected engine.

## New local rendering workflow

See [owiw-free/README.md](owiw-free/README.md). Install Blender/FFmpeg, import the approved narration asset locally, then run `python3 owiw-free/local_studio.py` and open http://127.0.0.1:8766. The confirmed two-part scripts are in [owiw-free/stories/town_erases_past](owiw-free/stories/town_erases_past). New episode audio is not yet available.

## Production target

- Match the exact approved recurring cast; no redesign.
- Real continuous character action, reactions, camera movements and native 9:16 framing.
- One approved expressive narrator, time-aligned captions, no lip-sync.
- Original stories with coherent visual actions. No automatic social media posting.

## Repository structure

- `dist/index.html`, `dist/simple.css`, `dist/simple.js`: minimal interface.
- `dist/reference/`: character and environment references.
- `server.py`, `voice_engine.py`: older local AI and narration utilities; alternate voices are not Niko.
- `native-video/`: official NVIDIA Wan 2.2 runner and setup documentation, not demonstrated to generate clips here.
- `blender-prototype/`: earlier animation prototype.
- `animation-audition/`: experimental assets, not publish-ready.
- Other JS and MP4 files: archived procedural tools and earlier tests.

## Packages

If needed, run `python3 scripts/package.py` to regenerate ZIP archives locally. ZIPs are not tracked because they duplicate the source. The simplified interface removes the broken archive download links.

## Model research

- [City intro Blender workflow](https://github.com/SaiSubhashYeniganti/got-intro-for-your-city) — candidate for cinematic environment and camera scripting.
- [Blosm](https://github.com/vvoovv/blosm) — optional OSM environment import.
- [ComfyUI](https://github.com/Comfy-Org/ComfyUI) — candidate orchestration.
- [MLX Video](https://github.com/Blaizzy/mlx-video) — candidate for Apple Silicon video inference, memory-dependent.
- [LTX-2](https://github.com/Lightricks/LTX-2) — candidate model; review model license and device fit.
- [Wan 2.2](https://github.com/Wan-Video/Wan2.2) — existing runner uses NVIDIA hardware, not a Mac-native solution.

None of these research candidates is a working cinematic engine in the current application. Next milestone: actual original character rigs and a verified native-motion audition.

## Source and license

No explicit license has been granted for the project's original code or assets yet. Third-party components and models retain their own terms. No keys, credentials, downloaded weights or private hosting metadata are included.

## Blender motion test

`blender-cinematic-test/` contains the six-second native 24 fps memory-shop scene builder, CPU preview renderer and Mac-compatible render script. The models are manual approximations and not approved character rigs. The test is not a complete prompt-to-video backend. Narration audition audio remains separate from this visual motion test.


## Local integrated studio
See [LOCAL_STUDIO.md](LOCAL_STUDIO.md) on `niko-avatar-review` for the no-subscription launch commands, supported script format, and verified status.
