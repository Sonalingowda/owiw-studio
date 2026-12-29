"""OWIW native image-to-video runner. No API costs, no GIFs, no voice generation."""
import argparse, json, pathlib, shlex, shutil, subprocess, sys

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--repo', required=True, type=pathlib.Path)
    p.add_argument('--weights', required=True, type=pathlib.Path)
    p.add_argument('--manifest', required=True, type=pathlib.Path)
    p.add_argument('--references', required=True, type=pathlib.Path)
    p.add_argument('--output', default='clips', type=pathlib.Path)
    p.add_argument('--shot', type=int, help='render one shot only (1-based)')
    p.add_argument('--dry-run', action='store_true')
    a=p.parse_args()
    repo=a.repo.resolve(); weights=a.weights.resolve(); out=a.output.resolve(); refs=a.references.resolve()
    data=json.loads(a.manifest.read_text()); shots=data['shots']
    if a.shot is not None and not 1 <= a.shot <= len(shots): p.error('shot does not exist')
    if not a.dry_run:
        if not (repo/'generate.py').is_file() or not weights.is_dir(): p.error('Install Wan2.2 and TI2V-5B checkpoint first.')
        if not shutil.which('nvidia-smi'): p.error('NVIDIA GPU required by this official runner. Use FreeVideo on supported Apple silicon instead.')
        mem=subprocess.check_output(['nvidia-smi','--query-gpu=memory.total','--format=csv,noheader,nounits'],text=True)
        if max(map(int,mem.split())) < 23000: p.error('Official 5B setup requires approximately 24 GB VRAM.')
        out.mkdir(parents=True,exist_ok=True)
    for i,shot in enumerate(shots,1):
        if a.shot and i!=a.shot: continue
        image=refs/f'shot-{i:02d}.png'
        path=out/f'shot-{i:02d}.mp4'
        cmd=[sys.executable,str(repo/'generate.py'),'--task','ti2v-5B','--size','704*1280','--ckpt_dir',str(weights),'--offload_model','True','--convert_model_dtype','--t5_cpu','--image',str(image),'--prompt',shot['prompt'],'--frame_num','121','--base_seed',str(4200+i),'--save_file',str(path)]
        print(shlex.join(cmd),flush=True)
        if not a.dry_run:
            if not image.is_file(): p.error(f'Missing approved portrait first-frame reference: {image}')
            if path.exists(): print(f'Skipping existing {path}; remove or rename it to retry.'); continue
            subprocess.run(cmd,cwd=repo,check=True)
            if not path.is_file() or not path.stat().st_size: raise RuntimeError('No video generated')
if __name__=='__main__': main()
