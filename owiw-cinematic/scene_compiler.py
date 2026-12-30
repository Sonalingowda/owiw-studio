"""Deterministic script-to-scene compiler for an explicit, finite visual vocabulary.
No language model, no guessed story rewrites, no fallback to unrelated shots.
"""
from __future__ import annotations
import re,math

# The UI can show these plain-language directions; not executable user code.
CATALOG={
 'town establishing shot': ('establish','hook'),
 'niko walking through the square': ('walk','calm'),
 'niko running through the square': ('run','danger'),
 'niko looking down in fear': ('reaction','mystery'),
 'niko looking up in fear': ('up','danger'),
 'niko and grandpa together': ('grandpa','soft'),
 'niko and mimi together': ('mimi','calm'),
 'clock tower close-up': ('clock','mystery'),
 'crowd celebrating': ('cheer','reveal'),
 'niko walking with blue footprints': ('blue','mystery'),
 'a cat with green footprints': ('cat','calm'),
 'a ghost with white footprints': ('ghost','mystery'),
 'red footprints appearing ahead of niko': ('red','whisper'),
 'niko facing an approaching wave': ('wave','danger'),
}
EXAMPLE="""Title: The Red Footprints
Narration: Our world is weird. At night, every human in this town leaves blue footprints.
Visual: Niko walking with blue footprints
Narration: Cats leave green footprints.
Visual: A cat with green footprints
Narration: And ghosts leave white ones.
Visual: A ghost with white footprints
Narration: But tonight, red footprints appeared in front of me. Nobody was there.
Visual: Red footprints appearing ahead of Niko
Narration: I looked down in terror. The trail ended inches away.
Visual: Niko looking down in fear"""
# Example is a technical demo of the user's premise, not the approved first episode.
# No unstated inferred visual substitutions.
PLAIN={
 'niko walked through the square.':'niko walking through the square',
 'niko walks through the square.':'niko walking through the square',
 'niko ran through the square.':'niko running through the square',
 'niko runs through the square.':'niko running through the square',
 'niko looked down in fear.':'niko looking down in fear',
 'niko looked up in fear.':'niko looking up in fear',
 'the crowd celebrated.':'crowd celebrating',
 'niko walked with blue footprints.':'niko walking with blue footprints',
 'red footprints appeared ahead of niko.':'red footprints appearing ahead of niko',
}

def clean(s):return re.sub(r'\s+',' ',s.strip()).casefold().rstrip('.')
def camera(frm,look,lens=42,**extra):return {'from':frm,'look':look,'lens':lens,**extra}
def actor(who,at,act='idle',expr='neutral',**extra):return {'who':who,'at':at,'act':act,'expr':expr,**extra}
def parse(script,mode):
    if mode not in ('single','two_part'):raise ValueError('Choose single or two-part episode')
    if not isinstance(script,str) or not 1<=len(script)<=80000:raise ValueError('Invalid script length')
    title='Untitled OWIW episode';parts=[[]];pending=None;explicit=False
    for raw in script.splitlines():
        line=raw.strip()
        if not line:continue
        if re.match(r'^Title\s*:',line,re.I):
            if any(parts) or pending or title!='Untitled OWIW episode':raise ValueError('Title must appear once before the story')
            title=line.split(':',1)[1].strip()
            if not 1<=len(title)<=160:raise ValueError('Title must have 1–160 characters')
            continue
        if m:=re.fullmatch(r'PART\s+([12])(?:\s*[:—–-].*)?',line,re.I):
            if pending:raise ValueError('Missing Visual line before next part')
            n=int(m[1])
            if n==1 and not parts[0] and len(parts)==1:continue
            if n==2 and len(parts)==1 and parts[0]:parts.append([]);continue
            raise ValueError('Parts must appear in order, once each')
        if m:=re.fullmatch(r'(?:Narration\s*:|🎙️?\s*)\s*(.+)',line,re.I):
            if pending:raise ValueError('Each Narration line needs a Visual line')
            pending=m[1].strip();explicit=True;continue
        if m:=re.fullmatch(r'(?:Visual\s*:|🎬\s*)\s*(.+)',line,re.I):
            if not pending:raise ValueError('Visual must follow Narration')
            key=clean(m[1])
            if key not in CATALOG:raise ValueError(f'Unsupported visual: {m[1]}. Choose a supported scene direction; no video was started.')
            parts[-1].append((pending,key));pending=None;continue
        if pending or explicit:raise ValueError('Use one Narration and one Visual line per beat')
        key=PLAIN.get(re.sub(r'\s+',' ',line).casefold())
        if not key:raise ValueError(f'Unsupported unlabelled beat: {line[:100]}. Add a supported Visual direction. General prompt writing is not implemented.')
        parts[-1].append((line,key))
    if pending:raise ValueError('Final Narration line needs a Visual line')
    expected=1 if mode=='single' else 2
    if len(parts)!=expected or any(not 1<=len(p)<=30 for p in parts):raise ValueError(f'Provide {expected} nonempty part(s), 1–30 beats each')
    for p in parts:
        if any(not 1<=len(s)<=650 for s,_ in p):raise ValueError('Narration beat must have 1–650 characters')
    return title,parts

