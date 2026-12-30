# Handoff
**Do not copy this folder over `owiw-free/` in GitHub.** The repo has moved on (commit 4ba981c, newyear.py and more).
Add it as a new folder (e.g. `owiw-cinematic/`) and merge deliberately. Nothing here has been pushed.

## Run
    pip install -r requirements.txt            # Python 3.13, FFmpeg
    python hero.py work/hero                   # reference shot 1 (resumable)
    python story.py                            # regenerate story JSON
    python build.py stories/erases_part1.json --stills
    python board.py 1,2,3,4                    # look panels into reports/
On Apple Silicon set OWIW_GPU=1 (untested). Make the final MP4 of hero.py frames:
grade each with `python grade.py in.png out.png`, then
`ffmpeg -framerate 12 -i %04d.png -vf scale=1080:1920,fps=30 -c:v libx264 -pix_fmt yuv420p shot.mp4`

## Decisions
Characters and town are built in code, so they are identical across shots. Cycles, animation on twos (12 fps).
Narrator voice settings live in build.py (VOICE, PITCH): do not change. make.py supplies helpers to build.py.
episode.py, sets.py, show.py's older sets and patch*.py are earlier work.

## Known issues
- hero.py (shot 1) uses a narrower street than world.py, though tower and shops are the same builders.
- One shot in motion: `OWIW_SHOTS=3 python show.py stories/erases_part1.json work/erases_part1/timing.json out_dir`
- Crowd instances are static; only foreground actors move.
- Part 1 shots 0,2,4,6,8,13 and all of part 2 are unchecked since the street change. compare.py builds the reference-vs-render sheet (needs the reference image path).

## Next
Finish checklist 7 and 9, then 12 to 14 in order, one low-resolution still per shot before any full render.
