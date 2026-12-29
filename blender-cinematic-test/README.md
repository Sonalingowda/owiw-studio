# OWIW Memory Shop — six-second motion test
A genuine Blender scene with editable geometry, materials, lighting, camera and keyframed shoulder/elbow/head/eye/eyebrow animation. The two character models are manual approximations of the supplied locked references, not approved final 3D assets. No AI-video frames, GIFs or static stills are used in the animation. This is a visual motion test, not a 25–30-second finished episode.

**On M1 MacBook Air:** Install Blender 4.3+ for Apple Silicon if needed. Extract the ZIP. Open the .blend directly in Blender to scrub the animation, or run the included .command through Terminal (type bash, a space, then drag the command file into Terminal and press Return). The script uses the existing Blender installation, checks for Metal acceleration, and otherwise uses CPU. It renders the 144-frame, 24 fps 9:16 animation and saves an MP4 in Documents/OWIW. Close other memory-intensive apps and keep the laptop plugged in. It may take substantial time. The script has not been tested on an actual M1 Mac.

The approved character sheet is supplied unchanged as a reference; the generated 3D geometry still needs review and refinement. The generated movie is a motion test with no approved narration. The audio clips the user supplied are separate tone auditions, not a verified script-aligned narration for this scene.


## Clean motion preview (v2)

This shot replaces the temporary supernatural visitor with an ordinary human customer. The locked cast reference is unchanged. To reproduce the animation on a Blender 4.3 installation:

```sh
cd blender-cinematic-test
BUILD_ONLY=1 blender -b --python render.py
ANIMATE=1 W=432 H=768 SAMPLES=8 blender -b OWIW_Memory_Shop_Test.blend -t 8 -P quality_v2.py
bash encode_quality.sh
```

The 144 native frames are rendered at 432×768, 24 fps; FFmpeg applies spatial and temporal noise reduction before upscaling to 540×960 MP4 and adding story captions. This is a six-second silent quality test, not a prompt-to-video generator or final episode. Standard Blender builds may support higher-quality denoising, and the local Mac performance has not been tested.
