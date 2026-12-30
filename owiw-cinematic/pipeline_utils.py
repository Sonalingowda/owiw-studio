"""Pure helpers for checkpoints (usable without Blender or Kokoro)."""
import hashlib
import json
import struct
import os
import shutil
import math
from pathlib import Path

def signature(paths, values):
    h = hashlib.sha256()
    for path in sorted(map(Path, paths)):
        h.update(path.name.encode() + b'\0')
        h.update(hashlib.sha256(path.read_bytes()).digest())
    h.update(json.dumps(values, sort_keys=True).encode())
    return h.hexdigest()[:16]

def valid_png(path, width, height):
    """Reject missing, incomplete and wrong-sized frames."""
    try:
        with open(path, 'rb') as f:
            header = f.read(24)
            f.seek(-12, 2)
            return (header[:8] == b'\x89PNG\r\n\x1a\n'
                    and header[12:16] == b'IHDR'
                    and struct.unpack('>II', header[16:24]) == (width, height)
                    and f.read(12)[4:8] == b'IEND')
    except (OSError, struct.error):
        return False


def require_free_space(path):
    """Stop before consuming the user's remaining local disk space."""
    minimum = float(os.environ.get("OWIW_MIN_FREE_GB", "5"))
    if not math.isfinite(minimum) or minimum < 0:
        raise ValueError("OWIW_MIN_FREE_GB must be a finite nonnegative number")
    free = shutil.disk_usage(path).free / 1024**3
    if free < minimum:
        raise RuntimeError(f"Storage limit: {free:.2f} GiB free; need at least {minimum:.2f} GiB. Render checkpoints preserved.")
    return free


def configure_local_onnx(runtime):
    """Explicitly opt out of ONNX Runtime telemetry before creating a session."""
    runtime.disable_telemetry_events()
