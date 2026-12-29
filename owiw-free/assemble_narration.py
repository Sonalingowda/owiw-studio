"""Assemble approved per-shot WAV takes into an exact story timeline.
Never synthesizes or substitutes a voice. Fails rather than crushing a long read.
"""
import argparse,json,math,pathlib,subprocess,tempfile,wave
RATE=24000
def pcm(path,tempo=1.0):
    cmd=['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar',str(RATE)]
    if abs(tempo-1)>.001:cmd.extend(['-af',f'atempo={tempo:.6f}'])
    cmd.extend(['-f','s16le','-']);return subprocess.check_output(cmd)
def assemble(story,timing,takes,out,max_speedup=1.12):
    if len(story['shots'])!=len(timing) or len(takes)!=len(timing):raise ValueError('One take and duration required per shot')
    result=bytearray();stats=[]
    for i,(shot,seconds,path) in enumerate(zip(story['shots'],timing,takes)):
        if not math.isfinite(seconds) or seconds<=0:raise ValueError('Invalid duration')
        m=shot.get('narration',{});lead=round(m.get('pause_before',.15)*RATE);tail=round(m.get('pause_after',.2)*RATE);target=round(seconds*RATE);limit=target-lead-tail
        if limit<=0:raise ValueError('Pauses leave no narration time')
        raw=pcm(path);samples=len(raw)//2
        # Leave a small guard for FFmpeg atempo rounding rather than cutting words.
        ratio=max(1,samples/max(1,limit-round(.045*RATE))) if samples>limit else 1
        if ratio>max_speedup:raise ValueError(f'Shot {i+1}: needs {ratio:.2f}× speed; retime the beat or recapture performance instead')
        if ratio>1:raw=pcm(path,ratio)
        if len(raw)//2>limit:raise ValueError(f'Shot {i+1}: tempo filter still exceeds timing; increase shot duration')
        result.extend(bytes(lead*2)+raw+bytes((target-lead-len(raw)//2)*2))
        stats.append({'shot':i+1,'speedup':round(ratio,3),'duration':seconds,'speech_seconds':len(raw)//2/RATE,'lead_seconds':lead/RATE,'tone':m.get('emotion','neutral')})
    out.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(out),'wb') as f:f.setparams((1,2,RATE,0,'NONE','not compressed'));f.writeframes(result)
    return stats
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=pathlib.Path);p.add_argument('timing',type=pathlib.Path);p.add_argument('takes',type=pathlib.Path,nargs='+');p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--max-speedup',type=float,default=1.12);a=p.parse_args()
    if not 1<=a.max_speedup<=1.15:raise ValueError('Max speedup must be 1–1.15')
    stats=assemble(json.loads(a.story.read_text()),json.loads(a.timing.read_text()),a.takes,a.output,a.max_speedup);print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
