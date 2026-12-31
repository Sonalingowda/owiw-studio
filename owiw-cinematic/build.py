"""python build.py stories/erases_part1.json [--stills] [--audio-only] [--narration-dir PATH]
Narration -> frames (resumable) -> captions, sound design, grade -> work/<name>.mp4"""
import sys, os, json, glob, math, subprocess, shutil, hashlib
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw
from make import model, ffmpeg, caption_font, chunks, HERE, MODEL_SHA256, normalize_audio
from pipeline_utils import signature, require_free_space, configure_local_onnx
FPS = int(os.environ.get("OWIW_FPS", "30")); SR = 24000
VOICE, PITCH = 'am_puck', 1.10          # the approved narrator. Do not change.
# mood -> (speed, gain, pause before in s)
MOOD = dict(hook=(1.12, 1.0, .05), calm=(1.06, .95, .05), mystery=(1.02, .9, .15), quiet=(1.0, .8, .15),
            whisper=(.95, .65, .2), danger=(1.2, 1.1, .03), cliff=(1.18, 1.12, .05), soft=(1.02, .9, .12),
            reveal=(1.06, 1.05, .25), betray=(1.22, 1.12, .03), shock=(1.25, 1.15, .02), joy=(1.15, 1.05, .05))
KEY = {'weird', 'forever', 'erases', 'bell', 'wrong', 'disappearing', 'crack', 'alive', 'hero', 'last', 'wish', 'mistake', 'ticket', 'golden', 'midnight', 'black', 'ex-boyfriend', 'fortune', 'billion-dollar', 'heir', 'future'}

def narrate(story, work):
    import onnxruntime as ort
    configure_local_onnx(ort)
    from kokoro_onnx import Kokoro
    # Bound CPU thread fan-out for this 8GB-class workflow; do not alter voice identity.
    options = ort.SessionOptions()
    options.intra_op_num_threads = int(os.environ.get('OWIW_TTS_THREADS', '2'))
    options.inter_op_num_threads = 1
    session = ort.InferenceSession(model('kokoro-v1.0.int8.onnx'), sess_options=options, providers=['CPUExecutionProvider'])
    tts = Kokoro.from_session(session, model('voices-v1.0.bin'))
    cache = f'{work}/speech-cache'; os.makedirs(cache, exist_ok=True)
    durs, spans, tracks = [], [], []
    for i, s in enumerate(story['shots']):
        if s.get('final_silent') and not s['say'].strip():
            secs=math.ceil(s['seconds']*FPS)/FPS
            durs.append(secs);spans.append((0,0));tracks.append(np.zeros(round(secs*SR)))
            print(f'NARRATION {i+1}/{len(story["shots"])}: silent {secs:.2f}s',flush=True);continue
        speed, gain, pause = MOOD[s['mood']]
        def speak(sp):
            key = hashlib.sha256(json.dumps([s['say'], VOICE, PITCH, sp, SR, MODEL_SHA256], sort_keys=True).encode()).hexdigest()
            dest = f'{cache}/{key}.wav'
            if os.path.isfile(dest):
                try:
                    a, sr = sf.read(dest)
                    if sr == SR and len(a): return a
                except (OSError, RuntimeError): pass
            a, sr = tts.create(s['say'], voice=VOICE, speed=sp, lang='en-us'); sf.write(f'{work}/raw.wav', a, sr)
            ffmpeg('-i', f'{work}/raw.wav', '-af', f'asetrate={int(sr*PITCH)},aresample={SR},atempo={1/PITCH}', f'{work}/line.wav')
            os.replace(f'{work}/line.wav', dest)
            return sf.read(dest)[0]
        a = speak(speed); room = s['seconds'] - pause - .15
        if len(a) / SR > room: a = speak(min(1.3, speed * len(a) / SR / room))   # fit the scripted window
        secs = math.ceil(max(s['seconds'], pause + len(a) / SR + .1) * FPS) / FPS  # never cut a word
        buf = np.zeros(round(secs * SR)); n = round(pause * SR); buf[n:n + len(a)] = a[:len(buf) - n] * gain
        durs.append(secs); spans.append((pause, len(a) / SR)); tracks.append(buf)
        print(f'NARRATION {i + 1}/{len(story["shots"])}: {secs:.2f}s', flush=True)
    return durs, spans, np.concatenate(tracks)