def compile_script(script,mode,target_seconds):
    title,parts=parse(script,mode)
    if type(target_seconds) is not int or target_seconds not in (10,30,60,90,120):raise ValueError('Unsupported target duration')
    out=[];pos=[0,-2.0,0]
    for n,beats in enumerate(parts,1):
        # Allocate by spoken content. Never stretch tiny scripts to fill a minute or cut words.
        estimate=[max(2.0,len(s.split())/2.65+.35) for s,_ in beats]
        summed=sum(estimate)
        if summed>target_seconds*1.20:raise ValueError('Narration is too long for selected target. Select a longer duration.')
        if summed<target_seconds*.52:raise ValueError('Narration is too short for selected target. Select a shorter duration or add beats.')
        goal=max(summed,target_seconds);durations=[round(x*goal/summed,3) for x in estimate]
        if max(durations)>20:raise ValueError('Split a long beat into shorter narration and visual pairs')
        shots=[]; red_track=None
        for (say,key),sec in zip(beats,durations):
            kind,mood=CATALOG[key];x,y,z=pos;at=tuple(pos)
            s=dict(say=say,seconds=sec,mood=mood,night=True,actors=[],crowd=4,visual_direction=key)
            if kind=='establish':
                s.update(cam=camera((4,-18,10),(0,5,3),30,to=(2,-12,7)),crowd=12)
            elif kind in ('walk','run','blue'):
                # Keep the root continuous, reverse near the square boundary.
                distance=min(4.5,max(1.3,sec*(1.05 if kind!='run' else 1.7)))
                direction=1 if y+distance<8.8 else -1
                end=(x,y+distance*direction,z)
                s.update(cam=camera((-3.8,1.7*direction,1.65),(0,0,1.0),35),track='niko',actors=[actor('niko',at,'run' if kind=='run' else 'walk','scared' if kind=='run' else 'neutral',to=end)])
                if kind=='blue':s['actors'][0]['footprint']='blue';s['crowd']=0
                pos=list(end)
            elif kind in ('reaction','up'):
                s.update(cam=camera((x-.3,y-3.0,1.8),(x,y,1.55),48,to=(x-.15,y-2.6,1.7)),actors=[actor('niko',at,'look_hands' if kind=='reaction' else 'look_up','scared')])
                if kind=='reaction' and red_track:
                    s.update(cam=camera((x-2.5,y+1.7,1.9),(x,y+.6,1.0),35),crowd=0,tracks=[dict(red_track,static=True)],actors=[actor('niko',at,'look_hands','scared',face=math.pi)])
            elif kind in ('grandpa','mimi'):
                s.update(cam=camera((x+.1,y-4.7,1.85),(x+.5,y,1.4),38),actors=[actor('niko',at,'idle','happy'),actor(kind,(x+1.0,y,0),'idle','happy')])
            elif kind=='clock':
                s.update(cam=camera((1,-7,1.3),(0,11,7),35,to=(0,-5,1.1)),crowd=10)
            elif kind=='cheer':
                s.update(cam=camera((x,y-6,2.6),(x,y,1.4),40),crowd=12,crowd_act='cheer',actors=[actor('niko',at,'cheer','happy')])
            elif kind=='cat':
                s.update(cam=camera((x-1.1,y-2.2,.8),(x,y,.28),38,to=(x-.8,y-1.6,.7)),crowd=0,cat_at=(x,y,0),tracks=[dict(color='green',at=(x,y+1.4,0),direction=-1,count=5,static=True,cat=True)])
            elif kind=='ghost':
                s.update(cam=camera((x-2.8,y-3,1.9),(x,y,1.2),38),crowd=0,actors=[actor('null',at,'idle','neutral',ghost=True)],tracks=[dict(color='white',at=(x,y+1.8,0),direction=-1,count=4,static=True)])
            elif kind=='red':
                red_track=dict(color='red',at=(x,y+3.0,0),direction=-1,count=6,static=False)
                s.update(cam=camera((x-2.5,y+4.8,2.7),(x,y+1.4,1.1),31,to=(x-2.2,y+4.5,2.55)),crowd=0,actors=[actor('niko',at,'look_hands','scared',face=math.pi)],tracks=[red_track])
            elif kind=='wave':
                s.update(cam=camera((x,y-5,.8),(x,y+7,5),28),actors=[actor('niko',at,'look_up','scared')],fx=['wave','disaster'],wave=(34,16,7,12))
            shots.append(s)
        out.append(dict(title=title,part=n,shots=shots,compiler='supported_beats_v1'))
    return out
