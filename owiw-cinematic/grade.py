"""Colour grades with emissive bloom, one per story mood.
python grade.py in.png out.png [festival|crisis|flood|day|gold]"""
import subprocess, sys

def chain(balance, sat, contrast, bloom=.55, sigma=16):
    return (f"format=gbrp,split[a][b];[b]curves=all='0/0 {bloom}/0 1/1',gblur=sigma={sigma}[g];[a][g]blend=all_mode=screen,"
            f"curves=all='0/0 0.25/0.22 0.75/0.79 1/1',eq=contrast={contrast}:saturation={sat},colorbalance={balance},"
            "unsharp=5:5:0.55,vignette=PI/6")

LOOKS = {   # teal shadows / warm highlights unless the story says otherwise
    'festival': chain('rs=-.07:bs=.10:rh=.03:bh=-.02', 0.98, 1.05, .6, 14),
    'crisis':   chain('rs=.08:bs=-.02:rm=.10:gm=-.05:bm=-.05:rh=.04', 1.10, 1.10),
    'flood':    chain('rs=-.08:bs=.10:rm=-.05:bm=.07:rh=-.02', 1.02, 1.08),
    'day':      chain('rs=-.02:bs=.03:rh=.03:bh=-.02', 1.14, 1.03, .72, 10),
    'gold':     chain('rs=.02:rm=.05:bm=-.05:rh=.09:gh=.03:bh=-.08', 1.18, 1.04, .48, 20),
}
F = LOOKS['festival']

def pick(shot):
    fx = shot.get('fx', [])
    if shot.get('mood') == 'reveal' or 'gold' in fx or shot.get('revealed'): return 'gold'
    if 'wave' in fx: return 'flood'
    if 'disaster' in fx: return 'crisis'
    return 'festival' if shot.get('night', True) else 'day'

def grade(src, dst, look='festival'):
    """src/dst may be single images or %04d sequences."""
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vf', LOOKS[look], dst], check=True)

if __name__ == '__main__': grade(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else 'festival')
