import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from review_cut_motion import collect_frames, encode


class CutReviewTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for shot in range(2):
            for frame in range(1, 3):
                Image.new('RGB', (36, 64), (shot * 100, frame * 50, 10)).save(
                    self.root / f's{shot:02d}_{frame:04d}.png')

    def test_order_and_missing_frame(self):
        paths = collect_frames(self.root, [2, 2], 36, 64)
        self.assertEqual([p.name for p in paths],
                         ['s00_0001.png', 's00_0002.png', 's01_0001.png', 's01_0002.png'])
        paths[-1].unlink()
        with self.assertRaisesRegex(ValueError, 'Missing'):
            collect_frames(self.root, [2, 2], 36, 64)

    def test_duplicate_fails(self):
        shutil.copyfile(self.root/'s00_0001.png', self.root/'s01_0002.png')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            collect_frames(self.root, [2, 2], 36, 64)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'FFmpeg required')
    def test_real_encode(self):
        output = self.root/'review.mp4'
        encode(self.root, output, [2, 2], 36, 64, 24)
        self.assertTrue(output.is_file())


if __name__ == '__main__':
    unittest.main()
