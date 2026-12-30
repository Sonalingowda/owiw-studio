"""Town shaders and background geometry must invalidate old rendered shots."""
import sys, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from script.cache import shot_key

class TownCacheTests(unittest.TestCase):
    def test_town_sources_invalidate_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            for module in ('hero.py','bright.py'):
                with self.subTest(module=module):
                    p=root/module
                    p.write_text('before')
                    key=shot_key({'say':'test'},root=root)
                    p.write_text('after')
                    self.assertNotEqual(key,shot_key({'say':'test'},root=root))

    def test_cinematic_glow_invalidates(self):
        with patch.dict('os.environ', {'OWIW_CINEMATIC_GLOW':'0'}):
            a=shot_key({'say':'test'})
        with patch.dict('os.environ', {'OWIW_CINEMATIC_GLOW':'1'}):
            self.assertNotEqual(a,shot_key({'say':'test'}))

if __name__=='__main__':
    unittest.main()
