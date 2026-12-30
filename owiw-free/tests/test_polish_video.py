import pathlib, sys, tempfile, unittest, subprocess, shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from polish_video import boundaries, audio_hash, probe, polish

class PolishTests(unittest.TestCase):
    def test_cuts_aligned_and_unique(self):
        self.assertEqual(boundaries(2,[0,.5,.5001,1.001,2,3,-1]),[0,12,24,48])
    def test_exact_part_two_frame_count(self):
        self.assertEqual(boundaries(62.166667,[8.833333,20.583333])[-1],1492)
    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg required')
    def test_stream_copy_audio_and_durations(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=pathlib.Path(tmp)/'in.mp4',pathlib.Path(tmp)/'out.mp4'
            subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','testsrc2=size=180x320:rate=24:duration=1.5','-f','lavfi','-i','anullsrc=r=24000:cl=mono','-t','1.5','-c:v','libx264','-c:a','aac','-pix_fmt','yuv420p',str(a)],check=True)
            polish(a,b,[.75],workers=1,width=540,threads=1)
            self.assertEqual(audio_hash(a),audio_hash(b))
            video=next(s for s in probe(b)['streams'] if s['codec_type']=='video')
            self.assertEqual((video['width'],video['height'],int(video['nb_frames'])),(540,960,36))
            self.assertLess(abs(float(video['duration'])-1.5),.002)

if __name__=='__main__':unittest.main()
