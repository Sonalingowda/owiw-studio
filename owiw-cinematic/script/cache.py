"""Deterministic per-shot cache fingerprints."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path

MODULES = ("show.py", "cast.py", "avatar_niko.py", "motion.py", "world.py", "hero.py", "bright.py", "stage.py", "footprints.py", "sets.py", "grade.py", "script/parser.py")


def shot_key(shot: dict, render_env: dict | None = None, root: str | Path | None = None) -> str:
    base = Path(root or Path(__file__).resolve().parents[1])
    code = []
    for module in MODULES:
        p = base / module
        if p.exists():
            code.append((module, hashlib.md5(p.read_bytes()).hexdigest()))
    payload = {"shot": shot, "modules": code, "env": {**(render_env or {}), "cinematic_glow": os.environ.get("OWIW_CINEMATIC_GLOW", "0")}}
    return hashlib.md5(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
