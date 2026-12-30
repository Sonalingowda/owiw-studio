#!/usr/bin/env python3
"""Script-in/video-out OWIW entry point with per-shot checkpoints."""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time, urllib.request, hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from script.cache import shot_key
from script.parser import ScriptError, write_story
from script.validator import validate_file, validate_story

BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'

MODEL_SHA256 = {
    'kokoro-v1.0.int8.onnx': '6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb',
    'voices-v1.0.bin': 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d',
}
def sha256_file(path):
    """Streaming SHA-256, including Python 3.10 (no hashlib.file_digest)."""
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()

def model(name):
    import ssl
    import urllib.error
    import tempfile
    p = Path(os.environ.get("OWIW_MODEL_DIR", HERE / "models")) / name
    expected = MODEL_SHA256[name]
    if not p.exists():
        import certifi
        # Preserve the normal trust store and add the maintained public CA bundle.
        # Never disable certificate or hostname verification.
        context = ssl.create_default_context()
        context.load_verify_locations(cafile=certifi.where())
        p.parent.mkdir(parents=True, exist_ok=True)
        print("downloading", name, flush=True)
        tmp = None
        try:
            with tempfile.NamedTemporaryFile(dir=p.parent, prefix=name+".", suffix=".part", delete=False) as f:
                tmp = Path(f.name)
                with urllib.request.urlopen(BASE + name, context=context, timeout=120) as response:
                    shutil.copyfileobj(response, f, length=1024*1024)
            if sha256_file(tmp) != expected:
                raise RuntimeError("Kokoro checksum mismatch: " + name)
            os.replace(tmp, p)
        except urllib.error.URLError as exc:
            raise RuntimeError(f"Secure download failed for {name}: {exc}. Check your network and certificate trust, or download the pinned official asset with curl into {p.parent}.") from exc
        finally:
            if tmp is not None:
                tmp.unlink(missing_ok=True)
    if sha256_file(p) != expected:
        raise RuntimeError("Kokoro checksum mismatch: " + name)
    return str(p)

def ffmpeg(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

def caption_font(size):
    from PIL import ImageFont
    for p in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)

def chunks(text):
    """3-4 word caption groups, timed by character share inside each measured line."""
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= 4 or w[-1] in '.!?,' and len(cur) >= 2: out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out



def integrated_loudness(path):
    """Measure actual decoded audio, not peak amplitude."""
    result = subprocess.run(['ffmpeg','-hide_banner','-i',str(path),'-vn','-af',
                             'loudnorm=I=-14.5:TP=-1.5:LRA=11:print_format=json',
                             '-f','null','-'], capture_output=True, text=True, check=True)
    raw = result.stderr
    return json.loads(raw[raw.rfind('{'):raw.rfind('}')+1])

def normalize_audio(path):
    """Match integrated loudness with bounded speech-friendly compression and peak limiting."""
    import math
    m = integrated_loudness(path)
    if not math.isfinite(float(m["input_i"])):
        raise ValueError("Audio is silent or loudness could not be measured")
    comp = path.with_name("compressed.wav")
    tmp = path.with_name("normalized.wav")
    try:
        ffmpeg("-i",str(path),"-af","acompressor=threshold=-18dB:ratio=3:attack=5:release=90","-c:a","pcm_f32le",str(comp))
        gain = -14.5-float(integrated_loudness(comp)["input_i"])
        for _ in range(5):
            gain = max(-20,min(24,gain))
            ffmpeg("-i",str(comp),"-af",f"volume={gain:.3f}dB,alimiter=limit=0.80:level=false:latency=1","-ar","24000",str(tmp))
            measured = float(integrated_loudness(tmp)["input_i"])
            if abs(measured+14.5) < .35: break
            gain += -14.5-measured
        os.replace(tmp,path)
    finally:
        comp.unlink(missing_ok=True)
        tmp.unlink(missing_ok=True)

