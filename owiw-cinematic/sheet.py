"""Niko turnaround + expression sheet."""
import bpy, sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import cast, stage
from PIL import Image, ImageDraw
out = os.path.join(here, 'reports'); os.makedirs(out, exist_ok=True)
def shot(name, e, face, pos, tgt, lens, w, h):
    stage.reset(); c = cast.Character(name, (0, 0, 0), face); c.expression(e)
    stage.box_floor('8a888b'); stage.wall('8a888b', 3.0); stage.lights(); stage.camera(pos, tgt, lens)
    stage.render_settings(w, h, 24); p = f'{out}/_{e}_{int(face*10)}_{h}.png'
    bpy.context.scene.render.filepath = p; bpy.ops.render.render(write_still=True)
    im = Image.open(p).convert('RGB'); os.remove(p); return im
top = [shot('niko', 'smirk', f, (0, -7.5, 2.0), (0, 0, 1.35), 70, 400, 640) for f in (0, -.55, -1.57)]
exps = ['neutral', 'happy', 'surprised', 'scared', 'worried', 'confused']
bot = [shot('niko', e, -.2, (0, -4.2, 2.25), (0, 0, 2.22), 85, 400, 400) for e in exps]
sheet = Image.new('RGB', (1200, 1440), (30, 30, 34)); d = ImageDraw.Draw(sheet)
for i, im in enumerate(top): sheet.paste(im, (i * 400, 0))
for i, (e, im) in enumerate(zip(exps, bot)):
    x, y = (i % 3) * 400, 640 + (i // 3) * 400; sheet.paste(im, (x, y)); d.text((x + 10, y + 10), e, fill='white')
sheet.save(f'{out}/niko_sheet.png')
