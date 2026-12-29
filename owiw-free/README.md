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
- See root CHECKLIST.md for verification and remaining work. No prompt-to-video web backend or publishing automation yet.
