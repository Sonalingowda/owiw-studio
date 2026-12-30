import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from script.parser import ACTIONS


class ActionLibraryTests(unittest.TestCase):
    def test_every_public_action_is_declared(self):
        expected = {"walk", "run", "talk", "sit", "stand", "hug", "laugh", "cry", "point", "wave",
                    "look", "hold", "write", "cheer", "fall", "shrug", "nod", "lean", "kneel", "read",
                    "eat", "drink", "phone"}
        self.assertEqual(set(ACTIONS), expected)

    def test_pose_has_a_branch_for_each_public_action(self):
        source = (Path(__file__).resolve().parents[1] / "show.py").read_text()
        tree = ast.parse(source)
        pose = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == "pose")
        rendered = ast.get_source_segment(source, pose)
        for action in ACTIONS:
            with self.subTest(action=action):
                self.assertIn(action, rendered)


if __name__ == "__main__": unittest.main()
