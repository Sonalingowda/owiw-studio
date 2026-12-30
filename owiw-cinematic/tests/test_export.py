"""Synthetic fixtures exercise export; they are never an episode or a delivered preview."""
import tempfile,unittest,sys,shutil
from pathlib import Path
from PIL import Image
import numpy as np,soundfile as sf
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from export_video import shot_plan,stream_export
class Export(unittest.TestCase):
    def test_plan(self):
        self.assertEqual(shot_plan([2,3],12,1,5,10),[(1,4,10,36)])
        with self.assertRaises(ValueError): shot_plan([2],12,0,1,25)
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg unavailable')
    def test_real_encoding_and_missing_frame_refusal(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); story={'shots':[{'say':'Test', 'mood':'calm'}]};audio=root/'audio.wav'
            sf.write(audio,np.zeros(6000),24000)
            for i in range(1,4):
                Image.new('RGB',(36,64),(i*40,50,90)).save(root/f's00_{i:04d}.png')
            out=root/'test.mp4'
            stream_export(story,[.25],[[0,.2]],root,audio,out,12,output_size=(36,64),source_size=(36,64))
            self.assertTrue(out.exists())
            before=out.read_bytes();(root/'s00_0002.png').unlink()
            with self.assertRaises(ValueError): stream_export(story,[.25],[[0,.2]],root,audio,out,12,output_size=(36,64),source_size=(36,64))
            self.assertEqual(out.read_bytes(),before)
if __name__=='__main__':unittest.main()
