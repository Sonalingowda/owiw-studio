# OWIW local production engine

This is the existing OWIW Blender story-file pipeline, extended with the uploaded town/shop sets, deterministic acting, shot-aware camera choreography, strict timing validation and a single local render command. It does not call paid services, generate a substitute voice, or require an NVIDIA GPU.

## Mac M1 Air (8 GB)
Install the Apple Silicon Blender application and FFmpeg (e.g. Homebrew), and Python 3.10+. Put Blender on PATH, e.g. in Terminal:
```sh
export PATH="/Applications/Blender.app/Contents/MacOS:$PATH"
cd owiw-free
python3 import_reference.py ~/Downloads/owiw-free.zip
python3 production.py validate stories/wasted_hours.json
python3 production.py stills stories/wasted_hours.json --quality draft
python3 production.py render stories/wasted_hours.json --quality preview --fps 24 --frames work/refund --output work/refund.mp4
```
Use `--quality draft --fps 12` to preview more quickly; native 12 fps is repeated to 24 at export, not interpolated. `--resume` verifies a manifest before retaining frames. Keep a separate frame folder per episode. A full 60-second 24fps render can take substantial time on a fanless 8GB Mac. M1 performance has not been tested.

## New episode
Use `STORY_PROMPT.md` to create a shot JSON in the supported schema. Validate the logical cause/effect manually. Prepare narration using the approved voice and a measured timing array, with shot durations snapped to the chosen frame rate; the entire WAV must match that timeline. The supplied sample cannot be used for unrelated text.
```sh
python3 production.py render stories/my_episode.json --audio /path/to/niko.wav --timing /path/to/timing.json --captions /path/to/captions.json --frames work/my_episode --output work/my_episode.mp4
```
Optional exact captions JSON has absolute start/end seconds and text; otherwise phrase timings are estimated from the shot duration. Optional `--audio-cues` accepts local audio clips with absolute offset, gain and license declaration. The original narration master is left intact; emotional metadata is direction for voice performance, not synthesized emotion. The existing `make.py` is a historical user-supplied experimental path; the supported CLI deliberately never calls its different TTS voice.

## Art direction and scope
- The approved Niko model geometry/materials are preserved; ankle pivots and keyframed expressions extend the rig. Null's coat has slightly brighter charcoal for readability.
- Town, shop and home are deterministic. Snow, wisps, fire, dust and a vehicle move on the scene timeline. In-town geography is the same procedural street, not yet a full navigable city.
- Pose-driven actions, gait, gaze, blinks, camera cuts and timed phone handover. The planar gait/IK are approximations, not a motion-capture or biomechanical solver.
- 24fps native renderer, optional 12fps draft. 540x960 export by default. No artificial blurred background.
- See root CHECKLIST.md for verification and remaining work. Local browser render backend is implemented; no public deployment or publishing automation.

## Confirmed first story
The exact confirmed script lives in `stories/town_erases_past/part1.json` and `part2.json`, with 60s target timing arrays. New square/dam/clock/bell/cloth/wave staging is added as original procedural geometry. Test individual beats without inventing a new voice:
```sh
python3 visual_preview.py stories/town_erases_past/part1.json --shot 1 --seconds 1 --fps 24 --output work/clock-preview.mp4
```
The official cut must use a new approved narrator WAV. The last beats have a tight word budget (over 240 words/minute at the specified durations), so measure performance and adjust beat allocation with the exact words preserved. The comparison split-screen now composites matched safe/flood camera renders. The wave now uses a curled mesh with moving spray/foam; the statue is a folded-cover reveal with two pullers. The wish notes include readable text geometry, but captions/close-up legibility and full motion choreography require review. Detailed water simulation and building destruction remain unfinished. The silent preview is not the published episode.

Optional square shot environment override: `"environment": "night"` (default), `"day"`, `"snow"`, or `"storm"`. The bell flashback defaults to daylight. `world_layout.py` fixes shared landmarks and crowd slots. These presets are for square shots; existing street/shop/home and dam keep their own set lighting. Other sets are deliberately unchanged.

Headless verification:
```sh
python3 -m unittest discover -s tests
blender -b --python-exit-code 1 --python tests/blender_story_motion.py
blender -b --python-exit-code 1 --python tests/blender_identity.py
```

## Local browser studio
After importing the approved sample and installing Blender/FFmpeg, launch:
```sh
python3 local_studio.py
```
Open http://127.0.0.1:8766. Choose the confirmed Part 1/2, or the approved voice test, provide the measured shot timings and approved narrator WAV, then render. Real background jobs stream progress and serve the finished MP4 (localhost only). The optional story-idea button requires a locally running Ollama model and validates returned shot structure. It does not create narration automatically. No hosting credentials, paid APIs or social publishing are involved. To stop a job, use Cancel; the queue accepts one render at a time. Job records are held in memory, outputs remain in work/jobs.

For approved per-shot spoken takes: `python3 assemble_narration.py story.json timing.json take1.wav take2.wav --output voice.wav` inserts the scripted pauses and gently fits tempo without changing pitch. It refuses a take needing over 12% speed-up by default. This is audio assembly, not acted emotion or a replacement voice.
