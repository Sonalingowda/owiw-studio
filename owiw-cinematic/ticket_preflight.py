"""Fail early on missing production dependencies, media or denoiser (no downloads)."""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from make import HERE, MODEL_SHA256, sha256_file
from pipeline_utils import require_free_space


def verify_blender(blender):
    """The production launcher never silently substitutes low-quality rendering."""
    code = ("import _cycles; "
            "print('OWIW_OIDN_AVAILABLE=' + str(bool(getattr(_cycles, 'with_openimagedenoise', False))))")
    result = subprocess.run([blender, '-b', '--python-exit-code', '1', '--python-expr', code],
                            capture_output=True, text=True, timeout=60)
    if result.returncode or 'OWIW_OIDN_AVAILABLE=True' not in result.stdout:
        raise RuntimeError(
            "Full-quality render requires a Blender Cycles build with OpenImageDenoise. "
            "The selected Blender does not report OIDN support. No frames were rendered. "
            "Set OWIW_BLENDER to your OIDN-capable installed Blender executable.")


def check(parts):
    for program in ('ffmpeg', 'ffprobe'):
        if not shutil.which(program):
            raise RuntimeError(f"Missing required executable: {program}")
    blender = os.environ.get('OWIW_BLENDER') or shutil.which('blender')
    if not blender:
        raise RuntimeError("Blender not found. Set OWIW_BLENDER to the installed executable.")
    from narration_bundle import read_bundle
    import numpy  # verify installed host dependencies
    import PIL
    import soundfile
    root = Path(os.environ.get('OWIW_WORK_ROOT', HERE / 'work'))
    root.mkdir(parents=True, exist_ok=True)
    free = require_free_space(root)
    fps = int(os.environ.get('OWIW_FPS', '30'))
    size = (int(os.environ.get('OWIW_W', '1080')), int(os.environ.get('OWIW_H', '1920')))
    samples = int(os.environ.get('OWIW_SAMPLES', '128'))
    if min(*size, fps, samples) <= 0:
        raise RuntimeError("Invalid render dimensions, frame rate or sample count.")
    if size != (1080, 1920) or fps != 30 or samples < 128:
        print("Explicit review override: this output does not meet the native final quality target.", flush=True)
    bundle = os.environ.get('OWIW_NARRATION_ROOT')
    if bundle:
        for n in parts:
            name = f'town_chooses_2027_part{n}'
            story = json.loads((HERE / 'stories' / f'{name}.json').read_text(encoding='utf-8'))
            meta = read_bundle(Path(bundle) / name, story, voice='am_puck', pitch=1.10, fps=fps, rate=24000)
            print(f"Part {n}: {sum(meta['durations']):.3f}s, {sum(round(d*fps) for d in meta['durations'])} frames; narration bundle verified.", flush=True)
    else:
        from kokoro_onnx import Kokoro
        import onnxruntime
        model_dir = Path(os.environ.get('OWIW_MODEL_DIR', HERE / 'models'))
        for name, expected in MODEL_SHA256.items():
            path = model_dir / name
            if not path.is_file() or sha256_file(path) != expected:
                raise RuntimeError(f"Missing or mismatched existing model: {path}. No download attempted.")
        print("Existing Kokoro model files verified; narration will be synthesized locally.", flush=True)
    print(f"Native render: {size[0]}x{size[1]}, {fps} fps, {samples} Cycles samples; {free:.2f} GiB free.", flush=True)
    verify_blender(blender)
    print("Production preflight passed; OIDN available. Full CPU rendering can take hours.", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--part', choices=['1','2','both'], default='both')
    args = parser.parse_args()
    try:
        check([1, 2] if args.part == 'both' else [int(args.part)])
    except (RuntimeError, ValueError, ImportError, OSError, subprocess.SubprocessError) as exc:
        print(f"Production preflight failed: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
