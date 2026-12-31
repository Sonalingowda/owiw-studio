import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import build
from narration_bundle import read_bundle, write_metadata


class NarrationBundleTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / 'source'
        self.source.mkdir()
        self.story = {'shots': [{'say': 'Original script line.'}, {'say': '', 'final_silent': True}]}
        self.config = dict(voice=build.VOICE, pitch=build.PITCH, fps=build.FPS, rate=build.SR)
        signal = np.sin(np.arange(build.SR * 2) * .02) * .1
        sf.write(self.source / 'audio.wav', signal, build.SR)
        self.meta = write_metadata(self.source, self.story, [1., 1.], [[.05, .8], [0, 0]], **self.config)

    def test_exact_validated_bundle_import_never_calls_synthesis(self):
        story_path = self.root / 'story.json'
        story_path.write_text(json.dumps(self.story))
        with patch('sys.argv', ['build.py', str(story_path), '--audio-only', '--narration-dir', str(self.source)]), \
                patch.dict(os.environ, {'OWIW_WORK_ROOT': str(self.root / 'work'), 'OWIW_MIN_FREE_GB': '0'}), \
                patch.object(build, 'narrate', side_effect=AssertionError('TTS must not run')):
            build.main()
        result = self.root / 'work' / 'story'
        self.assertEqual(read_bundle(result, self.story, **self.config), self.meta)

    def test_other_story_refused(self):
        with self.assertRaisesRegex(ValueError, 'story_sha256'):
            read_bundle(self.source, {'shots':[{'say':'different'}]}, **self.config)

    def test_audio_modification_refused(self):
        with open(self.source / 'audio.wav', 'ab') as f:
            f.write(b'changed')
        with self.assertRaisesRegex(ValueError, 'checksum'):
            read_bundle(self.source, self.story, **self.config)

    def test_invalid_span_refused(self):
        self.meta['speech_spans'][0] = [.8,.8]
        (self.source / 'narration.json').write_text(json.dumps(self.meta))
        with self.assertRaisesRegex(ValueError, 'Speech span'):
            read_bundle(self.source, self.story, **self.config)


if __name__ == '__main__':
    unittest.main()
