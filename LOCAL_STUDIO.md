# Run OWIW without a ChatGPT subscription

Use the `niko-avatar-review` branch. Open Terminal in that checkout (not the old corrupted clone). The engine and UI are now in the same tree.

If your Mac already has a working virtual environment, use it. Otherwise:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r owiw-cinematic/requirements-host.txt
```

Blender and FFmpeg must be installed. The script auto-detects Blender in /Applications. Keep the existing two verified Kokoro files in `owiw-cinematic/models/`, or set `OWIW_MODEL_DIR` to their existing folder; do not copy or download if already available.

```sh
bash launch_studio.sh --preview
```

Open http://127.0.0.1:8767. Paste a supported script, choose single or two parts, generate, and download. Use `--final` rather than `--preview` for native 1080×1920 at 30 fps. Ctrl-C in the launcher stops both services; completed files and validated checkpoints remain. A full final render may take hours on an M1 Air. Keep ample free disk space. The launcher stops renders below 5 GiB free. It keeps incomplete frames for recovery and removes source frames only after a verified part export; completed MP4s stay in History. Set OWIW_KEEP_FRAMES=1 before launch to preserve all frame caches for editing.

The approved New Year episode is loaded by the existing UI button. New scripts can use the listed Narration/Visual beat pairs. Unsupported visual directions are rejected rather than replaced with unrelated footage. General unconstrained script/prompt interpretation and automatic new sets are not yet implemented. The direct command supports the existing bracketed action script format, or scene JSON:

```sh
python owiw-cinematic/make.py path/to/story.txt --preview
python owiw-cinematic/make.py path/to/story.txt --final
```

The preview quality is explicitly lower than the final quality. The voice identity remains am_puck at pitch 1.10. No ChatGPT account or paid API is used at runtime.

### Locked New Year episode (2027 golden tickets)
The default approved episode now selects **The Town That Chooses Who Enters 2027**. The previous episode remains available through its canonical script. See `owiw-cinematic/TICKET_EPISODE.md` for manual rendering and current QA status. This is a new scene program, not a verified full MP4.
