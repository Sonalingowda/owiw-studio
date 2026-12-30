import sys, tempfile, unittest
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline_utils import signature, valid_png

class Checkpoints(unittest.TestCase):
    def test_frame(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'frame.png'
            self.assertFalse(valid_png(p, 9, 16))
            Image.new('RGB',(9,16)).save(p)
            self.assertTrue(valid_png(p,9,16))
            self.assertFalse(valid_png(p,16,9))
            p.write_bytes(p.read_bytes()[:-8])
            self.assertFalse(valid_png(p,9,16))
    def test_signature(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/'scene.py'
            p.write_text('scene A')
            a=signature([p],{'fps':30})
            self.assertEqual(a,signature([p],{'fps':30}))
            self.assertNotEqual(a,signature([p],{'fps':12}))
            p.write_text('scene B')
            self.assertNotEqual(a,signature([p],{'fps':30}))
if __name__=='__main__': unittest.main()
