"""Single-narrator speech with word-aligned captions. Flite measures word boundaries
while synthesizing the waveform. No lip animation. Optional neural Kokoro uses its word timestamps.
"""
from __future__ import annotations
import ctypes as C, ctypes.util, importlib.util, wave, io, json, re, tempfile, subprocess, shutil, os, sys, math, base64, threading
from pathlib import Path
RATE=24000
LOCK=threading.RLock()
def run(args,**kw):
    return subprocess.run(args,check=True,timeout=180,stdout=subprocess.PIPE,stderr=subprocess.PIPE,**kw)
def wav_bytes(raw,rate=RATE):
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setnchannels(1);w.setsampwidth(2);w.setframerate(rate);w.writeframes(raw)
    return b.getvalue()
def getlib(name,global_=False):
    mode=C.RTLD_GLOBAL if global_ else C.DEFAULT_MODE
    candidates=[ctypes.util.find_library(name)]
    for folder in ['/opt/homebrew/lib','/usr/local/lib','/opt/homebrew/opt/flite/lib','/usr/local/opt/flite/lib','/opt/local/lib']:
        candidates += [str(p) for p in Path(folder).glob('lib'+name+'.*.dylib')]+[str(Path(folder)/('lib'+name+'.dylib'))]
    for candidate in candidates:
        if not candidate:continue
        try:return C.CDLL(candidate,mode=mode)
        except OSError:pass
    raise RuntimeError('Flite shared libraries not found. Install Flite (brew install flite).')
class Flite:
    def __init__(self):
        self.lib=getlib('flite',True);self.voices={};self.voice_libs={}
        P=C.c_void_p;S=C.c_char_p
        def fn(n,r,*a):
            f=getattr(self.lib,n);f.restype=r;f.argtypes=a;return f
        fn('flite_init',C.c_int)()
        self.synth=fn('flite_synth_text',P,S,P);self.rel=fn('utt_relation',P,P,S)
        self.head=fn('relation_head',P,P);self.next=fn('item_next',P,P)
        self.feat=fn('item_feat_string',S,P,S);self.float=fn('item_feat_float',C.c_float,P,S)
        self.ias=fn('item_as',P,P,S);self.parent=fn('item_parent',P,P)
        self.wave=fn('utt_wave',P,P);self.save=fn('cst_wave_save_riff',C.c_int,P,S)
        self.delete=fn('delete_utterance',None,P)
    def voice(self,name):
        if name in self.voices:return self.voices[name]
        lib=getlib('flite_cmu_us_'+name)
        f=getattr(lib,'register_cmu_us_'+name);f.restype=C.c_void_p;f.argtypes=[C.c_char_p]
        v=f(None)
        if not v:raise RuntimeError('Flite voice unavailable: '+name)
        self.voices[name]=v;self.voice_libs[name]=lib
        return v
    def line(self,text,speaker,path):
        name='rms'
        try:v=self.voice(name)
        except Exception:v=self.voice('kal16')
        # Normalize curly punctuation for the English lexicon.
        normalized=text.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"').replace('—',', ').replace('…','...')
        utt=self.synth(normalized.encode('utf-8'),v)
        if not utt:raise RuntimeError('Speech synthesis failed')
        words=[];last_token=None;start=0.
        try:
            s=self.head(self.rel(utt,b'Segment'))
            while s:
                end=float(self.float(s,b'end'));phone=(self.feat(s,b'name') or b'pau').decode()
                syl=self.ias(s,b'SylStructure');syll=self.parent(syl) if syl else None
                word=self.parent(syll) if syll else None
                wt=self.ias(word,b'Token') if word else None;token=self.parent(wt) if wt else None
                if token:
                    name=(self.feat(token,b'name') or b'').decode('utf-8','replace')
                    pre=(self.feat(token,b'prepunctuation') or b'').decode('utf-8','replace')
                    post=(self.feat(token,b'punc') or b'').decode('utf-8','replace')
                    if token!=last_token:
                        words.append({'start':start,'end':end,'word':(pre+name+post).strip() or name});last_token=token
                    elif words:words[-1]['end']=end
                start=end;s=self.next(s)
            if self.save(self.wave(utt),os.fsencode(path))!=0:raise RuntimeError('Could not write speech waveform')
        finally:self.delete(utt)
        with wave.open(str(path),'rb') as w:rate=w.getframerate()
        pitch=1.
        # Resample for small pitch changes, moving cue timestamps by the same factor.
        raw=run(['ffmpeg','-v','error','-i',str(path),'-af',f'asetrate={round(rate*pitch)},aresample={RATE}','-f','s16le','-ar',str(RATE),'-ac','1','-']).stdout
        scale=1./pitch
        for a in words:a['start']*=scale;a['end']*=scale
        return raw,words,'flite-word-timestamps'
_FLITE=None
def flite():
    global _FLITE
    if _FLITE is None:_FLITE=Flite()
    return _FLITE
