"""Convert an OWIW compiled story into a Town Story Engine clip.

This is a deterministic bridge, not a second renderer. It preserves the compiled
OWIW narration and shot order, maps stable OWIW character IDs to the vendored
engine's bundled R6 catalogue, and emits the engine's plan.json/story.py inputs.
Generated clips belong under vendor/town-story-engine/bounce/clips/ (ignored).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path


HERE = Path(__file__).resolve().parent
VENDOR = HERE / "vendor" / "town-story-engine"
CLIPS = VENDOR / "bounce" / "clips"

# These are explicit provisional mappings until approved OWIW source models are
# supplied. They use only bundled upstream assets and never alter OWIW cast.py.
CAST = {
    "niko": "principal",   # black-jacket silhouette
    "girl": "lily",        # Mara placeholder slot: female bundled avatar
    "mara": "lily",
    "res": "remy",
    "grandpa": "gary",     # sweeper: older bundled avatar
    "ex": "kai",           # yellow-hoodie identity slot
}
SETS = {"street": "school_front", "home": "driveway", "shop": "park"}


def words(text: str) -> list[str]:
    return [w for w in re.sub(r"\[[^]]+\]", "", text).split() if w]


def clean_text(text: str) -> str:
    # Technical camera directives are not spoken dialogue.
    return re.sub(r"\s*\[[^]]+\]\s*[^\[]*\b(?:pov|camera)\b", " ", text, flags=re.I).strip()


def _at_word(word_index: int) -> str:
    return f"w{max(0, word_index)}"


def _actions(shot: dict, duration: float) -> list[dict]:
    actors = shot.get("actors", [])
    out: list[dict] = []
    for n, actor in enumerate(actors):
        who = actor["who"]
        verb = actor.get("act", shot.get("action", "look"))
        item = None
        if verb in {"hold", "write"}:
            item = "ticket"
        elif verb == "phone":
            item = "phone"
        if verb == "walk":
            out.append({"who": who, "do": "walk", "to": [(-2.5 if n == 0 else 2.5), 0.5], "at": "w0"})
        elif verb in {"hold", "write", "phone"}:
            out.append({"who": who, "do": "hold", "item": item, "at": "w0", "until": duration})
        elif verb == "point":
            out.append({"who": who, "do": "point", "xy": [0, -8], "at": "w0"})
        elif verb == "nod":
            out.append({"who": who, "do": "nod", "at": "w0"})
        elif verb == "cheer":
            out.append({"who": who, "do": "pose", "pose": "tada", "at": "w0"})
        elif verb in {"shrug", "lean"}:
            out.append({"who": who, "do": "pose", "pose": "neutral", "at": "w0"})
        elif verb == "talk":
            out.append({"who": who, "do": "face", "face": "neutral", "at": "w0"})
        else:
            out.append({"who": who, "do": "face", "face": "neutral", "at": "w0"})
    return out


def make_clip(story_path: str | Path, audio_dir: str | Path, name: str, *, overwrite: bool = False) -> Path:
    story_path = Path(story_path)
    audio_dir = Path(audio_dir)
    out = CLIPS / name
    if out.exists() and not overwrite:
        raise FileExistsError(f"refusing to overwrite generated clip: {out}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "audio").mkdir(exist_ok=True)
    story = json.loads(story_path.read_text(encoding="utf8"))
    timing = json.loads((audio_dir / "timing.json").read_text(encoding="utf8"))
    narration = json.loads((audio_dir / "narration.json").read_text(encoding="utf8"))
    durations = timing
    if len(durations) != len(story["shots"]):
        raise ValueError("timing/story shot count mismatch")
    total = sum(durations)
    all_words: list[str] = []
    word_times: list[list[float]] = []
    cursor = 0.0
    plan_beats = []
    for shot, duration, span in zip(story["shots"], durations, narration["speech_spans"]):
        text = clean_text(shot["say"])
        ws = words(text)
        all_words.extend(ws)
        start = cursor + float(span[0])
        end = min(cursor + duration, cursor + float(span[1]))
        step = (end - start) / max(1, len(ws))
        word_times.extend([[round(start + i * step, 3), round(start + (i + 1) * step, 3)] for i in range(len(ws))])
        cast = {a["who"]: CAST.get(a["who"], "remy") for a in shot.get("actors", [])}
        places = {}
        for i, who in enumerate(cast):
            places[who] = [(-3.5 + i * 3.5), 0.5, 0]
        plan_beats.append({
            "text": text,
            "set": SETS.get(shot.get("set"), "school_front"),
            "place": places,
            "do": _actions(shot, duration),
            "life": [1, 0],
            "look": "day",
            "shots": [{
                "at": "w0", "on": next(iter(cast), "niko"),
                "size": {"wide": "wide", "close": "close", "close-medium": "close", "medium": "medium"}
                .get(shot.get("camera"), "medium"),
                "height": "chest", "az": 0,
                "follow": shot.get("action") in {"walk", "run"},
            }],
        })
        cursor += duration
    json.dump({"cast": {k: v for k, v in CAST.items()}, "beats": plan_beats}, (out / "plan.json").open("w"), indent=2)
    (out / "script.txt").write_text(" ".join(b["text"] for b in plan_beats), encoding="utf8")
    (out / "story.py").write_text(
        "import os, sys\n"
        "sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools'))\n"
        "import plan_story\n"
        "FPS, SEGMENTS, frames_of, build = plan_story.load(os.path.dirname(os.path.abspath(__file__)))\n",
        encoding="utf8",
    )
    json.dump({"words": all_words, "times": word_times, "duration": total}, (out / "timings.json").open("w"), indent=0)
    shutil.copy2(audio_dir / "audio.wav", out / "audio" / "vo.wav")
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("audio_dir")
    ap.add_argument("name")
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    print(make_clip(a.story, a.audio_dir, a.name, overwrite=a.overwrite))


if __name__ == "__main__":
    main()
