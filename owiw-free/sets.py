"""Animated sets. Each builder returns update(frame, seconds) so the world keeps moving."""
import bpy, math, random
import cast, stage
from cast import box, mat, cloth, empty, strand

def ball(loc, r, m, parent=None):
    me = bpy.data.meshes.get('ico_' + m.name)
    if not me:
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1)
        for f in bm.faces: f.smooth = True
        me = bpy.data.meshes.new('ico_' + m.name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = cast.link(bpy.data.objects.new('ball', me), parent); o.location = loc; o.scale = (r, r, r); return o

def pane(tint=(.85, .95, 1)):
    """Cheap clear glass: mostly transparent with a glossy rim."""
    m = bpy.data.materials.new('glass'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); mix = nt.nodes.new('ShaderNodeMixShader')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (*tint, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .08
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = .22
    mix.inputs['Fac'].default_value = .075; nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0]); return m

def cyl(loc, r, h, m, parent=None, seg=20):
    v = [(r * math.cos(i * math.tau / seg), r * math.sin(i * math.tau / seg), z) for z in (0, h) for i in range(seg)]
    f = [(i, (i + 1) % seg, (i + 1) % seg + seg, i + seg) for i in range(seg)]
    if m.name != 'glass': f.extend([tuple(reversed(range(seg))), tuple(range(seg, 2*seg))])
    me = bpy.data.meshes.new('c'); me.from_pydata(v, [], f); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = cast.link(bpy.data.objects.new('c', me), parent); o.location = loc; return o

def jar(loc, color, rng, parent=None):
    """Glass memory jar with a swirling light inside."""
    g = empty('jar', loc, parent); r = rng.uniform(.12, .15); h = rng.uniform(.34, .46)
    cyl((0, 0, 0), r, h, GLASS, g); cyl((0, 0, h), r * .62, .05, GLASS, g)
    cyl((0, 0, h + .04), r * .7, .07, mat('8a6a3a', .35), g); ball((0, 0, h + .12), r * .25, mat('b08a48', .3), g)
    cyl((0, 0, 0), r * 1.04, .035, mat('8a6a3a', .35), g)
    wisp = empty('wisp', (0, 0, h * .45), g); glow = mat(color, emit=9)
    pts = [(math.cos(i * 1.25) * r * .55 * math.sin(math.pi * (i + .5) / 9), math.sin(i * 1.25) * r * .55, (i - 4) * h * .075) for i in range(9)]
    strand(pts, .013, glow, wisp); ball((0, 0, 0), r * .27, glow, wisp)
    for i in range(3): ball((rng.uniform(-r, r) * .6, rng.uniform(-r, r) * .5, rng.uniform(-h, h) * .3), .012, glow, wisp)
    return g, wisp

def pine(loc, s):
    g = empty('pine', loc); box((0, 0, .25 * s), (.16 * s, .16 * s, .5 * s), mat('4a3124'), g)
    for i, w in enumerate((1.2, .95, .68, .4)):
        z = (.65 + i * .42) * s
        box((0, 0, z), (w * s, w * s, .5 * s), cloth('1f4436'), g, .03, taper=.18)
        box((0, 0, z + .17 * s), (w * .34 * s, w * .34 * s, .14 * s), mat('e6ecf5', .6), g, .05, taper=.3)

def house(x, y, side, rng, snow=True):
    w, d, h = 2.3, 2.8, rng.uniform(2.5, 3.5)
    wall = rng.choice(['8d5560', '4d6b86', 'a07a52', '5d7a62', '75618c'])
    box((x, y, h / 2), (w, d, h), mat(wall, .85, .3, 14), bevel=.05)
    # gable roof with snow
    for sx in (-1, 1):
        box((x + sx * .60, y, h + .52), (1.55, d + .35, .16), mat('39313f', .8), bevel=.04, rot=(0, sx * .70, 0))
        if snow:box((x + sx * .62, y, h + .64), (1.50, d + .42, .13), mat('e9eef7', .55, .5, 9), bevel=.06, rot=(0, sx * .70, 0))
    box((x, y, h + .35), (1.2, d - .1, .75), mat(wall, .85), bevel=.02, taper=.1)
    box((x + .5, y + .7, h + 1.0), (.34, .34, .8), mat('6e4038', .9, .5, 20), bevel=.03)
    face = x - side * (w / 2)
    for z in (1.15, h - .65):
        for dy in (-.72, .72):
            if z < 1.5 and dy > 0: continue
            lit = rng.random() < .75
            box((face - side * .03, y + dy, z), (.08, .72, .76), mat('e8ded0', .7), bevel=.02)
            box((face - side * .07, y + dy, z), (.05, .58, .62), mat('ffbe63', emit=3.0) if lit else mat('16233f', .2), bevel=.008)
            box((face - side * .10, y + dy, z), (.03, .045, .62), mat('e8ded0'), bevel=.004)
            box((face - side * .10, y + dy, z), (.03, .58, .045), mat('e8ded0'), bevel=.004)
            box((face - side * .10, y + dy, z - .42), (.18, .82, .09), mat('f0f3fa', .6), bevel=.04)
    box((face - side * .05, y + .65, .72), (.1, .78, 1.44), mat('5a3526', .6), bevel=.03)
    ball((face - side * .12, y + .42, .72), .045, mat('e0b050', .25))
    box((face - side * .14, y + .65, 1.52), (.22, .9, .1), mat('f0f3fa', .6), bevel=.04)

