"""Render a selected scene as a silent 9:16 visual audition; never substitute narration."""
import argparse,json,os,pathlib,subprocess,tempfile
ROOT=pathlib.Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=pathlib.Path);p.add_argument('--shot',type=int,default=1);p.add_argument('--seconds',type=float,default=1.5);p.add_argument('--fps',type=int,choices=[12,24],default=12);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--stills',action='store_true');a=p.parse_args()
 d=json.loads(a.story.read_text());idx=a.shot-1
 if not 0<=idx<len(d['shots']) or not .5<=a.seconds<=5:raise ValueError('Select a valid shot and .5–5 seconds')
 d['shots']=[d['shots'][idx]];frames=round(a.seconds*a.fps)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='owiw-visual-') as td:
  tmp=pathlib.Path(td);story=tmp/'story.json';story.write_text(json.dumps(d));timing=tmp/'timing.json';timing.write_text(json.dumps([frames/a.fps]));out=tmp/'frames';out.mkdir()
  env=os.environ.copy();env.update(OWIW_FAST_CPU='1',OWIW_W='270',OWIW_H='480',OWIW_SAMPLES='6',OWIW_FPS=str(a.fps))
  cmd=['blender','-b','--python-exit-code','1','--python',str(ROOT/'episode.py'),'--',str(story),str(timing),str(out)]
  if a.stills:cmd.append('--stills')
  subprocess.run(cmd,env=env,check=True)
  if a.stills:
   import shutil
   shutil.copyfile(out/'still00.png',a.output);return
  subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(a.fps),'-start_number','1','-i',str(out/'s00_%04d.png'),'-vf','hqdn3d=2:2:3:3,scale=540:960:flags=lanczos,fps=24','-an','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(a.output)],check=True)
if __name__=='__main__':main()
