"""Finish an episode from full rendered source frames and verified local voice takes.
Retimes the available 12/24fps frames to measured narration without rewriting the
script. The resulting 24fps MP4 includes original procedural sound effects and
phrase-level estimated captions. Does not claim interpolated native frames.
"""
import argparse,json,os,pathlib,subprocess,sys
from retime_narration import plan,link_frames,caption_cues
from assemble_narration import assemble
from story_sfx import build
ROOT=pathlib.Path(__file__).resolve().parent
def finish(storyfile,preferredfile,takes,source,out,fps=12,output_size="540:960",interpolate=False):
    story=json.loads(storyfile.read_text());old=json.loads(preferredfile.read_text());measured=json.loads((takes/'durations.json').read_text())
    verification=json.loads((takes/'verification.json').read_text())
    if verification.get('correlation',0)<.98:raise ValueError('Missing verified approved voice match')
    out.mkdir(parents=True,exist_ok=True)
    new=plan(story,old,measured,fps,sum(old));tf=out/'timing.json';tf.write_text(json.dumps(new))
    stats=assemble(story,new,[takes/f'take{i+1}.wav' for i in range(len(new))],out/'narration.wav')
    (out/'timing_report.json').write_text(json.dumps(stats,indent=2));(out/'captions.json').write_text(json.dumps(caption_cues(story,stats),ensure_ascii=False))
    build(story,new,out/'foley.wav')
    (out/'cues.json').write_text(json.dumps([{'file':'foley.wav','at':0,'gain_db':-4,'license':'Original procedural OWIW Foley'}]))
    link_frames(source,out/'frames',old,new,fps)
    env=os.environ.copy();env['OWIW_FPS']=str(fps);env.setdefault('OWIW_DENOISE','4:3:6:5')
    output=out/'episode.mp4'
    cmd=[sys.executable,str(ROOT/'render_supplied.py'),str(storyfile),str(tf),str(out/'narration.wav'),str(out/'frames'),str(output),'--encode-only','--captions',str(out/'captions.json'),'--audio-cues',str(out/'cues.json'),'--output-size',output_size]
    if interpolate: cmd.append('--interpolate')
    subprocess.run(cmd,check=True,env=env)
    return output
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=pathlib.Path);p.add_argument('preferred',type=pathlib.Path);p.add_argument('takes',type=pathlib.Path);p.add_argument('source',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--fps',type=int,choices=[12,24],default=12);p.add_argument('--output-size',choices=['540:960','720:1280','1080:1920'],default='540:960');p.add_argument('--interpolate',action='store_true');a=p.parse_args()
 print(finish(a.story,a.preferred,a.takes,a.source,a.output,a.fps,a.output_size,a.interpolate))