def snowfall(n, xr, yr, top, seed=2):
    rng = random.Random(seed); m = mat('f4f7ff', .4, emit=.55)
    flakes = [(ball((0, 0, 0), rng.choice([.009, .012, .016, .022]), m), rng.uniform(*xr), rng.uniform(*yr),
               rng.uniform(0, top), rng.uniform(.45, .95), rng.uniform(0, 6.3)) for _ in range(n)]
    def update(f, t):
        for o, x, y, z, v, p in flakes:
            o.location = (x + .14 * math.sin(t * 1.3 + p) + .12 * t, y + .08 * math.cos(t + p), (z - v * t) % top)
            o.keyframe_insert('location', frame=f)
    return update

def street():
    rng = random.Random(4)
    box((0, 0, -.1), (60, 90, .2), mat('dfe6f2', .7, .6, 3), bevel=0)
    box((0, 0, .005), (3.0, 90, .02), mat('2f333f', .35, .5, 5), bevel=0)
    for y in range(-8, 24, 2): box((0, y, .02), (.09, .8, .012), mat('c9b98a', .6), bevel=0)
    for side in (-1, 1):
        box((side * 1.68, 0, .07), (.36, 90, .14), mat('9aa0ae', .8, .5, 10), bevel=.03)
        for i in range(6):
            if not (side==1 and i==3): house(side * 4.0, -3.5 + i * 3.9, side, rng)
        for i in range(5):
            y = -1.6 + i * 4.3 + (0 if side < 0 else 2.0)
            box((side * 1.95, y, 1.35), (.09, .09, 2.7), mat('15161c', .4), bevel=.02)
            box((side * 1.80, y, 2.68), (.38, .07, .07), mat('15161c', .4), bevel=.01)
            ball((side * 1.62, y, 2.56), .13, mat('ffd48a', emit=14))
            l = bpy.data.lights.new('p', 'POINT'); l.energy = 55; l.color = (1, .68, .36); l.shadow_soft_size = .2
            cast.link(bpy.data.objects.new('p', l)).location = (side * 1.45, y, 2.45)
        for i in range(9):
            pine((side * (2.45 + rng.uniform(0, .25)), .4 + i * 3.9, 0), rng.uniform(.55, .85))
        for i in range(30):
            ball((side * rng.uniform(1.95, 2.6), rng.uniform(-6, 20), -.02), rng.uniform(.1, .26), mat('e6ecf5', .6))
        # string lights across the street
    for y in (3.2, 9.5):
        pts = [(-2.7 + i * .45, y, 3.6 - .45 * math.sin(math.pi * i / 12)) for i in range(13)]
        strand(pts, .008, mat('111111'), None)
        for i, p in enumerate(pts[1:-1]):
            ball((p[0], p[1], p[2] - .07), .055, mat(['ff5d5d', 'ffd15c', '64e0a0', '6fb8ff'][i % 4], emit=7))
    for x, z in ((-9, 2.5), (-5, 4.4), (0, 3.2), (6, 4.8), (10, 2.8)):
        box((x, 30, z), (4.5, 3, z * 2), mat('1a2340', 1), bevel=.1)
        for _ in range(16):
            box((x + rng.uniform(-1.8, 1.8), 28.45, rng.uniform(.6, z * 2 - .6)), (.22, .05, .32), mat('ffcf7a', emit=1.6), bevel=0)
    # Permanent park pocket and clock landmark, identical world coordinates across shots.
    box((4,8.2,.10),(2.7,3.4,.16),mat('78908a',.8),bevel=.04)
    for x in (3.15,4.85):
        box((x,8.6,.36),(.18,1.25,.12),mat('75533d'),bevel=.02)
        for y in (8.05,9.15): box((x,y,.22),(.13,.13,.44),mat('323743'),bevel=.014)
    box((4,8.5,1.55),(.28,.28,3.1),mat('4b5867'),bevel=.03)
    box((4,8.5,3.03),(.85,.85,.85),mat('9b8058'),bevel=.06)
    for dx in (-.445,.445): box((4+dx,8.5,3.03),(.05,.59,.59),mat('ffdba0',emit=1.5),bevel=.035)
    # Vehicle with fixed route and visible wheels; not jittered or regenerated per shot.
    car=empty('town_delivery_vehicle',(1.05,20,0))
    box((0,0,.47),(.92,1.75,.57),mat('526c85',.38),car,.075)
    box((0,.08,.87),(.81,.90,.39),mat('263744',.25),car,.07,taper=.85)
    for sx in (-1,1):
        for y in (-.54,.54): ball((sx*.48,y,.26),.21,mat('24262b'),car).scale=(.12,.21,.21)
        box((sx*.29,-.89,.48),(.18,.06,.12),mat('fff0bb',emit=5),car,.03)
    ball((-4.5, 34, 12), 1.0, mat('eef2ff', emit=2.2))
    stage.wall('121a36', 36)
    stage.lights((.55, .65, 1), (1, .72, .48), .55, (.045, .065, .15))
    snow=snowfall(520, (-3.6, 3.6), (-6, 11), 5.0)
    def update(f,t):
        snow(f,t)
        car.location.y=20-(t*1.05)%24; car.keyframe_insert('location',frame=f)
    return update

