"""Compile the small, human-editable OWIW script format into scene JSON.

Format: blank lines separate shots.  Narration is ``NIKO: ...`` or an untagged
line.  Directions are ``[action] actors | location | camera``.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import Path

ACTIONS = (
    "walk", "run", "talk", "sit", "stand", "hug", "laugh", "cry", "point",
    "wave", "look", "hold", "write", "cheer", "fall", "shrug", "nod", "lean",
    "kneel", "read", "eat", "drink", "phone",
)
CHARACTERS = ("niko", "ziggy", "dex", "mimi", "grandpa", "null", "girl", "res", "resident")
LOCATIONS = (
    "town square", "residential street", "school", "supermarket", "forest", "lab",
    "carnival", "clinic", "bakery", "lake ferry", "bus stop", "shop", "house",
)
LOCATION_TO_SET = {
    "town square": "street", "residential street": "street", "school": "street",
    "supermarket": "shop", "forest": "street", "lab": "shop", "carnival": "street",
    "clinic": "home", "bakery": "shop", "lake ferry": "street", "bus stop": "street",
    "shop": "shop", "house": "home",
}
_DIRECTION = re.compile(r"^\[([^\]]+)\]\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*$")


class ScriptError(ValueError):
    pass


def _norm(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().lower())


def _actors(value: str) -> list[str]:
    value = re.sub(r"\s+and\s+", ",", value, flags=re.I)
    return [_norm(x) for x in value.split(",") if x.strip()]


def _parse_block(lines: list[str], number: int) -> dict:
    narration: list[str] = []
    directions: list[dict] = []
    for line_no, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = _DIRECTION.match(line)
        if match:
            action, actor_text, location, camera = (_norm(x) for x in match.groups())
            if action not in ACTIONS:
                valid = ", ".join(ACTIONS)
                raise ScriptError(f"shot {number}: unknown action '{action}'. Valid actions: {valid}")
            directions.append({"action": action, "actors": _actors(actor_text),
                               "location": location, "camera": camera or "medium"})
        elif re.match(r"^niko\s*:", line, re.I):
            narration.append(re.sub(r"^niko\s*:\s*", "", line, flags=re.I))
        else:
            narration.append(line)
    if not narration:
        raise ScriptError(f"shot {number}: missing narration")
    say = " ".join(narration).strip()
    first = directions[0] if directions else {"action": "stand", "actors": ["niko"],
                                               "location": "town square", "camera": "medium"}
    shot = {
        "id": f"shot-{number:03d}",
        "seconds": max(1.5, math.ceil(len(say.split()) / 2.6 * 100) / 100),
        "say": say,
        "mood": {"run": "danger", "cry": "soft", "cheer": "joy", "laugh": "joy", "fall": "shock"}.get(first["action"], "calm"),
        "set": LOCATION_TO_SET.get(first["location"], "street"),
        "location": first["location"],
        "action": first["action"],
        "camera": first["camera"],
        "cam": {"from": [0, -9, 2.7], "look": [0, 0, 1.8], "lens": 35},
        "actors": [],
        "cast": {},
    }
    for direction in directions:
        if _norm(direction["location"]) != first["location"]:
            raise ScriptError(f"shot {number}: multiple locations in one shot are not supported")
        for actor in direction["actors"]:
            shot["actors"].append({"who": actor, "act": direction["action"], "at": [0, 0, 0], "face": 0.0})
            shot["cast"][actor] = "neutral"
    if not shot["actors"]:
        shot["actors"] = [{"who": "niko", "act": "stand", "at": [0, 0, 0], "face": 0.0}]
        shot["cast"]["niko"] = "neutral"
    # Stable blocking rather than overlapping cast at the origin. The current
    # text compiler stages every location in the existing town square.
    for i, actor in enumerate(shot["actors"]):
        x = (i - (len(shot["actors"]) - 1) / 2) * 1.65
        actor["at"] = [x, 0, 0]
        if actor["act"] in ("walk", "run"):
            actor["at"][1] = 2
            actor["to"] = [x, -2, 0]
        actor["expr"] = {"cheer": "happy", "laugh": "happy", "cry": "sad", "fall": "shock"}.get(actor["act"], "neutral")
    if first["action"] in ("walk", "run"):
        shot["cam"] = {"from": [0, -10, 2.7], "look": [0, 0, 1.8], "lens": 30}
    if len(shot["actors"]) > 2:
        shot["cam"]["lens"] = 24
    return shot


def parse_text(text: str, *, title: str = "OWIW episode") -> dict:
    blocks = [x.splitlines() for x in re.split(r"\n\s*\n", text.strip()) if x.strip()]
    if not blocks:
        raise ScriptError("script has no shots")
    shots = [_parse_block(block, i) for i, block in enumerate(blocks, 1)]
    return {"title": title, "part": 1, "format": "owiw-script-v1", "shots": shots}


def write_story(text_path: str | Path, output_dir: str | Path = "stories") -> Path:
    source = Path(text_path)
    story = parse_text(source.read_text(encoding="utf-8"), title=source.stem.replace("_", " ").title())
    out = Path(output_dir) / f"{source.stem}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(story, indent=2) + "\n", encoding="utf-8")
    return out

