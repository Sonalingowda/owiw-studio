"""Shared helpers for build.py: model download/verify, ffmpeg, caption text and fonts."""
import os, subprocess, hashlib, urllib.request
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
MODEL_SHA256 = {
    'kokoro-v1.0.int8.onnx': '6e742170d309016e5891a994e1ce1559c702a2ccd0075e67ef7157974f6406cb',
    'voices-v1.0.bin': 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d',
}
def ffmpeg(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)

def model(name):
    p = os.path.join(os.environ.get('OWIW_MODEL_DIR', os.path.join(HERE, 'models')), name)
    expected = MODEL_SHA256[name]
    def verify(path):
        with open(path, 'rb') as f:
            h = hashlib.sha256()
            for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
            return h.hexdigest() == expected
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True); print('downloading', name, flush=True)
        urllib.request.urlretrieve(BASE + name, p + '.part')
        if not verify(p + '.part'): raise RuntimeError('Kokoro checksum mismatch: ' + name)
        os.replace(p + '.part', p)
    if not verify(p): raise RuntimeError('Kokoro checksum mismatch: ' + name)
    return p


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