def sound(story, durs, voice):
    rng = np.random.default_rng(1); n = len(voice); bed = np.zeros(n); start = np.cumsum([0] + durs)
    def smooth(x, k): return np.convolve(x, np.ones(k) / k, 'same')
    def add(at, sig):
        a = int(at * SR); b = min(n, a + len(sig))
        if b > a >= 0: bed[a:b] += sig[:b - a]
    def tone(freqs, dur, amp, decay):
        t = np.arange(int(dur * SR)) / SR; return amp * sum(np.sin(2 * np.pi * f * t) for f in freqs) * np.exp(-t * decay)
    for i, s in enumerate(story['shots']):
        a, d = start[i], durs[i]; m = int(d * SR); t = np.arange(m) / SR; fx = s.get('fx', [])
        noise = rng.standard_normal(m); env = np.minimum(1, np.minimum(t * 4, (d - t) * 4).clip(0))
        add(a, smooth(noise, 60) * .05 * env)                                             # night air
        if s.get('crowd'): add(a, smooth(noise, 14) * .025 * (1 + np.sin(t * 7) * np.sin(t * 2.3)) * env)
        if 'disaster' in fx or 'wave' in fx: add(a, smooth(rng.standard_normal(m), 220) * .9 * env)
        if 'wave' in fx: add(a, smooth(rng.standard_normal(m), 6) * .07 * env * t / d)
        if 'fireworks' in fx or 'wide_fireworks' in fx or 'gold' in fx:
            for k in np.arange(.3, d, .8): add(a + k, smooth(rng.standard_normal(SR // 2), 4) * np.exp(-np.arange(SR // 2) / SR * 11) * .2)
        if 'digits' in fx:
            for k in np.arange(0, d, 1.0): add(a + k, tone([1200], .08, .12, 40))
        if 'bell' in fx: 
            for k in (d * .55, d * .55 + .55, d * .55 + 1.1): add(a + k, tone([520, 784, 1244], 1.2, .06, 3))
        if 'wishes' in fx: add(a + d * .55, tone([660, 990, 1320], 2, .09, 2))
        if any(x.get('act') in ('run', 'walk') for x in s.get('actors', [])):
            for k in np.arange(.1, d - .1, .3): add(a + k, smooth(rng.standard_normal(1500), 25) * np.linspace(1, 0, 1500) * .5)
        if s['mood'] == 'reveal': bed[max(0, int((a - .4) * SR)):int(a * SR)] *= .08        # silence before the reveal
        if s['mood'] in ('quiet', 'whisper'): bed[int(a * SR):int((a + d) * SR)] *= .4
        if s.get('blackout'): bed[int((a + d * s['blackout']) * SR):] *= .02
        root = {'danger': 55, 'cliff': 58, 'soft': 110, 'reveal': 130}.get(s['mood'], 73)
        add(a, (np.sin(2 * np.pi * root * t) + .5 * np.sin(2 * np.pi * root * 1.5 * t)) * .018 * env)
    # Preserve dynamics without hard-clipping the narrator or overlapping effects.
    mix = voice + bed * .8
    peak = float(np.max(np.abs(mix))) if len(mix) else 0
    return mix * min(1.0, .95 / max(peak, 1e-9))

def words(img, text, y, size, key=True):
    W = img.width; d = ImageDraw.Draw(img); f = caption_font(int(W * size)); sw = max(2, W // 120)
    lines, line = [], []
    for w in text.split():
        if line and d.textlength(' '.join(line + [w]), font=f) > W * .84: lines.append(line); line = []
        line.append(w)
    lines.append(line)
    for l in lines:
        x = (W - d.textlength(' '.join(l), font=f)) / 2
        for w in l:
            hot = key and w.lower().strip('.,!?:\'') in KEY
            d.text((x, y), w, font=f, anchor='lm', fill=(255, 210, 70) if hot else 'white', stroke_width=sw, stroke_fill='black')
            x += d.textlength(w + ' ', font=f)
        y += int(W * size * 1.35)

def bigword(img, w, y):
    W = img.width; d = ImageDraw.Draw(img); size = int(W * .15)
    while d.textlength(w, font=caption_font(size)) > W * .86: size -= 4
    d.text((W / 2, y), w, font=caption_font(size), anchor='mm', fill=(236, 245, 40), stroke_width=max(3, size // 9), stroke_fill=(10, 10, 10))

def caption_phrase(text,t,lead,length):
    if length<=0 or t<lead or t>=lead+length:return ''
    phrases=chunks(text)
    weights=[sum(len(w)+2 for w in phrase.split()) for phrase in phrases]
    total=sum(weights);elapsed=(t-lead)/length*total
    for phrase,weight in zip(phrases,weights):
        if elapsed<weight:return phrase
        elapsed-=weight
    return ''

def compose_frame(s, i, k, count, lead, length, frames, fps=FPS):
    img = Image.open(f'{frames}/s{i:02d}_{k+1:04d}.png').convert('RGB'); W, H = img.size
    if s.get('split'):
        other = Image.open(f'{frames}/s{i:02d}_b_{k+1:04d}.png').convert('RGB'); crop = (0, H // 4, W, H * 3 // 4)
        both = Image.new('RGB', (W, H)); both.paste(img.crop(crop), (0, 0)); both.paste(other.crop(crop), (0, H // 2))
        img = both; ImageDraw.Draw(img).line([(0, H // 2), (W, H // 2)], fill='white', width=max(2, W // 150))
        words(img, 'WHAT HAPPENED', int(H * .05), .055, False); words(img, 'WHAT ALMOST DID', int(H * .55), .055, False)
    u = k / count
    black=bool(s.get('blackout') and u>s['blackout'])
    if black:img=Image.new('RGB',(W,H))
    # Estimated phrase alignment within the measured speech span. No claim of forced alignment.
    phrase=caption_phrase(s['say'],k/fps,lead,length)
    # Keep the physical ticket labels unobstructed during the reveal inserts.
    if phrase:words(img,phrase,int(H*(.83 if s.get("ticket_insert") else .735)),.060)
    u = k / count
    if black:
        card=s.get('card','').split('\n'); words(img, card[0], int(H * .44), .052, False)
        if len(card)>1: words(img, card[1], int(H * .54), .09, False)
    elif 'gold' in s.get('fx', []):
        words(img, '2027', int(H*.15), .17, False)
        if s.get('card') and u > .45: words(img, s['card'], int(H*.26), .056, False)
    elif s.get('card') and u > .45: words(img, s['card'], int(H * .14), .06, False)
    return img

def assemble(story, durs, spans, frames, final):
    """Legacy image sequence export (kept for diagnostics)."""
    shutil.rmtree(final, ignore_errors=True); os.makedirs(final); n=0
    for i,s in enumerate(story['shots']):
        count=round(durs[i]*FPS)
        for k in range(count):
            compose_frame(s,i,k,count,*spans[i],frames).save(f'{final}/{n:05d}.png')
            n+=1

def main():
    path = sys.argv[1]
    with open(path, encoding='utf-8') as f:
        story = json.load(f)
    name = os.path.splitext(os.path.basename(path))[0]
    root = os.path.abspath(os.environ.get('OWIW_WORK_ROOT', os.path.join(HERE, 'work'))); work = os.path.join(root, name); os.makedirs(work, exist_ok=True)
    # Visual-only board is explicitly untimed and has no narration; never export it as a movie.
    require_free_space(work)
    if '--visual-stills' in sys.argv:
        durs = [s['seconds'] for s in story['shots']]
        timing = f'{work}/visual-timing.json'
        with open(timing, 'w') as f: json.dump(durs, f)
        blender = os.environ.get('OWIW_BLENDER') or shutil.which('blender')
        cmd = [blender, '-b', '--python-exit-code', '1', '--python', f'{HERE}/show.py', '--'] if blender else [sys.executable, f'{HERE}/show.py']
        subprocess.run(cmd + [path, timing, f'{work}/visual-stills', '--stills'], check=True)
        print('VISUAL QA ONLY: no narration timing or final export'); return
    from narration_bundle import read_bundle, write_metadata
    from pathlib import Path
    if '--narration-dir' in sys.argv:
        source = Path(sys.argv[sys.argv.index('--narration-dir') + 1]).resolve()
        meta = read_bundle(source, story, voice=VOICE, pitch=PITCH, fps=FPS, rate=SR)
        durs, spans = meta['durations'], meta['speech_spans']
        if source != Path(work).resolve():
            for filename in ('audio.wav', 'narration.json'):
                target = Path(work) / filename
                temp = target.with_suffix(target.suffix + '.importing')
                shutil.copyfile(source / filename, temp)
                os.replace(temp, target)
        print('Validated existing narration bundle; no synthesis called.', flush=True)
    else:
        durs, spans, voice = narrate(story, work)
        sf.write(f'{work}/audio.wav', sound(story, durs, voice), SR)
        normalize_audio(Path(work)/'audio.wav')
        write_metadata(work, story, durs, spans, voice=VOICE, pitch=PITCH, fps=FPS, rate=SR)
    with open(f'{work}/timing.json', 'w') as f:
        json.dump(durs, f)
    print('length %.1fs' % sum(durs), flush=True)
    print('OWIW_EVENT '+json.dumps({'stage':'narration','completed':len(durs),'total':len(durs)}),flush=True)
    if '--audio-only' in sys.argv: return
    # frames are cached per story + settings, so an edited story never reuses stale images
    # Include every scene source, actual audio timing and render settings.
    sig = signature([path, *glob.glob(f'{HERE}/*.py')], {'durations': durs, 'settings': {k: os.environ.get(k) for k in ('OWIW_W', 'OWIW_H', 'OWIW_SAMPLES', 'OWIW_ENGINE', 'OWIW_FPS', 'OWIW_GPU', 'OWIW_DENOISE', 'OWIW_FAST_CPU', 'OWIW_THREADS', 'OWIW_CINEMATIC_GLOW', 'OWIW_NIKO_AVATAR')}})
    frames = f'{work}/frames_{sig}'
    stills = ['--stills'] if '--stills' in sys.argv else []
    if stills: frames = f'{work}/stills'; shutil.rmtree(frames, ignore_errors=True)
    blender = os.environ.get('OWIW_BLENDER') or shutil.which('blender')
    if blender:
        cmd = [blender, '-b', '--python-exit-code', '1', '--python', f'{HERE}/show.py', '--']
    else:
        cmd = [sys.executable, f'{HERE}/show.py']
    print('OWIW_EVENT '+json.dumps({'stage':'animation','completed':0,'total':sum(round(d*FPS)*(2 if s.get('split') else 1) for s,d in zip(story['shots'],durs))}),flush=True)
    if not stills and os.environ.get('OWIW_KEEP_FRAMES','1')=='0':
        from segmented_export import render_segmented
        size=(int(os.environ.get('OWIW_W','540')),int(os.environ.get('OWIW_H','960')))
        export_size=(int(os.environ.get('OWIW_EXPORT_W',str(size[0]))),int(os.environ.get('OWIW_EXPORT_H',str(size[1]))))
        if size!=export_size:raise ValueError('Storage-bounded production requires native render and export dimensions')
        render_segmented(story,durs,spans,cmd,path,f'{work}/timing.json',frames,f'{work}/audio.wav',f'{root}/{name}.mp4',FPS,size)
        return
    subprocess.run(cmd + [path, f'{work}/timing.json', frames] + stills, check=True)
    if stills: print('previews in', frames); return
    from export_video import stream_export
    out = f'{root}/{name}.mp4'
    print('OWIW_EVENT '+json.dumps({'stage':'editing','completed':0,'total':sum(round(d*FPS) for d in durs)}),flush=True)
    stream_export(story, durs, spans, frames, f'{work}/audio.wav', out, FPS,
                  output_size=(int(os.environ.get('OWIW_EXPORT_W',os.environ.get('OWIW_W','540'))),int(os.environ.get('OWIW_EXPORT_H',os.environ.get('OWIW_H','960')))),
                  source_size=(int(os.environ.get('OWIW_W','540')),int(os.environ.get('OWIW_H','960'))))
    if os.environ.get('OWIW_KEEP_FRAMES','1') == '0':
        shutil.rmtree(frames)  # only this verified export's generated source frames
    print('DONE', out)

if __name__ == '__main__': main()

