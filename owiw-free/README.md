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
The official cut uses newly synthesized takes from the exact recovered local voice recipe; verify against the imported approved WAV first. The last beats have a tight word budget (over 240 words/minute at the specified durations), so measure performance and adjust beat allocation with the exact words preserved. The comparison split-screen now composites matched safe/flood camera renders. The wave now uses a curled mesh with moving spray/foam; the statue is a folded-cover reveal with two pullers. The wish notes include readable text geometry, but captions/close-up legibility and full motion choreography require review. Detailed water simulation and building destruction remain unfinished. The silent preview is not the published episode.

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


## Verified local Niko narration and final assembly

The original approved preview used Kokoro **am_puck** at speed 0.92, the int8 model and a 1.10 pitch/formant ratio followed by tempo restoration. This recipe reproduced the original first spoken line in this Linux workspace with high-pass waveform correlation 0.999958 at the original 0.15-second offset. Model files and user audio are not checked into Git.

Install the optional dependencies with `python3 -m pip install -r requirements-voice.txt`. Obtain the two official model files from the original kokoro-onnx model-files-v1.0 release (`kokoro-v1.0.int8.onnx`, `voices-v1.0.bin`); `voice_recipe.py` validates the SHA-256 digests. Then:
```sh
python3 voice_recipe.py stories/town_erases_past/part1.json --models /path/to/models --output work/takes1
python3 finish_part.py stories/town_erases_past/part1.json stories/town_erases_past/part1.timing.json work/takes1 work/part1-frames work/part1-final --fps 12
```
The second command requires all original shot frames from Blender. It preserves every spoken word, fits natural take durations into the target where feasible, and extends the target when necessary (rather than cutting speech or exceeding 12% tempo increase). Captions are phrase-level estimates anchored to measured waveform duration; not forced word alignment. Original Foley is locally generated, not music. A 12fps source is exported at 24fps with repeated/retimed frames; true final cinematic rendering needs higher native resolution, samples, and frame rate. No M1 benchmark yet.

**Verified first cut:** both complete confirmed New Year episodes have been rendered and encoded using the recovered approved voice, estimated phrase captions and original Foley. Part 1: 60.000s; Part 2: 62.167s; combined review: 122.210s. All decoded successfully. This was a CPU draft at 270×480/12fps/3 samples, exported at 540×960/24fps (frame repeats). Visual quality and native 24fps are not yet approved; no M1 performance benchmark. Private video files are not stored in Git. See CHECKLIST.md and HANDOFF.md.


### Quality finishing (existing first cuts)
`polish_video.py input.mp4 output.mp4 --cuts 9.416667 19.25 --workers 2 --width 1080` applies local spatial/temporal denoise, scene-aware motion interpolation, exact frame-count validation and full-HD upscale. It never regenerates or changes the audio stream: AAC packet SHA-256 is compared. `protect_captions.py` can restore the original subtitle band and exact cut-frame images of the specific 540×960 already-captioned legacy exports; for new footage prefer `render_supplied.py --interpolate --output-size 1080:1920` so captions are rendered after interpolation. `finish_part.py` accepts the same two switches. For genuinely native 24fps/1080p choose `OWIW_FPS=24 OWIW_W=1080 OWIW_H=1920 OWIW_SAMPLES=32` and a suitable Blender render engine. This is a suggested settings profile, not a tested M1 performance guarantee. Upscaling/interpolation cannot repair bad geometry, fully articulate hands or turn the existing low-sample footage into native cinematic footage.
