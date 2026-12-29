"""Original procedural Foley and ambience for the clock/dam episode (no music).
Deterministic, local, no audio assets or network requests. Keep narration clear.
"""
import argparse,json,math,pathlib,wave
import numpy as np
RATE=24000
def noise(rng,n,window):
    x=rng.normal(0,1,n);kernel=np.ones(window)/window
    y=np.convolve(x,kernel,mode='same')
    return y/max(.001,np.max(np.abs(y)))
def build(story,timing,out):
    rng=np.random.default_rng(2027);mix=np.zeros(round(sum(timing)*RATE),dtype=np.float32)
    def add(at,signal):
        i=max(0,round(at*RATE));n=min(len(signal),len(mix)-i)
        if n>0:mix[i:i+n]+=signal[:n]
    def rustle(at,length,amp=.055):
        n=round(length*RATE);t=np.arange(n)/RATE
        x=rng.normal(0,1,n);env=np.sin(np.pi*np.clip(t/length,0,1))**2
        add(at,amp*np.clip(x,-2,2)*env)
    def thump(at,amp=.10,length=.42):
        n=round(length*RATE);t=np.arange(n)/RATE
        add(at,amp*(np.sin(2*np.pi*(85*t-26*t*t))+.3*noise(rng,n,9))*np.exp(-t*12))
    def bell(at,amp=.12):
        t=np.arange(int(RATE*2.3))/RATE
        x=sum(w*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,w,d in [(392,.45,2.8),(551,.3,2.1),(891,.16,3.4),(1247,.07,5.7)])
        add(at,amp*x)
    def flood(at,length,amp=.11,reverse=False):
        n=round(length*RATE);t=np.arange(n)/RATE;u=t/max(length,.001)
        env=(1-u)**1.5 if reverse else np.minimum(1,u*2)**1.5
        y=.7*noise(rng,n,29)+.3*noise(rng,n,201)
        add(at,amp*y*env)
    at=0.
    for shot,d in zip(story['shots'],timing):
        act=shot.get('action')
        if act=='countdown':bell(at+.7,.05)
        if act=='wish_demo':rustle(at+d*.25,.45);rustle(at+d*.65,.32)
        if act=='bell_mishap':thump(at+d*.40);bell(at+d*.46,.23)
        if act=='preview_disaster':rustle(at+d*.18,.42);thump(at+d*.38,.12);flood(at+d*.38,d*.62)
        if act=='cancel_wish':
            for j in range(4):thump(at+d*(.12+j*.09),.045,.24)
            thump(at+d*.69,.10);flood(at,d,.10)
        if act in ('cliffhanger','recap_wave','alternate_flood','counter_wish'):flood(at,d,.105)
        if act=='dam_repair':
            for j in range(3):thump(at+d*(.50+j*.12),.08,.18)
        if act=='counter_wish':rustle(at+d*.32,.45);bell(at+d*.93,.10)
        if act=='restore_reveal':flood(at,d*.40,.08,True);rustle(at+d*.53,d*.22,.035)
        if act=='hero_payoff':
            for j in range(4):
                f=at+d*(.2+j*.18);thump(f,.10,.46);rustle(f+.12,.6,.04)
        at+=d
    # Keep headroom; no dialogue is generated here.
    out.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(out),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','not compressed'));f.writeframes((np.clip(mix,-.5,.5)*32767).astype('<i2').tobytes())
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('story',type=pathlib.Path);p.add_argument('timing',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();build(json.loads(a.story.read_text()),json.loads(a.timing.read_text()),a.output)
