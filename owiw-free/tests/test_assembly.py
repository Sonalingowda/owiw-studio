import pathlib,sys,tempfile,unittest,wave
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from assemble_narration import assemble
from production import validate_structure
class Audio(unittest.TestCase):
 def test_assemble_and_refuse_speedup(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);a=p/'a.wav'
   with wave.open(str(a),'wb') as w:w.setparams((1,2,24000,0,'NONE','not compressed'));w.writeframes(bytes(24000))
   story={'shots':[{'narration':{'pause_before':.1,'pause_after':.1}}]}
   out=p/'out.wav';assemble(story,[1],[a],out)
   with wave.open(str(out),'rb') as r:self.assertEqual(r.getnframes(),24000)
   with self.assertRaises(ValueError):assemble(story,[.3],[a],out)
 def test_structure_rejects_future_action(self):
  with self.assertRaises(ValueError):validate_structure({'title':'test','shots':[{'set':'street','action':'wormhole','say':'test','cast':{'niko':'neutral'}}]})
if __name__=='__main__': unittest.main()
