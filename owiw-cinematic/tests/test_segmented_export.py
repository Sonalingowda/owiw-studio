import sys,tempfile,unittest,shutil
from pathlib import Path
from PIL import Image
import numpy as np,soundfile as sf
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from segmented_export import encode_shot,join_shots
from export_video import verify_mp4
@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg unavailable')
class Segments(unittest.TestCase):
    def test_verified_shots_then_release_and_join(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2]) as td:
            root=Path(td);size=(36,64);fps=12;shot={'say':'','mood':'calm'}
            counts=[3,4];paths=[]
            for i,n in enumerate(counts):
                for k in range(n):
                    Image.new('RGB',size,(i*70,k*20,100)).save(root/f's{i:02}_{k+1:04}.png')
                dest=root/f'shot{i}.mp4';paths.append(dest)
                encode_shot(shot,i,n,(0,0),root,dest,fps,size)
                self.assertFalse(list(root.glob(f's{i:02}_*.png')))
            sf.write(root/'audio.wav',np.zeros(14000),24000)
            out=root/'out.mp4';join_shots(paths,counts,root/'audio.wav',out,fps,size)
            verify_mp4(out,*size,fps,7)
    def test_missing_frame_preserves_other_frames(self):
        with tempfile.TemporaryDirectory(dir=Path(__file__).resolve().parents[2]) as td:
            root=Path(td);p=root/'s00_0001.png';Image.new('RGB',(36,64)).save(p)
            with self.assertRaises(ValueError):encode_shot({'say':''},0,2,(0,0),root,root/'shot.mp4',12,(36,64))
            self.assertTrue(p.exists());self.assertFalse((root/'shot.mp4').exists())
