# OWIW Studio — Our World Is Weird

A local-first creative workflow for original cinematic vertical animated stories. Niko (orange hoodie), our fictional lead, narrates each episode. No lip sync or payment integration.

**Current status: Prototype, not a production video generator.** The storyboard editor, local automation and native-video handoff are implemented. The procedural renderer is low-poly blocking only; the image-model-generated audition and reference stills are not output from the native runner. Native Wan generation needs an external compatible GPU; no native clip has been successfully generated here. Niko's final voice is not yet available. Previous procedural/GIF experiments are archived, not production quality.

## Start locally

Requires Python 3.10+, and optional FFmpeg and Ollama for video conversion and structured story generation.

```bash
python3 server.py
```

Open http://127.0.0.1:8765. On Mac, `Start OWIW.command` is also provided. Optional local AI: install [Ollama](https://github.com/ollama/ollama), start it, and run `ollama pull qwen2.5:3b`. No paid API is needed. Web app: open `dist/index.html` through the local server.

## Native video workflow

1. Write or import an original story. Review its causal logic, action, character continuity and scene pacing.
2. Export the current part's native shot plan from Studio.
3. Create scene-specific portrait first frames that match `dist/reference/main-cast.png`. Never put the entire cast sheet in every shot.
4. Follow [native-video/README.md](native-video/README.md) for the actual Wan 2.2 runner and open-source alternatives. A GPU with sufficient VRAM and model weights are required.
5. Import the generated MP4 in Studio. Check for portrait framing, real movement, expressive reactions, matching characters, and artifacts. Re-render failed shots.
6. Use a single approved narrator recording and accurate captions for the final edit. The old pilot recordings are explicitly not Niko's permanent voice.

## Structure

- `dist/`: standalone HTML/CSS/JavaScript app, storyboard, character references and older previews.
- `server.py`: localhost-only server, Ollama integration and FFmpeg conversion.
- `voice_engine.py`: optional legacy local narration adapter, not the approved Niko voice.
- `native-video/`: Wan2.2 runner (with dry-run and GPU preflight), plus model setup.
- `blender-prototype/`: prior 3D acting prototype and source.
- `animation-audition/`: prior experimental storyboard animation assets; not approved final video.
- `scripts/package.py`: regenerate local studio and native reference packs.

No API keys, passwords, Google login data, private hosting metadata, user session data or downloaded model weights are included. Third-party model licenses must be reviewed before monetization.

## Upstream repositories

- [Wan2.2](https://github.com/Wan-Video/Wan2.2) — native video candidate with runner.
- [FreeVideo](https://github.com/FlashML-org/FreeVideo) — manual local Apple silicon/NVIDIA option.
- [CogVideo](https://github.com/zai-org/cogvideo) — alternative GPU model, not wired in.
- [Open-Sora](https://github.com/hpcaitech/Open-Sora) — alternative GPU model, not wired in.
- [Mochi](https://github.com/genmoai/mochi) — provided research link, not verified or integrated.

## Package downloads

Run `python3 scripts/package.py` to regenerate the two downloadable ZIP files in dist. Package files are ignored by Git because they duplicate source and assets. The local package script generates the ZIP files; cloning from GitHub alone does not include them. Run the command before using any archived Setup-tab download links. The new hosted interface deliberately does not expose those links.

## Tests

```bash
python3 -m py_compile server.py voice_engine.py native-video/wan_render.py scripts/package.py
node --check dist/app.js
node --check dist/native-video.js
```

No automatic publishing to YouTube/Instagram is enabled.

## Next milestone

Build and validate an original rigged cast matching the locked reference, focused cinematic Blender shots, native 9:16 animation, one approved Niko narration track, and audio-aligned captions. Evaluate `got-intro-for-your-city`, Blosm, ComfyUI, and mlx-video as candidates; none is integrated as a finished renderer yet. The NVIDIA Wan runner is not the Apple Silicon path.

## License status

No explicit license is granted for this project's original code or assets yet. Third-party repositories and models retain their respective license terms. A public repository is not automatically open-source.
