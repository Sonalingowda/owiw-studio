"""The production launcher must not inherit noisy draft render settings."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parents[1]


class TicketLauncherTest(unittest.TestCase):
    def test_final_quality_overrides_stale_preview_switches(self):
        with tempfile.TemporaryDirectory() as td:
            stub = Path(td) / 'python-stub'
            stub.write_text(
                '#!' + sys.executable + '\n'
                'import json, os, sys\n'
                'print(json.dumps({"args": sys.argv[1:], "env": '
                '{k: v for k, v in os.environ.items() if k.startswith("OWIW_")}}))\n'
            )
            stub.chmod(0o700)
            env = {k: v for k, v in os.environ.items() if not k.startswith('OWIW_')}
            env.update(OWIW_PYTHON=str(stub), OWIW_ENGINE='BLENDER_EEVEE',
                       OWIW_DENOISE='0', OWIW_FAST_CPU='1')
            result = subprocess.run(['bash', str(HERE / 'render_ticket_episode.sh')],
                                    env=env, check=True, capture_output=True, text=True)
            runs = [json.loads(line) for line in result.stdout.splitlines()
                    if line.startswith('{')]
            self.assertEqual(len(runs), 2)
            for n, run in enumerate(runs, 1):
                self.assertEqual(run['args'], ['build.py', f'stories/town_chooses_2027_part{n}.json'])
                flags = run['env']
                for key, value in dict(OWIW_ENGINE='CYCLES', OWIW_DENOISE='1',
                                       OWIW_W='1080', OWIW_H='1920', OWIW_FPS='30',
                                       OWIW_SAMPLES='128', OWIW_KEEP_FRAMES='0',
                                       OWIW_MIN_FREE_GB='5').items():
                    self.assertEqual(flags[key], value)
                self.assertNotIn('OWIW_FAST_CPU', flags)


if __name__ == '__main__':
    unittest.main()
