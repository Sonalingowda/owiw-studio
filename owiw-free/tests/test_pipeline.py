import json, pathlib, sys, tempfile, unittest, wave
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from production import validate
class Pipeline(unittest.TestCase):
 def setUp(self):
  self.root=pathlib.Path(__file__).resolve().parents[1];self.story=json.loads((self.root/'stories/wasted_hours.json').read_text());self.d=json.loads((self.root/'assets/narration/wasted_hours.timing.json').read_text());self.wav=self.root/'assets/narration/wasted_hours.wav'
 def test_valid(self):
  self.assertEqual(validate(self.story,self.d,self.wav,24)['native_frames'],566)
 def test_bad_duration(self):
  with self.assertRaises(ValueError): validate(self.story,[1]*6,self.wav,24)
 def test_bad_action(self):
  self.story['shots'][0]['action']='teleport'
  with self.assertRaises(ValueError): validate(self.story,self.d,self.wav,24)
 def test_invalid_character(self):
  self.story['shots'][0]['cast']={'nonexistent':'happy'}
  with self.assertRaises(ValueError): validate(self.story,self.d,self.wav,24)
 def test_missing_shot(self):
  with self.assertRaises(ValueError): validate(self.story,self.d[:5],self.wav,24)
if __name__=='__main__': unittest.main()
