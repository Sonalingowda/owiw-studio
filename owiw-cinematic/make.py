#!/usr/bin/env python3
"""Script-in/video-out OWIW entry point with per-shot checkpoints."""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from script.cache import shot_key
from script.parser import ScriptError, write_story
from script.validator import validate_file, validate_story

def render_shot(story_path, timing_path, shot_dir, index, preview, final):
    blender = os.environ.get("OWIW_BLENDER") or shutil.which("blender")
    if not blender:
        raise RuntimeError("Blender is required for rendering; set OWIW_BLENDER or put blender on PATH")
    env = os.environ.copy(); env.update({"OWIW_SHOTS": str(index), "OWIW_W": "1080" if final else "270",
        "OWIW_H": "1920" if final else "480", "OWIW_FPS": "30"})
    env.setdefault("OWIW_SAMPLES", "8" if preview else "32")
    args = [blender, "-b", "--python-exit-code", "1", "--python", str(HERE / "show.py"), "--",
            str(story_path), str(timing_path), str(shot_dir)]
    if preview: args += ["--preview-frames", os.environ.get("OWIW_PREVIEW_FRAMES", "999999")]
    subprocess.run(args, cwd=HERE, env=env, check=True)

def write_report(path, slug, rows, elapsed, warnings):
    total = sum(float(r["seconds"]) for r in rows)
    lines = [f"# OWIW render report: {slug}", "", f"- shots: {len(rows)}",
             f"- total seconds (planned): {total:.2f}", f"- wall time: {elapsed:.2f}s",
             f"- shots rendered: {sum(not r['cached'] for r in rows)}",
             f"- shots cached: {sum(r['cached'] for r in rows)}", "- voice: Kokoro am_puck, pitch 1.10"]
    if warnings: lines += ["", "## Warnings", ""] + [f"- {x}" for x in warnings]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("script")
    ap.add_argument("--preview", action="store_true"); ap.add_argument("--final", action="store_true")
    ap.add_argument("--force", action="store_true"); ap.add_argument("--check-only", action="store_true")
    args = ap.parse_args(argv)
    if args.preview and args.final: ap.error("choose --preview or --final")
    preview = not args.final; source = Path(args.script).resolve()
    if source.suffix.lower() == ".txt":
        try: story_path = write_story(source, HERE / "stories")
        except (OSError, ScriptError) as exc: print(f"ERROR: {exc}", file=sys.stderr); return 1
        story, errors = validate_file(str(source))
    else:
        story_path = source
        try: story = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc: print(f"ERROR: {exc}", file=sys.stderr); return 1
        errors = validate_story(story)
    if errors:
        for error in errors: print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if args.check_only: print(f"OK: {len(story['shots'])} shots"); return 0
    slug = source.stem; work = HERE / "work" / slug; root = work / "shots"; root.mkdir(parents=True, exist_ok=True)
    reports = HERE / "reports"; reports.mkdir(exist_ok=True)
    timing = [float(s["seconds"]) for s in story["shots"]]; timing_path = work / "timing.json"
    timing_path.write_text(json.dumps(timing), encoding="utf-8")
    env = {"niko_avatar": os.environ.get("OWIW_NIKO_AVATAR", "block-v2"), "preview": preview, "final": args.final, "fps": 30, "width": 270 if preview else 1080,
           "height": 480 if preview else 1920, "samples": os.environ.get("OWIW_SAMPLES", "8" if preview else "32")}
    rows, warnings = [], []; started = time.monotonic()
    for index, shot in enumerate(story["shots"]):
        key = shot_key(shot, env, HERE); shot_dir = root / shot.get("id", f"shot-{index:03d}"); shot_dir.mkdir(exist_ok=True)
        key_path = shot_dir / "cache_key"
        cached = not args.force and key_path.exists() and key_path.read_text() == key and any(shot_dir.glob(f"s{index:02d}_*.png"))
        row = {"id": shot.get("id", f"shot-{index:03d}"), "seconds": shot["seconds"], "cached": cached, "key": key}
        if not cached:
            try:
                shot_started = time.monotonic()
                render_shot(story_path, timing_path, shot_dir, index, preview, args.final)
                key_path.write_text(key, encoding="utf-8")
                (shot_dir / "timing.json").write_text(json.dumps({"seconds": shot["seconds"], "wall_seconds": time.monotonic() - shot_started, "cached": False}, indent=2), encoding="utf-8")
            except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
                row["error"] = str(exc); warnings.append(f"shot {index + 1}: render unavailable: {exc}")
        elif not (shot_dir / "timing.json").exists():
            (shot_dir / "timing.json").write_text(json.dumps({"seconds": shot["seconds"], "cached": True}, indent=2), encoding="utf-8")
        rows.append(row)
    elapsed = time.monotonic() - started
    if any(r.get("error") for r in rows): warnings.append("No MP4 was published because one or more shots did not render.")
    else: warnings.append("MP4 assembly/audio verification remains pending until Kokoro models and Blender are available.")
    report = reports / f"{slug}_report.md"; write_report(report, slug, rows, elapsed, warnings); print(report)
    return 1 if any(r.get("error") for r in rows) else 0

if __name__ == "__main__": raise SystemExit(main())
