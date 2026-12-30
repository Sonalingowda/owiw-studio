# Character visual review — experimental only

The approved character lineup is `dist/reference/locked-cast.png`. It is an image, not an authored rigged model. The production renderer currently builds approximations from boxes and curves. This branch must not be used as an approved cast or merged automatically.

## Changes in this candidate
- Increased overlap and rounded shapes around sleeves and knees while preserving the existing pivots.
- Reworked Niko's layered curved hair, hoodie shell, ribbing and cargo pockets.
- Reduced coarse fabric bump; removed the bright square eye highlights on human characters.
- Added a cast-review still command that renders the actual engine geometry without narration, video frames or model downloads.

## Verified locally
- Real Blender 4.3.2 renders: single Niko and full six-character lineup plus cat. 360x560 and 960x480, 48 Cycles samples, CPU, no denoiser available in local build.
- Existing `tests/motion_scene.py` integration assertions pass: run ankle clearance (0.105–0.365), rope-to-hand contact, and hand transparency.
- Not verified: deformation at extreme joint bends, all expressions under animation, full-length video, Apple Silicon performance, exact visual match or owner approval. Candidate still looks more toy-like than the locked reference, particularly hair on the supporting cast and garments. Real sculpted/rigged assets are required for a closer match.

## Render the review only
From repository root:
```sh
"$OWIW_BLENDER" -b -t 4 -P owiw-cinematic/cast_review.py -- /tmp/owiw_cast_review.png
open /tmp/owiw_cast_review.png
```

Do not change the approved narrator, alter the script, or launch another long render to evaluate character design. Obtain visual approval first.
