import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build import caption_phrase
class Captions(unittest.TestCase):
    def test_phrase_and_timing(self):
        line='She chose her past. He inherited his future.'
        self.assertEqual(caption_phrase(line,0,.2,2),'')
        self.assertEqual(caption_phrase(line,.2,.2,2),'She chose her past.')
        self.assertEqual(caption_phrase(line,2.1,.2,2),'He inherited his future.')
        self.assertEqual(caption_phrase(line,2.3,.2,2),'')
        self.assertEqual(caption_phrase('',0,0,0),'')
