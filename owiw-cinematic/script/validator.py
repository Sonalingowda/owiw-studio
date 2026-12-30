"""Technical validation for compiled OWIW scripts; story genre and character relationships are author choices."""
from __future__ import annotations

from .parser import ACTIONS, CHARACTERS, LOCATIONS, ScriptError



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
        for a in shot.get("actors", []):
            action = str(a.get("act", "")).lower()
            if action not in ACTIONS:
                errors.append(f"shot {i}: unknown action '{action}'. Valid actions: {', '.join(ACTIONS)}")
            if action and str(a.get("who", "")).lower() not in CHARACTERS:
                errors.append(f"shot {i}: unknown character '{a.get('who')}'. Valid characters: {', '.join(CHARACTERS)}")
    return errors


def validate_file(path: str) -> tuple[dict | None, list[str]]:
    from .parser import parse_text
    text = open(path, encoding="utf-8").read()
    try:
        story = parse_text(text)
    except (OSError, ScriptError) as exc:
        return None, [str(exc)]
    return story, validate_story(story, text)
