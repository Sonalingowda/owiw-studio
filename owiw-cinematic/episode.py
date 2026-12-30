"""Turns a story file + measured line durations into animated Blender shots.
Usage: python episode.py story.json timing.json outdir [--stills]"""
import bpy, sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cast, stage
from cast import box, mat, cloth, empty, strand

FPS = 12   # animated "on twos": suits the toy look and halves render time

def street():
    box((0, 0, -.1), (40, 60, .2), mat('2b3040', .8), bevel=0)
    box((0, 0, .005), (3.2, 60, .02), mat('555866', .85, .3, 8), bevel=0)
    random.seed(4)
    for side in (-1, 1):
        for i in range(6):
            y = -4 + i * 3.6; h = random.uniform(2.6, 3.8); x = side * 3.6
            box((x, y, h / 2), (2.2, 3.0, h), mat(random.choice(['7b4f5c', '4f6478', '8a6a4a', '566b55']), .85), bevel=.08)
            box((x, y, h + .15), (2.5, 3.3, .3), mat('d9dde8', .7), bevel=.14)
            for z in (1.1, 2.1):
                for dy in (-.7, .7):
                    box((x - side * 1.12, y + dy, z), (.06, .55, .6), mat('ffc56b', emit=2.5), bevel=.02)
        for i in range(4):
            y = -2 + i * 4.5
            box((side * 1.9, y, 1.3), (.1, .1, 2.6), mat('1c1d24', .4), bevel=.02)
            box((side * 1.9, y, 2.7), (.28, .28, .26), mat('ffd58a', emit=6), bevel=.06)
    for _ in range(260):
        box((random.uniform(-3, 3), random.uniform(-6, 9), random.uniform(0, 4.5)), (.022, .022, .022), mat('ffffff', emit=.8), bevel=0)
    stage.lights((.65, .72, 1), (1, .7, .45), .8, (.05, .07, .14))

def shop():
    box((0, 0, -.1), (20, 20, .2), mat('3a2a22', .7, .4, 12), bevel=0)
    stage.wall('1f3b3c', 2.6)
    random.seed(9)
    for z in (.9, 1.8, 2.7, 3.6):
        box((0, 2.35, z), (6.4, .42, .08), mat('6a472f', .6), bevel=.015)
        for i in range(15):
            x = -2.9 + i * .41 + random.uniform(-.05, .05); h = random.uniform(.24, .46)
            box((x, 2.3, z + .04 + h / 2), (.24, .24, h), mat(random.choice(['47c6d6', 'e0a84a', 'a56fd0', '6fbf73']), .15, emit=1.1), bevel=.07)
            box((x, 2.3, z + .08 + h), (.17, .17, .07), mat('2a1d16', .5), bevel=.02)
    stage.lights((1, .78, .55), (.55, .85, .95), 1.25, (.12, .13, .15))

def home():
    box((0, 0, -.1), (20, 20, .2), mat('7a5238', .65, .25, 6), bevel=0)
    stage.wall('b98d6a', 2.4)
    box((0, -.2, .012), (3.6, 2.6, .02), cloth('7d3b3b'), bevel=0)
    box((1.75, 2.28, 2.5), (1.5, .08, 1.7), mat('6a472f'), bevel=.02)
    box((1.75, 2.23, 2.5), (1.3, .05, 1.5), mat('1d2a55', emit=.8), bevel=0)
    for dim in ((.07, .05, 1.5), (1.3, .05, .07)): box((1.75, 2.19, 2.5), dim, mat('6a472f'), bevel=.01)
    for i in range(3):
        box((-2.0 + i * .75, 2.28, 2.6 + (i % 2) * .25), (.55, .06, .7), mat('3b2a1f'), bevel=.02)
        box((-2.0 + i * .75, 2.23, 2.6 + (i % 2) * .25), (.43, .04, .56), mat(['d8c9a8', 'a9c0c4', 'cdb0a0'][i]), bevel=0)
    for x, z, d in ((1.9, .45, (1.3, .9, .5)), (1.9, 1.15, (1.3, .25, 1.1)), (1.2, .7, (.25, .9, .55)), (2.6, .7, (.25, .9, .55))):
        box((x, 1.7 if d[1] > .5 else 2.1, z), d, cloth('45664f'), bevel=.12)
    box((-2.1, 1.7, .9), (.09, .09, 1.8), mat('2c2019'), bevel=.01)
    box((-2.1, 1.7, 1.95), (.6, .6, .46), mat('ffcf87', emit=2.2), bevel=.06)
    stage.lights((1, .86, .68), (.6, .68, 1), .85, (.12, .09, .08))

SETS = dict(street=street, shop=shop, home=home)

def phone(parent):
    g = empty('phone', (0, 0, 0), parent)
    box((0, 0, 0), (.22, .05, .38), mat('15161b', .2), g, .025)
    box((0, -.029, 0), (.18, .008, .32), mat('6fe0ff', emit=2.5), g, .004)
    return g

def clock():
    c = empty('clock', (0, 1.6, 3.15))
    gold = mat('d9a441', .3, emit=.6)
    strand([(.5 * math.cos(i * math.tau / 16), 0, .5 * math.sin(i * math.tau / 16)) for i in range(17)], .05, gold, c)
    hands = [empty('h', (0, -.02, 0), c) for _ in range(2)]
    box((0, 0, .17), (.045, .03, .34), gold, hands[0], .008); box((0, 0, .12), (.06, .03, .24), gold, hands[1], .008)
    return hands

