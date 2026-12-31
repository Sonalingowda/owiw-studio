import json,sys,unittest,hashlib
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

    def test_unchanged_dialogue_from_approved_commit(self):
        expected=['768baa874d2a5647db5847dec98f7a1b0f5d1b859d8cccdf34501dda5f31066c', '0e94fd7366af0cc164a0eff2e30859f9bbaaf5e4a8245162fdcf7e2e5addd85e']
        for shots,digest in zip((P1,P2),expected):
            actual=hashlib.sha256(json.dumps([s["say"] for s in shots],ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
            self.assertEqual(actual,digest)
