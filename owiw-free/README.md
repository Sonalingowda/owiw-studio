# OWIW free pipeline: story file -> finished vertical video

No paid services, API keys or GPU credits. Characters are built in code from the locked sheet,
so they are identical in every episode.

## Set up once (Mac, Terminal)
You need Python 3.13 and FFmpeg (`brew install python@3.13 ffmpeg`). Then, inside this folder:

    python3.13 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

The voice model (about 120 MB) is included in `models/` if present, otherwise downloaded on first run.

## Make a video
    python make.py stories/wasted_hours.json --stills   # preview one frame per shot first
    python make.py stories/wasted_hours.json            # full video -> work/wasted_hours.mp4

Faster on Apple Silicon (not tested yet, no Mac was available):

    OWIW_GPU=1 python make.py stories/wasted_hours.json

Quality: `OWIW_W=540 OWIW_H=960 OWIW_SAMPLES=16` is the default; `432 768 6` is the quick setting.

## New episode
Paste `STORY_PROMPT.md` plus your idea into a free chatbot or Ollama, save the JSON into `stories/`,
read it for logic, run `--stills`, then render.

## What it supports today
- Cast: niko, grandpa, ziggy, dex, mimi, null (and the cat, lineup only)
- Sets: street, shop, home
- Actions: stand, walk, hold, drop
- Props: clock, phone (phone is for hold and drop)
- Camera: wide, medium, close (walk has its own)
- Up to 2 characters per shot

## Limits
No lip-sync, no running or complex interaction yet, and the narrator is an adult voice pitched up.
The sound bed assumes the last line is the twist. Caption timing inside a line is estimated.

If a render is interrupted, run the same command with `--resume` (same story and settings) to keep finished frames.

## Render against supplied audio (no voice synthesis)
The ChatGPT compatibility pass adds `render_supplied.py` to render with the
Blender executable (tested on Linux Blender 4.3.2), FFmpeg, an existing WAV and
a timing JSON. This allows the same supplied narration to stay intact.
The audio and intermediate frames are not included in this public code folder.

    OWIW_FAST_CPU=1 OWIW_W=324 OWIW_H=576 OWIW_SAMPLES=6 python3 render_supplied.py stories/wasted_hours.json work/wasted_hours/timing.json work/wasted_hours/audio.wav work/wasted_hours/frames work/wasted_hours.mp4

Add `--resume` to reuse matching frames, or `--encode-only` to encode existing
frames. The fast CPU mode uses simplified illumination, no ray-traced denoiser,
and removes fine bump shading. The encoder applies mild video denoising,
scales to 540×960, and burns estimated phrase captions. The source animation
is 12 fps, repeated to 24 fps for playback. This is a prototype, not a final
cinematic render, and the Blender executable path has not been tested on M1.
