import subprocess, sys, tempfile, unittest
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from make import integrated_loudness, normalize_audio, model, MODEL_SHA256, sha256_file
from unittest.mock import patch
import hashlib, io, ssl, os

class MakePreviewTests(unittest.TestCase):
    def test_secure_model_download_and_checksum(self):
        name = "fixture.bin"
        payload = b"test model fixture"
        digest = hashlib.sha256(payload).hexdigest()
        with tempfile.TemporaryDirectory() as td, patch.dict(os.environ, {"OWIW_MODEL_DIR": td}), patch.dict(MODEL_SHA256, {name: digest}):
            with patch("urllib.request.urlopen", return_value=io.BytesIO(payload)) as request:
                p = model(name)
                context = request.call_args.kwargs["context"]
                self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
                self.assertTrue(context.check_hostname)
                self.assertEqual(sha256_file(p), digest)
            with patch("urllib.request.urlopen") as request:
                self.assertEqual(model(name), p)
                request.assert_not_called()
            Path(p).unlink()
            with patch("urllib.request.urlopen", return_value=io.BytesIO(b"wrong")):
                with self.assertRaisesRegex(RuntimeError, "checksum mismatch"):
                    model(name)
            self.assertFalse(Path(p).exists())
            self.assertEqual(list(Path(td).iterdir()), [])

    def test_existing_story_can_be_checked(self):
        p=subprocess.run([sys.executable,str(ROOT/"make.py"),str(ROOT/"stories/erases_part1.json"),"--check-only"],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn("14 shots",p.stdout)

    def test_loudness_of_non_music_test_signal(self):
        # Deterministic speech-like amplitude envelope, test fixture only.
        sr=24000; t=np.arange(3*sr)/sr
        x=.07*np.sin(2*np.pi*213*t)*(.4+.6*np.sin(np.pi*2*t)**2)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"input.wav"; sf.write(p,x,sr)
            normalize_audio(p)
            y,rate=sf.read(p)
            self.assertEqual(rate,sr)
            self.assertEqual(len(y),len(x))
            self.assertTrue(-16<=float(integrated_loudness(p)["input_i"])<=-13)

if __name__=="__main__": unittest.main()
