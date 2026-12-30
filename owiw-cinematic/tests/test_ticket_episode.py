import json,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
from ticket_episode import P1,P2
from engine_api import canonical,FILES
class TicketEpisodeTests(unittest.TestCase):
    def test_saved_scripts_match_locked_source(self):
        for n,expected in enumerate((P1,P2),1):
            obj=json.loads((HERE/'stories'/f'town_chooses_2027_part{n}.json').read_text())
            self.assertEqual(obj['shots'],expected)
            self.assertEqual(obj['part'],n)
        self.assertEqual((len(P1),len(P2)),(13,16))
        self.assertEqual(P1[1]['say'],"Obviously, I wrote my girlfriend's name. We'd been together for five years.")
        self.assertEqual(P2[-2]['say'],'I hope you understand.')
        self.assertEqual(P2[-1]['say'],'')
        self.assertEqual(P2[-1]['card'],'She chose her past. He inherited his future.')
        self.assertTrue(P2[-1]['final_silent'])
        self.assertEqual(P1[-1]['blackout'],.01)
    def test_default_episode_is_golden_ticket_story(self):
        self.assertIn('golden ticket',canonical())
        self.assertIn('town_chooses_2027_part1.json',str(FILES[0]))
