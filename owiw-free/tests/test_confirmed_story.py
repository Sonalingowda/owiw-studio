import json,pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]/'stories/town_erases_past'
class ConfirmedStory(unittest.TestCase):
 def load(self,n):
  return json.loads((ROOT/f'part{n}.json').read_text()),json.loads((ROOT/f'part{n}.timing.json').read_text())
 def test_durations(self):
  for n in (1,2):
   s,t=self.load(n); self.assertEqual(s['part'],n);self.assertEqual(sum(t),60);self.assertEqual(len(t),len(s['shots']))
 def test_hook(self):
  s,_=self.load(1);self.assertTrue(s['shots'][0]['say'].startswith('Our world is weird.'))
 def test_no_early_reveal(self):
  s,_=self.load(1);self.assertTrue(not {'dam_repair','restore_reveal','hero_payoff'}&{x['action'] for x in s['shots']})
  self.assertTrue(s['black_cut']);self.assertIn('Part 2',s['shots'][-1]['say'])
 def test_resolution(self):
  s,_=self.load(2);self.assertEqual(s['shots'][0]['action'],'recap_wave');self.assertEqual(s['shots'][-1]['action'],'hero_payoff');self.assertEqual(s['end_text'],'Not every mistake belongs in the past.')
 def test_timing_review(self):
  s,t=self.load(2); self.assertGreater(len(s['shots'][-1]['say'].split())/t[-1]*60,240)  # flagged as a performance constraint
if __name__=='__main__':unittest.main()
