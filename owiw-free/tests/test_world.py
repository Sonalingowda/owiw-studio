import pathlib,sys,unittest,math
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from world_layout import LANDMARKS,crowd_slots,environment_for
from production import validate_structure
class World(unittest.TestCase):
 def test_slots(self):
  for action in ('countdown','restore_reveal'):
   slots=crowd_slots(action);self.assertEqual(len(set(slots)),8)
   self.assertTrue(all(math.dist(a[:3],b[:3])>=.85-1e-6 for i,a in enumerate(slots) for b in slots[i+1:]))
 def test_presets(self):
  self.assertEqual(environment_for({'action':'bell_mishap'}),'day')
  self.assertEqual(environment_for({'action':'countdown'}),'night')
  story={'title':'test','shots':[{'set':'square','action':'countdown','say':'Hello','cast':{'niko':'neutral'},'environment':'storm'}]}
  validate_structure(story)
  story['shots'][0]['environment']='bad'
  with self.assertRaises(ValueError):validate_structure(story)
 def test_action_pair(self):
  with self.assertRaises(ValueError):validate_structure({'title':'x','shots':[{'set':'dam','action':'countdown','say':'x','cast':{'niko':'neutral'}}]})
 def test_map(self):
  self.assertEqual(LANDMARKS['clock'],(0,4,0));self.assertEqual(LANDMARKS['statue'],(4,5,.6))
