import unittest,json,copy,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scene_compiler import compile_script,EXAMPLE,parse
from engine_api import plan,canonical,PRESETS,FILES
class CompilerTests(unittest.TestCase):
    def test_exact_narration_and_continuity(self):
        title,parts=parse(EXAMPLE,'single')
        compiled=compile_script(EXAMPLE,'single',30)[0]
        self.assertEqual(title,compiled['title'])
        self.assertEqual([s['say'] for s in compiled['shots']],[n for n,_ in parts[0]])
        self.assertEqual(compiled['shots'][0]['actors'][0]['to'],compiled['shots'][3]['actors'][0]['at'])
        self.assertAlmostEqual(sum(s['seconds'] for s in compiled['shots']),30,places=2)
        self.assertEqual(compiled['shots'][0]['actors'][0]['footprint'],'blue')
        self.assertTrue(compiled['shots'][4]['tracks'][0]['static'])
    def test_two_part_and_unsupported(self):
        script='PART 1\nNiko walked through the square.\nNiko looked down in fear.\nNiko walked with blue footprints.\nPART 2\nNiko ran through the square.\nNiko looked up in fear.\nThe crowd celebrated.'
        out=compile_script(script,'two_part',10);self.assertEqual(len(out),2)
        self.assertEqual(out[0]['shots'][2]['actors'][0]['to'],out[1]['shots'][0]['actors'][0]['at'])
        for s in ('A spaceship flies into a school.', 'Narration: test\nVisual: launch a rocket', 'Narration: test'):
            with self.assertRaises(ValueError):compile_script(s,'single',30)
    def test_approved_program_untouched(self):
        p=dict(request_id='locked',script=canonical(),episode_mode='two_part',presets=PRESETS,settings=dict(duration_seconds=60,aspect_ratio='9:16',narration_speed=1.,narration_delivery='storytelling'))
        self.assertEqual(plan(p),[json.loads(f.read_text()) for f in FILES])
if __name__=='__main__':unittest.main()
