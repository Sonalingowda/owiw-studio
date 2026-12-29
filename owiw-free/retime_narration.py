"""Plan frame-exact shot lengths from measured approved voice takes; retime draft frames.
Preserves the script and pitch; a target that cannot fit without excessive speedup
is extended, never truncated. No generation or substitute voice.
"""
import argparse,json,math,pathlib,shutil
from assemble_narration import assemble
def plan(story,preferred,measured,fps=12,total_seconds=60,max_speedup=1.12):
    if not len(story['shots'])==len(preferred)==len(measured) or not preferred:raise ValueError('Shot count mismatch')
    if fps not in (12,24) or not 1<=max_speedup<=1.15 or any(not math.isfinite(x) or x<=0 for x in preferred+measured):raise ValueError('Invalid timings')
    pauses=[sum(float(s.get('narration',{}).get(k,d)) for k,d in [('pause_before',.15),('pause_after',.2)]) for s in story['shots']]
    # A small additional guard avoids rounding/atempo tail truncation.
    minimum=[math.ceil((spoken/max_speedup+p+.12)*fps) for spoken,p in zip(measured,pauses)]
    natural=[math.ceil((spoken+p+.12)*fps) for spoken,p in zip(measured,pauses)]
    target=max(round(total_seconds*fps),sum(minimum));frames=minimum[:]
    # Allocate speech relief first, then extra breathing room based on preferred scene length.
    while sum(frames)<target:
        if any(n>f for n,f in zip(natural,frames)):
            i=max(range(len(frames)),key=lambda i:(natural[i]-frames[i],preferred[i]))
        else:i=min(range(len(frames)),key=lambda i:(frames[i]-natural[i],-preferred[i]))
        frames[i]+=1
    return [f/fps for f in frames]
def caption_cues(story,stats):
    """Phrase-level estimates anchored to the measured spoken take, not padded silence."""
    cues=[];start=0.
    for shot,stat in zip(story['shots'],stats):
        chunks=[];cur=[]
        for w in shot['say'].split():
            cur.append(w)
            if len(cur)>=4 or (len(cur)>=2 and w[-1] in '.,!?…;:'):
                chunks.append(' '.join(cur));cur=[]
        if cur:chunks.append(' '.join(cur))
        weight=[max(1,len(c)) for c in chunks];total=sum(weight)
        begin=start+stat['lead_seconds'];end=begin+stat['speech_seconds'];at=begin
        for j,(text,w) in enumerate(zip(chunks,weight)):
            nxt=end if j==len(chunks)-1 else at+(end-begin)*w/total
            cues.append({'start':round(at,5),'end':round(nxt,5),'text':text});at=nxt
        start+=stat['duration']
    return cues
def link_frames(src,dst,old,new,fps):
    dst.mkdir(parents=True,exist_ok=True)
    for i,(a,b) in enumerate(zip(old,new)):
        n,m=round(a*fps),round(b*fps)
        for j in range(m):
            k=min(n-1,round(j*(n-1)/max(1,m-1)))+1
            source=(src/f's{i:02d}_{k:04d}.png').resolve()
            if not source.is_file():raise FileNotFoundError(source)
            target=dst/f's{i:02d}_{j+1:04d}.png'
            if target.exists() or target.is_symlink():target.unlink()
            target.symlink_to(source)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=pathlib.Path);p.add_argument('preferred',type=pathlib.Path);p.add_argument('takes',type=pathlib.Path);p.add_argument('source_frames',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--fps',type=int,default=12);a=p.parse_args()
    s=json.loads(a.story.read_text());old=json.loads(a.preferred.read_text());measured=json.loads((a.takes/'durations.json').read_text())
    new=plan(s,old,measured,a.fps,sum(old));a.output.mkdir(parents=True,exist_ok=True)
    (a.output/'timing.json').write_text(json.dumps(new));stats=assemble(s,new,[a.takes/f'take{i+1}.wav' for i in range(len(new))],a.output/'narration.wav')
    (a.output/'timing_report.json').write_text(json.dumps(stats,indent=2));(a.output/'captions.json').write_text(json.dumps(caption_cues(s,stats),ensure_ascii=False,indent=2))
    link_frames(a.source_frames,a.output/'frames',old,new,a.fps);print(json.dumps({'seconds':sum(new),'timing':new,'takes':stats}))
if __name__=='__main__':main()