def write_report(path, slug, rows, elapsed, warnings, output=None, loudness=None):
    total = sum(float(r["seconds"]) for r in rows)
    lines = [f"# OWIW render report: {slug}", "", f"- shots: {len(rows)}",
             f"- actual planned seconds (speech-fitted): {total:.2f}", f"- wall time: {elapsed:.2f}s",
             f"- shots rendered: {sum(not r['cached'] for r in rows)}",
             f"- shots cached: {sum(r['cached'] for r in rows)}", "- voice: Kokoro am_puck, pitch 1.10",
             f"- MP4: {output if output else 'not published'}",
             f"- measured encoded integrated loudness: {loudness if loudness is not None else 'not measured'} LUFS"]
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
        try:
            story, errors = validate_file(str(source))
            if errors: raise ScriptError("; ".join(errors))
            story_path = write_story(source, HERE / "stories")
        except (OSError, ScriptError) as exc: print(f"ERROR: {exc}", file=sys.stderr); return 1
    else:
        story_path = source
        try: story = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc: print(f"ERROR: {exc}", file=sys.stderr); return 1
        errors = validate_story(story) if story.get("format") == "owiw-script-v1" else []
    if errors or not story.get("shots"):
        for error in errors or ["No shots"]: print(f"ERROR: {error}", file=sys.stderr)
        return 1
    if args.check_only: print(f"OK: {len(story['shots'])} shots"); return 0
    # Set defaults before importing build (its FPS is read at import).
    for key, default in (("OWIW_W", "270" if preview else "1080"),
                         ("OWIW_H", "480" if preview else "1920"),
                         ("OWIW_FPS", "24" if preview else "30"),
                         ("OWIW_SAMPLES", "8" if preview else "128")):
        os.environ.setdefault(key, default)
    import build
    import soundfile as sf
    from export_video import stream_export
    from pipeline_utils import valid_png, require_free_space
    width,height,fps = (int(os.environ[k]) for k in ("OWIW_W","OWIW_H","OWIW_FPS"))
    slug = source.stem; work = HERE / "work" / slug; root = work / "shots"; root.mkdir(parents=True, exist_ok=True)
    reports = HERE / "reports"; reports.mkdir(exist_ok=True)
    started = time.monotonic(); rows, warnings = [], []
    report = reports / f"{slug}_report.md"
    output = HERE / "work" / f"{slug}_{'preview' if preview else 'final'}.mp4"
    published = None; loudness = None
    try:
        require_free_space(work)
        if source.suffix.lower()==".txt":
            # The current renderer uses a shared square for compiled text scenes.
            warnings.append("Text mode uses town-square staging; other location labels do not yet produce dedicated sets.")
        durs, spans, voice = build.narrate(story, str(work))
        timing_path = work / "timing.json"
        timing_path.write_text(json.dumps(durs), encoding="utf-8")
        audio = work / "audio.wav"; sf.write(audio, build.sound(story,durs,voice),build.SR)
        normalize_audio(audio)
        (work/"narration.json").write_text(json.dumps({"voice":build.VOICE,"pitch_ratio":build.PITCH,"fps":fps,"durations":durs,"speech_spans":spans},indent=2))
        env = {k:os.environ.get(k) for k in ("OWIW_W","OWIW_H","OWIW_FPS","OWIW_SAMPLES","OWIW_ENGINE","OWIW_GPU","OWIW_DENOISE","OWIW_FAST_CPU","OWIW_THREADS","OWIW_NIKO_AVATAR","OWIW_CINEMATIC_GLOW")}
        env["preview"]=preview
        # Include every renderer module and actual shot duration; stale/incomplete caches cannot be marked ready.
        env["code"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in HERE.glob("*.py")}
        blender = os.environ.get("OWIW_BLENDER") or shutil.which("blender")
        if not blender: raise RuntimeError("Set OWIW_BLENDER or put Blender on PATH")
        frames = work / "assembled_frames"; frames.mkdir(exist_ok=True)
        for index, (shot, seconds) in enumerate(zip(story["shots"],durs)):
            key = shot_key(shot, {**env,"seconds":seconds,"index":index}, HERE)
            shot_dir = root / f"{index:03d}-{key}"; shot_dir.mkdir(exist_ok=True)
            variants = ["","_b"] if shot.get("split") else [""]
            names = [f"s{index:02d}{suffix}_{f:04d}.png" for suffix in variants for f in range(1,round(seconds*fps)+1)]
            cached = not args.force and all(valid_png(shot_dir/n,width,height) for n in names)
            row = {"id":index,"seconds":seconds,"cached":cached}; rows.append(row)
            if not cached:
                if args.force:
                    for n in names: (shot_dir/n).unlink(missing_ok=True)
                child_env=os.environ.copy(); child_env["OWIW_SHOTS"]=str(index)
                shot_start=time.monotonic()
                subprocess.run([blender,"-b","--python-exit-code","1","--python",str(HERE/"show.py"),"--",str(story_path),str(timing_path),str(shot_dir)],cwd=HERE,env=child_env,check=True)
                (shot_dir/"timing.json").write_text(json.dumps({"seconds":seconds,"wall_seconds":time.monotonic()-shot_start}))
            for n in names:
                if not valid_png(shot_dir/n,width,height): raise ValueError(f"Missing/corrupt frame: {shot_dir/n}")
                dest=frames/n; dest.unlink(missing_ok=True); dest.symlink_to((shot_dir/n).resolve())
        stream_export(story,durs,spans,frames,audio,output,fps,output_size=(width,height),source_size=(width,height),preview=preview)
        loudness=float(integrated_loudness(output)["input_i"])
        published=output
        if not -16 <= loudness <= -13: warnings.append("Encoded loudness outside -16 to -13 LUFS target")
        if time.monotonic()-started>1200: warnings.append("Wall time exceeds 20-minute target")
        print(f"VERIFIED {output}, loudness {loudness:.2f} LUFS")
    except (OSError, ValueError, KeyError, RuntimeError, subprocess.CalledProcessError) as exc:
        warnings.append(f"Generation failed: {exc}"); print(warnings[-1],file=sys.stderr)
    finally:
        write_report(report,slug,rows,time.monotonic()-started,warnings,published,loudness); print(report)
    return 0 if published else 1

if __name__ == "__main__": raise SystemExit(main())