def build(shot, frames):
    stage.reset(); SETS[shot['set']]()
    names = list(shot['cast']); people = {}
    for i, n in enumerate(names):
        if len(names) == 1: x, y, face = 0, 0, 0
        else: x, y, face = [(-.62, 0, .45), (.66, .35, -.45)][i]
        if shot['set'] == 'shop' and n == 'null': y = .95
        c = cast.Character(n, (x, y, 0), face); c.expression(shot['cast'][n]); people[n] = c
    if shot['set'] == 'shop' and 'null' in people:
        box((.75, .25, .50), (1.5, .55, 1.0), mat('5a3a28', .5), bevel=.05); box((.75, .25, 1.03), (1.65, .68, .09), mat('2d1c14', .35), bevel=.02)
    lead = people[names[0]]
    hands = clock() if shot.get('prop') == 'clock' else None
    action = shot.get('action', 'stand'); held = None
    if shot.get('prop') == 'phone':
        held = phone(lead.root)
        lead.shoulders[1].rotation_euler.x = -.45; lead.elbows[1].rotation_euler.x = -1.25
        held.location = (.45, -.55, 1.50)
    # camera: target follows the face of the subject
    h = cast.SPECS[names[0]]['h']; kind = shot.get('camera', 'medium')
    if action == 'walk':   pos, tgt, lens = (1.5, -7.2, 2.2), (0, 0, 1.45), 55
    elif kind == 'wide':   pos, tgt, lens = (0, -8.6, 2.6), (0, .3, 1.65), 50
    elif kind == 'close':  pos, tgt, lens = (.55, -4.7, 2.25), (lead.root.location.x, 0, 2.06 * h), 70
    else:                  pos, tgt, lens = (-.5, -7.0, 2.3), (0, 0, 1.7), 55
    cam = stage.camera(pos, tgt, lens)

    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames; sc.render.fps = FPS
    def key(o, path, f): o.keyframe_insert(path, frame=f)
    for f in range(1, frames + 1):
        t = (f - 1) / FPS; u = (f - 1) / max(1, frames - 1)
        for n, c in people.items():
            phase = sum(map(ord, n))
            c.body.location.z = .012 * math.sin(t * 2.4 + phase); key(c.body, 'location', f)
            c.head.rotation_euler = (.035 * math.sin(t * 1.7 + phase), .03 * math.sin(t * 1.1), .10 * math.sin(t * .9 + phase))
            if action == 'drop' and c is lead:
                k = min(1, u * 3); c.head.rotation_euler.x = .22 * k; c.head.rotation_euler.z += .02 * math.sin(t * 22) * k
            key(c.head, 'rotation_euler', f)
            if int((t + phase % 7 * .3) * FPS) % (FPS * 3) == 0: blink = .12
            else: blink = 1.0 if n == 'null' or shot['cast'][n] not in ('surprised', 'scared') else 1.35
            for e in c.eyes: e.scale.z = blink; key(e, 'scale', f)
        if action == 'walk':
            step = t * 6.5
            lead.root.location.y = 2.0 - 1.1 * t; key(lead.root, 'location', f)
            for i, s in enumerate((1, -1)):
                lead.hips[i].rotation_euler.x = .50 * s * math.sin(step)
                if not getattr(lead, 'rigid_legs', False): lead.knees[i].rotation_euler.x = .65 * max(0, -s * math.cos(step))
                lead.shoulders[i].rotation_euler.x = -.42 * s * math.sin(step)
                lead.elbows[i].rotation_euler.x = -.25
                for o in [lead.hips[i], lead.shoulders[i], lead.elbows[i]] + ([lead.knees[i]] if not getattr(lead, 'rigid_legs', False) else []): key(o, 'rotation_euler', f)
            lead.body.location.z = .045 * abs(math.cos(step)); key(lead.body, 'location', f)
        if action == 'drop':
            q = max(0, t - .5)
            z = max(.05, 1.50 - 4.9 * q * q)
            held.location = (.45, -.55, z); held.rotation_euler = (min(1.45, q * 5), 0, q if z > .05 else .6)
            key(held, 'location', f); key(held, 'rotation_euler', f)
            k = min(1, q * 2.5)
            lead.shoulders[1].rotation_euler.x = -.45 - .25 * k; key(lead.shoulders[1], 'rotation_euler', f)
        if hands:
            hands[0].rotation_euler.y = t * 3.0; hands[1].rotation_euler.y = t * .5
            for o in hands: key(o, 'rotation_euler', f)
        # slow push-in so no shot is ever still
        cam.location = [p + (g - p) * .12 * u for p, g in zip(pos, tgt)]; key(cam, 'location', f)

def main():
    args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    story = json.load(open(args[0])); timing = json.load(open(args[1])); out = os.path.abspath(args[2])
    os.makedirs(out, exist_ok=True)
    stills = '--stills' in sys.argv
    for i, (shot, secs) in enumerate(zip(story['shots'], timing)):
        frames = round(secs * FPS)
        build(shot, frames)
        stage.render_settings(int(os.environ.get('OWIW_W', 540)), int(os.environ.get('OWIW_H', 960)), int(os.environ.get('OWIW_SAMPLES', 16)))
        sc = bpy.context.scene
        sc.render.use_overwrite = '--resume' not in sys.argv   # keep finished frames
        if stills:
            sc.frame_set(max(1, int(frames * .7))); sc.render.filepath = f'{out}/still{i:02d}.png'
            bpy.ops.render.render(write_still=True)
        else:
            sc.render.filepath = f'{out}/s{i:02d}_'
            bpy.ops.render.render(animation=True)
        print('SHOT DONE', i, flush=True)

main()