def shop():
    global GLASS
    rng = random.Random(9); GLASS = pane()
    for i in range(14):     # plank floor
        box((-4.5 + i * .7, 0, -.1), (.685, 16, .2), mat(['4a2f22', '553828', '422a1f'][i % 3], .42, .25, 9), bevel=.008)
    stage.wall('14302f', 2.75)
    wood = mat('5c3823', .45, .3, 14); wisps = []
    for x in (-3.1, -1.04, 1.04, 3.1): box((x, 2.4, 2.1), (.14, .55, 4.2), wood, bevel=.03)
    box((0, 2.4, 4.25), (6.5, .65, .22), wood, bevel=.05)
    colors = ['4fe3f0', 'ffb347', 'c17bff', '7dffa0', 'ff7a9c']
    for z in (.55, 1.38, 2.21, 3.04):
        box((0, 2.36, z), (6.3, .5, .075), wood, bevel=.015)
        for i in range(12):
            x = -2.78 + i * .505 + rng.uniform(-.04, .04)
            if min(abs(x + 1.04), abs(x - 1.04)) < .2: continue
            _, w = jar((x, 2.30, z + .04), rng.choice(colors), rng); wisps.append((w, rng.uniform(0, 6.3)))
    # floating jars, hanging lamp, dust
    floaters = []
    for x, y, z, c in ((-1.45, 1.1, 2.75, '4fe3f0'), (1.5, .7, 2.95, 'c17bff')):
        g, w = jar((x, y, z), c, rng); floaters.append((g, z, rng.uniform(0, 6))); wisps.append((w, 1.0))
    for x in (-1.7, 1.7):
        box((x, 1.2, 4.1), (.015, .015, 1.0), mat('111111'), bevel=0)
        box((x, 1.2, 3.55), (.42, .42, .24), mat('2a1b12', .4), bevel=.05, taper=.5)
        ball((x, 1.2, 3.42), .09, mat('ffcf87', emit=22))
        stage.area((x, 1.0, 3.3), 38, .4, (1, .7, .4), (x * .4, .6, 1.2))
    dust = [(ball((0, 0, 0), .006, mat('ffd9a0', emit=2)), rng.uniform(-2.5, 2.5), rng.uniform(-1.5, 1.8), rng.uniform(.4, 3.6), rng.uniform(0, 6)) for _ in range(90)]
    stage.lights((1, .8, .6), (.5, .85, .95), .8, (.07, .09, .11))
    def update(f, t):
        for w, p in wisps:
            w.rotation_euler.z = t * 1.6 + p; w.keyframe_insert('rotation_euler', frame=f)
            s = 1 + .14 * math.sin(t * 2.3 + p); w.scale = (s, s, s); w.keyframe_insert('scale', frame=f)
        for g, z, p in floaters:
            g.location.z = z + .09 * math.sin(t * 1.4 + p); g.rotation_euler.y = .12 * math.sin(t + p)
            g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)
        for o, x, y, z, p in dust:
            o.location = (x + .1 * math.sin(t * .5 + p), y, z + .08 * math.cos(t * .4 + p)); o.keyframe_insert('location', frame=f)
    return update