def fit(raw,words,seconds):
    target=round(seconds*RATE);n=len(raw)//2
    # Use measured waveform duration. If needed, change tempo (not pitch); cue times scale by actual output length.
    if n>target:
        ratio=n/target;filters=[]
        while ratio>2:filters.append('atempo=2');ratio/=2
        filters.append('atempo='+str(max(1,ratio)))
        new=run(['ffmpeg','-v','error','-f','s16le','-ar',str(RATE),'-ac','1','-i','-','-af',','.join(filters),'-f','s16le','-ar',str(RATE),'-ac','1','-'],input=raw).stdout
        scale=min(len(new)//2,target)/max(1,n);raw=new[:target*2]
        for a in words:a['start']*=scale;a['end']*=scale
    return raw,words
def weighted_words(text,seconds):
    w=text.split();weights=[max(1,len(re.sub(r'[^A-Za-z0-9]','',v))**.6) for v in w]
    total=sum(weights) or 1;at=0;out=[]
    for word,weight in zip(w,weights):
        end=at+seconds*weight/total;out.append({'word':word,'start':at,'end':end});at=end
    return out
_KOKORO=None
def kokoro_line(text,speaker,path):
    global _KOKORO
    from kokoro import KPipeline
    import numpy as np
    if _KOKORO is None:_KOKORO=KPipeline(lang_code='a')
    selected='am_michael'
    blocks=[];words=[];offset=0.
    for result in _KOKORO(text,voice=selected,speed=1.05):
        audio=result.audio.detach().cpu().numpy() if hasattr(result.audio,'detach') else np.asarray(result.audio)
        audio=np.clip(audio,-1,1);blocks.append((audio*32767).astype('<i2').tobytes())
        tokens=getattr(result,'tokens',None) or []
        for token in tokens:
            st=getattr(token,'start_ts',None);en=getattr(token,'end_ts',None);word=getattr(token,'text','')
            if st is not None and en is not None and word.strip():words.append({'start':offset+float(st),'end':offset+float(en),'word':word.strip()})
        offset+=len(audio)/RATE
    raw=b''.join(blocks)
    method='kokoro-word-timestamps' if words else 'kokoro-estimated-captions'
    return raw,words or weighted_words(text,offset),method
def macos_line(text,path):
    txt=path.with_suffix('.txt');txt.write_text(text,encoding='utf-8')
    out=path.with_suffix('.aiff')
    run(['say','-v','Alex','-r','175','-f',str(txt),'-o',str(out)])
    raw=run(['ffmpeg','-v','error','-i',str(out),'-f','s16le','-ar',str(RATE),'-ac','1','-']).stdout
    words=weighted_words(text,len(raw)/2/RATE)
    return raw,words,'macos-say-estimated-captions'
def make_production(shots,engine='flite'):
    if not isinstance(shots,list) or not 1<=len(shots)<=40:raise ValueError('Invalid shot list')
    if not shutil.which('ffmpeg'):raise RuntimeError('Install FFmpeg first.')
    if engine not in ('flite','kokoro'):raise ValueError('Unsupported voice engine.')
    pcm=bytearray();timeline=[];total=0.;warnings=[]
    with LOCK, tempfile.TemporaryDirectory(prefix='owiw-aligned-') as td:
        path=Path(td)/'line.wav'
        for i,shot in enumerate(shots):
            seconds=float(shot.get('duration',0))
            if not math.isfinite(seconds) or not 1<=seconds<=20 or total+seconds>150.001:raise ValueError('Invalid duration')
            text=shot.get('narration','').strip()
            if not text or len(text)>650:raise ValueError('Invalid narrator text')
            if engine=='kokoro':raw,words,method=kokoro_line(text,'Narrator',path)
            else:
                try:raw,words,method=flite().line(text,'Narrator',path)
                except (RuntimeError,OSError):
                    if not shutil.which('say'):raise
                    raw,words,method=macos_line(text,path)
            lead=.055;tail=.20;available=max(.3,seconds-lead-tail)
            natural=len(raw)/2/RATE
            if available/max(.001,natural)<.72:warnings.append(f'Shot {i+1}: narration compressed; shorten the text.')
            raw,words=fit(raw,words,available)
            shotpcm=b'\0'*(round(lead*RATE)*2)+raw
            target=round(seconds*RATE)*2
            pcm.extend(shotpcm[:target].ljust(target,b'\0'))
            wordsall=[{'start':round(min(seconds,lead+w['start']),4),'end':round(min(seconds,lead+w['end']),4),'word':w['word']} for w in words if w['end']>w['start']]
            wordsall=[w for w in wordsall if w['end']>w['start']]
            timeline.append({'shot':i,'duration':seconds,'start':total,'words':wordsall,'method':method})
            total+=seconds
    return wav_bytes(pcm),{'version':3,'engine':engine,'duration':total,'shots':timeline,'warnings':warnings}
def status():
    try:flite();aligned=True
    except Exception:aligned=False
    return {'aligned_flite':aligned,'kokoro_installed':importlib.util.find_spec('kokoro') is not None,'macos_say_fallback':bool(shutil.which('say')),'ffmpeg':bool(shutil.which('ffmpeg'))}
if __name__=='__main__':
    source=Path(sys.argv[1]);output=Path(sys.argv[2]);output.mkdir(parents=True,exist_ok=True)
    story=json.loads(source.read_text())
    for p in ('1','2'):
        audio,timing=make_production(story['parts'][p])
        (output/f'part{p}.wav').write_bytes(audio)
        (output/f'part{p}.timing.json').write_text(json.dumps(timing,separators=(',',':')))
        print(p,timing['duration'],len(audio),sum(len(s['words']) for s in timing['shots']),timing['warnings'])
