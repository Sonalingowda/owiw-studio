"""Single offline CLI. Never substitutes a narrator; use approved WAV + timing."""
import argparse, json, pathlib, math, wave, os, sys, subprocess, hashlib
from world_layout import ENVIRONMENTS
ROOT=pathlib.Path(__file__).resolve().parent
SETS={'street','shop','home','square','dam'}
CAST={'niko','ziggy','dex','mimi','grandpa','null'}
EXP={'neutral','happy','worried','angry','surprised','scared','smirk'}
ACT={'stand','walk','run','trade','hold','show','drop','countdown','wish_demo','bell_mishap','preview_disaster','cancel_wish','cliffhanger','recap_wave','dam_repair','alternate_flood','counter_wish','restore_reveal','hero_payoff'}
YEAR_ACTIONS={'countdown','wish_demo','bell_mishap','preview_disaster','cancel_wish','cliffhanger','recap_wave','dam_repair','alternate_flood','counter_wish','restore_reveal','hero_payoff'}
CAM={'wide','medium','close','establish','low','tracking','over_shoulder','detail'}
def validate_structure(s):
    if not isinstance(s,dict) or not isinstance(s.get('title'),str) or not s['title'].strip(): raise ValueError('title required')
    shots=s.get('shots')
    if not isinstance(shots,list) or not 1<=len(shots)<=80: raise ValueError('invalid shots count')
    for i,x in enumerate(shots):
        if not isinstance(x,dict) or x.get('set') not in SETS or x.get('action','stand') not in ACT or x.get('camera','medium') not in CAM: raise ValueError(f'Unsupported set/action/camera in shot {i+1}')
        action=x.get('action','stand')
        if (x['set'] in ('square','dam')) != (action in YEAR_ACTIONS) or (action in YEAR_ACTIONS and (x['set']=='dam')!=(action=='dam_repair')):raise ValueError('Action does not belong to selected set')
        if 'environment' in x and (x['set']!='square' or not isinstance(x['environment'],str) or x['environment'] not in ENVIRONMENTS):raise ValueError('Environment preset applies to square shots only')
        if not isinstance(x.get('say'),str) or not x['say'].strip(): raise ValueError('Missing narration')
        c=x.get('cast',{})
        if not isinstance(c,dict) or not c or not set(c)<=CAST or not set(c.values())<=EXP: raise ValueError('Invalid cast/expression')
        if x.get('action') in ('trade','show') and len(c)<2: raise ValueError('Interaction needs two characters')
        if x.get('action')=='drop' and x.get('prop')!='phone': raise ValueError('Drop needs phone')
        for r in x.get('reactions',[]):
            if r['character'] not in c or r['expression'] not in EXP or not 0<=r['at']<=1: raise ValueError('Invalid reaction')
        for n,b in x.get('blocking',{}).items():
            if n not in c or len(b)!=4 or not all(isinstance(v,(int,float)) and math.isfinite(v) for v in b): raise ValueError('Invalid blocking')
        m=x.get('narration',{})
        for k in ('pause_before','pause_after'):
            v=m.get(k,.15 if k=='pause_before' else .35)
            if not isinstance(v,(int,float)) or not math.isfinite(v) or v<0: raise ValueError('Invalid narration pause')
    return shots
def validate(s,d,wav,fps):
    shots=validate_structure(s)
    if len(shots)!=len(d): raise ValueError('invalid shots/timing count')
    if not all(isinstance(t,(int,float)) and math.isfinite(t) and .25<=t<=20 and abs(t*fps-round(t*fps))<.001 for t in d): raise ValueError('durations must be .25–20 seconds and frame-aligned')
    if sum(d)>150: raise ValueError('split episode into parts')
    for i,x in enumerate(shots):
        m=x.get('narration',{})
        if m.get('pause_before',.15)+m.get('pause_after',.35)>=d[i]: raise ValueError('Pauses exceed shot duration')
    with wave.open(str(wav),'rb') as w: dur=w.getnframes()/w.getframerate()
    if abs(dur-sum(d))>1/fps: raise ValueError(f'WAV duration {dur:.3f} != timeline {sum(d):.3f}')
    return {'shots':len(shots),'seconds':sum(d),'native_frames':round(sum(d)*fps)}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['validate','stills','render'])
    p.add_argument('story',type=pathlib.Path)
    p.add_argument('--audio',type=pathlib.Path,default=ROOT/'assets/narration/wasted_hours.wav')
    p.add_argument('--timing',type=pathlib.Path,default=ROOT/'assets/narration/wasted_hours.timing.json')
    p.add_argument('--output',type=pathlib.Path,default=ROOT/'work/episode.mp4')
    p.add_argument('--frames',type=pathlib.Path,default=ROOT/'work/frames')
    p.add_argument('--fps',choices=[12,24],type=int,default=24)
    p.add_argument('--quality',choices=['draft','preview','final'],default='preview')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--captions',type=pathlib.Path)
    p.add_argument('--audio-cues',type=pathlib.Path)
    a=p.parse_args()
    story=json.loads(a.story.read_text()); timing=json.loads(a.timing.read_text())
    # Prevent sample audio from being applied accidentally to an unrelated story.
    if a.audio.resolve()==(ROOT/'assets/narration/wasted_hours.wav').resolve():
        baseline=json.loads((ROOT/'stories/wasted_hours.json').read_text())
        if [x['say'] for x in story['shots']] != [x['say'] for x in baseline['shots']]:
            raise ValueError('New story requires its own approved-narrator WAV and timing')
    result=validate(story,timing,a.audio,a.fps); print(json.dumps(result),flush=True)
    if a.mode=='validate': return
    w,h,samples={'draft':(180,320,3),'preview':(324,576,8),'final':(540,960,24)}[a.quality]
    env=os.environ.copy(); env.update(OWIW_FPS=str(a.fps),OWIW_W=str(w),OWIW_H=str(h),OWIW_SAMPLES=str(samples),OWIW_FAST_CPU='1')
    # Refuse stale frames when resuming a changed timeline, rig, set or render config.
    sig=hashlib.sha256(a.story.read_bytes()+a.timing.read_bytes()+str((w,h,samples,a.fps)).encode()+b''.join((ROOT/n).read_bytes() for n in ('cast.py','sets.py','stage.py','acting.py','episode.py','newyear.py','world_layout.py'))).hexdigest()
    a.frames.mkdir(parents=True,exist_ok=True); marker=a.frames/'.render-id'
    if a.resume and (not marker.exists() or marker.read_text()!=sig): raise ValueError('Resume mismatch; use fresh frame folder')
    if not a.resume:
        for f in a.frames.glob('s[0-9][0-9]_*.png'): f.unlink()
    marker.write_text(sig)
    cmd=[sys.executable,str(ROOT/'render_supplied.py'),str(a.story),str(a.timing),str(a.audio),str(a.frames),str(a.output)]
    if a.mode=='stills': cmd.append('--stills')
    if a.resume: cmd.append('--resume')
    if a.captions: cmd.extend(['--captions',str(a.captions)])
    if a.audio_cues: cmd.extend(['--audio-cues',str(a.audio_cues)])
    subprocess.run(cmd,env=env,check=True)
if __name__=='__main__': main()
