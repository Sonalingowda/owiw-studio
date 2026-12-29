import pathlib,sys,tempfile,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from retime_narration import plan,link_frames,caption_cues
class Retime(unittest.TestCase):
 def test_redistributes(self):
  s={'shots':[{},{}]};d=plan(s,[1,4],[2,1],12,5)
  self.assertAlmostEqual(sum(d),5);self.assertGreater(d[0],1);self.assertEqual(round(d[0]*12),d[0]*12)
 def test_extends_instead_of_truncating(self):
  d=plan({'shots':[{}]},[1],[3],12,1)
  self.assertGreater(sum(d),2.68)
 def test_caption_text_and_speech_bounds(self):
  s={"shots":[{"say":"Our world is weird. Imagine living here."}]}
  cues=caption_cues(s,[{"duration":3,"lead_seconds":.1,"speech_seconds":2.4}])
  self.assertEqual(" ".join(x["text"] for x in cues),s["shots"][0]["say"])
  self.assertEqual(cues[0]["start"],.1);self.assertEqual(cues[-1]["end"],2.5)
 def test_frame_mapping_endpoints(self):
  with tempfile.TemporaryDirectory() as td:
   src=pathlib.Path(td)/'src';dst=pathlib.Path(td)/'dst';src.mkdir()
   for i in range(1,13):(src/f's00_{i:04d}.png').write_text(str(i))
   link_frames(src,dst,[1],[2],12)
   self.assertEqual(len(list(dst.iterdir())),24)
   self.assertEqual((dst/'s00_0001.png').read_text(),'1')
   self.assertEqual((dst/'s00_0024.png').read_text(),'12')
