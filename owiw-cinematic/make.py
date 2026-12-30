"""One command: story.json -> narrated, captioned 9:16 MP4.
  python make.py stories/wasted_hours.json            full render
  python make.py stories/wasted_hours.json --stills   one quick preview frame per shot"""
import sys, os, json, math, glob, subprocess, shutil, urllib.request, hashlib
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
from kokoro_onnx import Kokoro

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE, SPEED, PITCH = os.environ.get('OWIW_VOICE', 'am_puck'), 0.92, 1.10
FPS = 12
BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'

MODEL_SHA256 = {
    'kokoro-v1.0.int8.onnx': '6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb',
    'voices-v1.0.bin': 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d',
}
def model(name):
    p = os.path.join(os.environ.get('OWIW_MODEL_DIR', os.path.join(HERE, 'models')), name)
    expected = MODEL_SHA256[name]
    def verify(path):
        with open(path, 'rb') as f:
            return hashlib.file_digest(f, 'sha256').hexdigest() == expected
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); print('downloading', name, flush=True)
        urllib.request.urlretrieve(BASE + name, p + '.part')
        if not verify(p + '.part'): raise RuntimeError('Kokoro checksum mismatch: ' + name)
        os.replace(p + '.part', p)
    if not verify(p): raise RuntimeError('Kokoro checksum mismatch: ' + name)
    return p

def ffmpeg(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

def narrate(story, work):
    tts = Kokoro(model('kokoro-v1.0.int8.onnx'), model('voices-v1.0.bin'))
    durations, spoken, tracks = [], [], []
    for i, shot in enumerate(story['shots']):
        audio, sr = tts.create(shot['say'], voice=VOICE, speed=SPEED, lang='en-us')
        sf.write(f'{work}/raw.wav', audio, sr)
        # raise pitch for a younger voice without changing the pace
        ffmpeg('-i', f'{work}/raw.wav', '-af', f'asetrate={int(sr*PITCH)},aresample={sr},atempo={1/PITCH}', f'{work}/line.wav')
        a, sr = sf.read(f'{work}/line.wav')
        lead, tail = .15, (.9 if i == len(story['shots']) - 1 else .35)
        secs = math.ceil((lead + len(a) / sr + tail) * FPS) / FPS
        buf = np.zeros(round(secs * sr)); n = round(lead * sr); buf[n:n + len(a)] = a[:len(buf) - n]
        durations.append(secs); spoken.append((lead, len(a) / sr)); tracks.append(buf)
    voice = np.concatenate(tracks)
    # quiet original sound bed: low drone, a chime on the phone line, a thud on the twist
    t = np.arange(len(voice)) / sr
    bed = .018 * (np.sin(2*np.pi*55*t) + .6*np.sin(2*np.pi*82.6*t)) * (1 + .4*np.sin(2*np.pi*.13*t))
    def hit(at, freqs, amp, decay):
        k = t - at; m = k >= 0
        for f in freqs: bed[m] += amp * np.sin(2*np.pi*f*k[m]) * np.exp(-k[m] * decay)
    starts = np.cumsum([0] + durations[:-1])
    if len(starts) > 2: hit(starts[2] + durations[2] * .6, (880, 1320), .07, 4)
    hit(starts[-1], (48, 62), .30, 2.2)
    sf.write(f'{work}/audio.wav', np.clip(voice + bed, -1, 1), sr)
    return durations, spoken

def caption_font(size):
    for p in ('/System/Library/Fonts/Supplemental/Arial Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default(size)

def chunks(text):
    """3-4 word caption groups, timed by character share inside each measured line."""
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if len(cur) >= 4 or w[-1] in '.!?,' and len(cur) >= 2: out.append(' '.join(cur)); cur = []
    if cur: out.append(' '.join(cur))
    return out

def caption(img, text):
    W, H = img.size; d = ImageDraw.Draw(img); f = caption_font(int(W * .064))
    lines, line = [], ''
    for w in text.upper().split():
        test = (line + ' ' + w).strip()
        if d.textlength(test, font=f) > W * .84 and line: lines.append(line); line = w
        else: line = test
    lines.append(line)
    y = int(H * .70)   # above the Shorts/Reels buttons and description
    for l in lines:
        d.text((W / 2, y), l, font=f, anchor='mm', fill='white', stroke_width=max(3, W // 110), stroke_fill='black')
        y += int(W * .085)

def main():
    path = sys.argv[1]; story = json.load(open(path)); stills = '--stills' in sys.argv
    work = os.path.join(HERE, 'work', os.path.splitext(os.path.basename(path))[0])
    os.makedirs(work, exist_ok=True)
    durations, spoken = narrate(story, work)
    json.dump(durations, open(f'{work}/timing.json', 'w'))
    print('length %.1fs' % sum(durations))
    frames = f'{work}/' + ('stills' if stills else 'frames')
    if '--resume' not in sys.argv: shutil.rmtree(frames, ignore_errors=True)
    os.makedirs(frames, exist_ok=True)
    subprocess.run([sys.executable, f'{HERE}/episode.py', path, f'{work}/timing.json', frames] + [a for a in sys.argv[2:] if a in ('--stills', '--resume')], check=True)
    if stills: print('previews in', frames); return
    n = 0; final = f'{work}/captioned'; shutil.rmtree(final, ignore_errors=True); os.makedirs(final)
    for i, shot in enumerate(story['shots']):
        parts = chunks(shot['say']); total = sum(map(len, parts)); lead, length = spoken[i]
        files = sorted(glob.glob(f'{frames}/s{i:02d}_*.png'))
        for k, fp in enumerate(files):
            t = (k / FPS - lead) / length; acc = 0; text = None
            for p in parts:
                if acc / total <= t < (acc + len(p)) / total: text = p
                acc += len(p)
            img = Image.open(fp).convert('RGB')
            if text: caption(img, text)
            img.save(f'{final}/{n:05d}.png'); n += 1
    out = f'{work}.mp4'
    ffmpeg('-framerate', str(FPS), '-i', f'{final}/%05d.png', '-i', f'{work}/audio.wav',
           '-vf', 'scale=1080:1920:flags=lanczos', '-r', '24', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p',
           '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out)
    print('DONE', out)

if __name__ == '__main__': main()
