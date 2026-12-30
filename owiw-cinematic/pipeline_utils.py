"""Pure helpers for checkpoints (usable without Blender or Kokoro)."""
import hashlib
import json
import struct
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