def counter():
    wood = mat('4a2a1a', .35, .2, 20)
    box((.78, .30, .50), (1.55, .55, 1.0), wood, bevel=.04)
    box((.78, .30, 1.04), (1.72, .70, .09), mat('7a4a2a', .25), bevel=.025)
    for x in (.34, .78, 1.22): box((x, .015, .50), (.36, .03, .68), mat('5c3520', .4), bevel=.012)
    # lantern lights the shopkeeper's face from below
    cyl((1.42, .22, 1.09), .10, .26, GLASS); ball((1.42, .22, 1.20), .05, mat('ffc066', emit=18))
    box((1.42, .22, 1.37), (.24, .24, .06), mat('b08a48', .3), bevel=.02, taper=.5)
    l = bpy.data.lights.new('p', 'POINT'); l.energy = 30; l.color = (1, .65, .35); l.shadow_soft_size = .1
    cast.link(bpy.data.objects.new('p', l)).location = (1.3, .05, 1.35)
    stage.area((2.3, 1.5, 3.0), 260, .6, (.35, .85, 1), (.66, .9, 1.9)).name = 'rim_shop'     # rim light
    stage.area((-.6, 1.6, 2.8), 170, .5, (.75, .45, 1), (.66, .9, 1.8)).name = 'rim_shop_fill'

def home():
    rng = random.Random(6)
    for i in range(14): box((-4.5 + i * .7, 0, -.1), (.685, 16, .2), mat(['8a5c3c', '7a5036', '936444'][i % 3], .45, .2, 8), bevel=.008)
    stage.wall('a9765a', 2.4)
    box((0, 2.27, .55), (9, .08, 1.1), mat('6d432c', .6), bevel=.02)
    box((0, -.2, .012), (3.6, 2.6, .02), cloth('7d3b3b'), bevel=0)
    # window with night snow
    box((1.55, 2.28, 2.45), (1.7, .08, 1.9), mat('5a3a28'), bevel=.03)
    box((1.55, 2.23, 2.45), (1.5, .05, 1.7), mat('223466', emit=.9), bevel=0)
    flakes = [(ball((0, 2.19, 0), .012, mat('ffffff', emit=1.5)), rng.uniform(.85, 2.25), rng.uniform(0, 1.6), rng.uniform(.2, .5)) for _ in range(45)]
    for dim in ((.08, .06, 1.7), (1.5, .06, .08)): box((1.55, 2.17, 2.45), dim, mat('5a3a28'), bevel=.01)
    for sx in (-1, 1): box((1.55 + sx * 1.0, 2.14, 2.4), (.34, .12, 2.1), cloth('8c3f38'), bevel=.09)
    for i in range(3):
        z = 2.55 + (i % 2) * .3
        box((-1.9 + i * .75, 2.28, z), (.55, .06, .7), mat('3b2a1f'), bevel=.02)
        box((-1.9 + i * .75, 2.23, z), (.43, .04, .56), mat(['d8c9a8', 'a9c0c4', 'cdb0a0'][i]), bevel=0)
    # fireplace
    box((-1.8, 2.1, .75), (1.5, .45, 1.5), mat('7d5a4c', .9, .7, 9), bevel=.04)
    box((-1.8, 1.86, .55), (.85, .1, .85), mat('120a07', 1), bevel=0)
    box((-1.8, 2.0, 1.55), (1.75, .6, .12), mat('4a2e20', .4), bevel=.03)
    flames = [ball((-2.05 + i * .12, 1.78, .3), .09, mat(['ff6a1f', 'ffb02e', 'ff8a22'][i % 3], emit=2.6)) for i in range(5)]
    fl = bpy.data.lights.new('fire', 'POINT'); fl.color = (1, .45, .15); fl.energy = 60; fl.shadow_soft_size = .3
    cast.link(bpy.data.objects.new('fire', fl)).location = (-1.7, 1.45, .6)
    for x, z, d in ((1.9, .45, (1.3, .9, .5)), (1.9, 1.05, (1.3, .25, 1.0)), (1.2, .7, (.25, .9, .55)), (2.6, .7, (.25, .9, .55))):
        box((x, 1.65 if d[1] > .5 else 2.0, z), d, cloth('45664f'), bevel=.12)
    stage.lights((1, .84, .66), (.55, .66, 1), .7, (.11, .08, .07))
    def update(f, t):
        for i, o in enumerate(flames):
            o.scale = (.08, .08, .11 + .06 * abs(math.sin(t * 9 + i * 2))); o.location.z = .22 + o.scale.z
            o.keyframe_insert('scale', frame=f); o.keyframe_insert('location', frame=f)
        fl.energy = 55 + 14 * math.sin(t * 11) * math.sin(t * 5); fl.keyframe_insert('energy', frame=f)
        for o, x, z, v in flakes:
            o.location = (x + .03 * math.sin(t + z * 9), 2.19, 1.65 + (z - v * t) % 1.6); o.keyframe_insert('location', frame=f)
    return update

SETS = dict(street=street, shop=shop, home=home)
GLASS = None
