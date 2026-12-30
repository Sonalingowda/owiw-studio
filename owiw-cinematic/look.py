import sys, json, subprocess, os
# render chosen shots as stills: python look.py part shot,shot
p, shots = sys.argv[1], sys.argv[2]
work = f'work/erases_part{p}'; out = f'{work}/look'
subprocess.run(['rm', '-rf', out]); env = dict(os.environ, OWIW_SHOTS=shots)
subprocess.run([sys.executable, 'show.py', f'stories/erases_part{p}.json', f'{work}/timing.json', out, '--stills'], check=True, env=env)
