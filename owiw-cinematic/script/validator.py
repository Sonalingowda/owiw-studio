"""Static safety and continuity checks for compiled OWIW scripts."""
from __future__ import annotations

import re
from .parser import ACTIONS, CHARACTERS, LOCATIONS, ScriptError

AGE = re.compile(r"\b(?:\d{1,2}\s*[-–—]\s*\d{1,2}|\d{1,2}\s+(?:years?|yrs?)(?:\s*old)?|\d{1,2}\s*yo)\b", re.I)
ROMANCE = re.compile(r"\b(?:romance|romantic|date|dating|kiss(?:ed|es|ing)?|boyfriend|girlfriend|lover|love interest|marry|married|flirt)\b", re.I)


def validate_story(story: dict, source_text: str = "") -> list[str]:
    errors: list[str] = []
    for i, shot in enumerate(story.get("shots", []), 1):
        say = shot.get("say", "")
        if not say.strip():
            errors.append(f"shot {i}: missing narration")
        if len(say.split()) > float(shot.get("seconds", 0)) * 2.6 + 0.01:
            errors.append(f"shot {i}: narration is too long for {shot.get('seconds')} seconds (~2.6 words/sec)")
        location = str(shot.get("location", "")).lower()
        if location not in LOCATIONS:
            errors.append(f"shot {i}: unknown location '{location}'. Valid locations: {', '.join(LOCATIONS)}")
        actors = []
        for a in shot.get("actors", []):
            actors.append(str(a.get("who", "")).lower())
            action = str(a.get("act", "")).lower()
            if action not in ACTIONS:
                errors.append(f"shot {i}: unknown action '{action}'. Valid actions: {', '.join(ACTIONS)}")
            if action and str(a.get("who", "")).lower() not in CHARACTERS:
                errors.append(f"shot {i}: unknown character '{a.get('who')}'. Valid characters: {', '.join(CHARACTERS)}")
        if AGE.search(say) and ("niko" in say.lower() or "niko" in actors):
            errors.append(f"shot {i}: age reference for Niko is not allowed")
        if ROMANCE.search(say) and ("niko" in say.lower() or "niko" in actors):
            errors.append(f"shot {i}: romance involving Niko is not allowed")
    if source_text and AGE.search(source_text) and re.search(r"\bniko\b", source_text, re.I):
        if not any("age reference for Niko" in e for e in errors):
            errors.append("script: age reference for Niko is not allowed")
    if source_text and ROMANCE.search(source_text) and re.search(r"\bniko\b", source_text, re.I):
        if not any("romance involving Niko" in e for e in errors):
            errors.append("script: romance involving Niko is not allowed")
    return errors


def validate_file(path: str) -> tuple[dict | None, list[str]]:
    from .parser import parse_text
    text = open(path, encoding="utf-8").read()
    try:
        story = parse_text(text)
    except (OSError, ScriptError) as exc:
        return None, [str(exc)]
    return story, validate_story(story, text)
