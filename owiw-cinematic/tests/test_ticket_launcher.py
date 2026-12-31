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
                    if line.startswith('{') and json.loads(line)['args'][0]=='build.py']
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


    def test_existing_narration_root_is_forwarded(self):
        with tempfile.TemporaryDirectory() as td:
            stub = Path(td) / 'python-stub'
            stub.write_text('#!' + sys.executable + '\nimport json,sys\nprint(json.dumps(sys.argv[1:]))\n')
            stub.chmod(0o700)
            env = {k: v for k, v in os.environ.items() if not k.startswith('OWIW_')}
            env.update(OWIW_PYTHON=str(stub), OWIW_NARRATION_ROOT=td)
            result = subprocess.run(['bash', str(HERE / 'render_ticket_episode.sh')],
                                    env=env, check=True, capture_output=True, text=True)
            runs = [json.loads(line) for line in result.stdout.splitlines() if line.startswith('[') and json.loads(line)[0]=='build.py']
            for n, args in enumerate(runs, 1):
                name = f'town_chooses_2027_part{n}'
                self.assertEqual(args, ['build.py', f'stories/{name}.json', '--narration-dir', str(Path(td)/name)])
            self.assertEqual(len(runs), 2)

    def test_check_only_and_single_part(self):
        with tempfile.TemporaryDirectory() as td:
            stub = Path(td) / 'python-stub'
            stub.write_text('#!' + sys.executable + '\nimport json,sys\nprint(json.dumps(sys.argv[1:]))\n')
            stub.chmod(0o700)
            env = {k: v for k, v in os.environ.items() if not k.startswith('OWIW_')}
            env.update(OWIW_PYTHON=str(stub))
            launcher = ['bash', str(HERE / 'render_ticket_episode.sh'), '--part', '2']
            check = subprocess.run(launcher + ['--check-only'], env=env, check=True, capture_output=True, text=True)
            self.assertEqual([json.loads(x) for x in check.stdout.splitlines() if x.startswith('[')],
                             [['ticket_preflight.py', '--part', '2']])
            render = subprocess.run(launcher, env=env, check=True, capture_output=True, text=True)
            self.assertEqual([json.loads(x) for x in render.stdout.splitlines() if x.startswith('[')],
                             [['ticket_preflight.py', '--part', '2'], ['build.py', 'stories/town_chooses_2027_part2.json']])

    def test_preflight_failure_stops_before_render(self):
        with tempfile.TemporaryDirectory() as td:
            stub = Path(td) / 'python-stub'
            stub.write_text('#!' + sys.executable + '\nimport sys\nprint(sys.argv[1])\nsys.exit(1 if sys.argv[1]=="ticket_preflight.py" else 0)\n')
            stub.chmod(0o700)
            env = {k: v for k, v in os.environ.items() if not k.startswith('OWIW_')}
            env.update(OWIW_PYTHON=str(stub))
            result = subprocess.run(['bash', str(HERE / 'render_ticket_episode.sh')], env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('ticket_preflight.py', result.stdout)
            self.assertNotIn('build.py', result.stdout)

    def test_audio_launcher_refuses_missing_local_models(self):
        with tempfile.TemporaryDirectory() as td:
            env = {k: v for k, v in os.environ.items() if not k.startswith('OWIW_')}
            env.update(OWIW_MODEL_DIR=td, OWIW_PYTHON='/does-not-exist')
            result = subprocess.run(['bash', str(HERE / 'generate_ticket_audio.sh')],
                                    env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('No download attempted', result.stderr)


if __name__ == '__main__':
    unittest.main()
