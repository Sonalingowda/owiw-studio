import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from script.parser import ScriptError, parse_text, write_story
from script.validator import validate_story


class ScriptCompilerTests(unittest.TestCase):
    def test_parser_round_trip(self):
        text = "NIKO: The lights are moving.\n[walk] niko, ziggy | town square | wide\n\n[look] niko | shop | close\nI should investigate."
        story = parse_text(text)
        self.assertEqual(len(story["shots"]), 2)
        self.assertEqual(story["shots"][0]["action"], "walk")
        self.assertEqual(story["shots"][0]["location"], "town square")
        with tempfile.TemporaryDirectory() as td:
            source = Path(td) / "story.txt"
            source.write_text(text)
            out = write_story(source, Path(td) / "stories")
            self.assertEqual(json.loads(out.read_text())["shots"], story["shots"])

    def test_unknown_action_fails_with_allowlist(self):
        with self.assertRaisesRegex(ScriptError, r"unknown action 'teleport'.*walk.*phone"):
            parse_text("[teleport] niko | town square | wide\nNIKO: No.")

    def test_validator_accepts_relationships_and_story_specific_age(self):
        text = "[write] niko | town square | medium\nNIKO: I wrote my girlfriend's name. We had been together for 5 years."
        story = parse_text(text)
        self.assertEqual(validate_story(story, text), [])
        text = "NIKO: At 25 years old, Niko rang in the new year with his girlfriend."
        self.assertEqual(validate_story(parse_text(text), text), [])

    def test_validator_still_rejects_invalid_technical_fields(self):
        story = parse_text("NIKO: Hello.")
        story["shots"][0]["say"] = ""
        self.assertTrue(any("missing narration" in e for e in validate_story(story)))
        story["shots"][0]["say"] = "A very long narration that does not fit."
        story["shots"][0]["seconds"] = 1
        self.assertTrue(any("too long" in e for e in validate_story(story)))

    def test_validator_reports_unknown_location_and_character(self):
        story = parse_text("[stand] niko | town square | medium\nNIKO: Hello.")
        story["shots"][0]["location"] = "moon base"
        story["shots"][0]["actors"][0]["who"] = "stranger"
        errors = validate_story(story)
        self.assertTrue(any("unknown location" in e for e in errors))
        self.assertTrue(any("unknown character" in e for e in errors))

    def test_cache_key_changes_only_changed_shot(self):
        from script.cache import shot_key
        story = parse_text("NIKO: First.\n\nNIKO: Second.")
        keys = [shot_key(s, {"preview": True}) for s in story["shots"]]
        story["shots"][1]["say"] = "Second changed."
        changed = [shot_key(s, {"preview": True}) for s in story["shots"]]
        self.assertEqual(keys[0], changed[0])
        self.assertNotEqual(keys[1], changed[1])


if __name__ == "__main__":
    unittest.main()
