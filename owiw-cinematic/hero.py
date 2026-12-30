"""Reference frame 1: Niko walks up the cobbled festival street toward the clock tower.
python hero.py out_dir [frame,frame,...]   (W/H/SAMPLES via OWIW_W, OWIW_H, OWIW_SAMPLES)"""
import bpy, sys, os, math, random
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import cast, stage, world, show
from cast import box, mat, cloth, empty, strand
from sets import ball, cyl, pane
from bright import proto, place, cone, prism
FPS = 12; R = random.Random(7)

def glow(c, s): return mat(c, emit=s)
def point(loc, e, col=(1, .62, .3), size=.2):
    l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = size
    cast.link(bpy.data.objects.new('p', l)).location = loc

def surface(name, color, roughness=.65, grain=16, relief=.028):
    """Physically lit procedural material: subtle pigment and micro-roughness variation."""
    cached=bpy.data.materials.get('OWIW '+name+' '+color)
    if cached:return cached
    m=mat(color,roughness).copy();m.name='OWIW '+name+' '+color
    nt=m.node_tree;pr=nt.nodes.get('Principled BSDF')
    coord=nt.nodes.new('ShaderNodeTexCoord')
    noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=grain;noise.inputs['Detail'].default_value=3.0
    nt.links.new(coord.outputs['Object'],noise.inputs['Vector'])
    ramp=nt.nodes.new('ShaderNodeValToRGB');base=cast.rgb(color)
    for el,mul in zip(ramp.color_ramp.elements,(.72,1.15)):
        el.color=tuple(min(1,c*mul) for c in base[:3])+(1,)
    nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac']);nt.links.new(ramp.outputs['Color'],pr.inputs['Base Color'])
    rough=nt.nodes.new('ShaderNodeMapRange');rough.inputs['To Min'].default_value=max(.12,roughness-.17);rough.inputs['To Max'].default_value=min(.95,roughness+.17)
    nt.links.new(noise.outputs['Fac'],rough.inputs['Value']);nt.links.new(rough.outputs['Result'],pr.inputs['Roughness'])
    bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.38;bump.inputs['Distance'].default_value=relief
    nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],pr.inputs['Normal'])
    return m

def cobbles(half=4.2, y1=14):
    box((0, 20, -.12), (60, 80, .16), mat('3a2c2e', .8), bevel=0)
    protos = [proto(f'cob{i}', lambda g, c=c: box((0, 0, 0), (.46, .27, .09), surface('wet cobble',c,.32,24,.018), g, .035)) for i, c in enumerate(('8a6a62', '7b5f5e', '96756a', '6e5658'))]
    y, row = -9.0, 0
    while y < y1:
        x = -half + (row % 2) * .24
        while x < half:
            o = place(R.choice(protos), (x, y, -.02 + R.uniform(-.008, .008)), R.uniform(-.03, .03)); x += .49
        y += .30; row += 1
    for side in (-1, 1): box((side * (half + .3), 3, .06), (.55, 26, .24), mat('9a8078', .6, .5, 12), bevel=.05)
    for _ in range(70): box((R.uniform(-4, -2.5), R.uniform(-7, 3), .045), (.09, .06, .008), mat('e8b62a', .6), bevel=.003, rot=(0, 0, R.uniform(0, 3)))

def shop(x, y, side, wall, awn, tall):
    """side -1 = left of street (front faces +x)."""
    f = -side; d = 3.4; h = tall
    box((x, y, h / 2), (2.4, d, h), surface('stucco',wall,.77,11,.023), bevel=.05)
    fx = x + f * 1.21
    box((fx, y, 1.25), (.06, 2.7, 1.9), glow('ffb347', 1.5), bevel=.01)
    for z in (.65, 1.15, 1.65):
        box((fx + f * .06, y, z), (.12, 2.6, .05), surface('wood', '5a3320',.46,15,.014), bevel=.01)
        for k in range(10):
            ball((fx + f * .10, y - 1.15 + k * .255, z + .12), .10, mat('d98c32', .5)).scale.z *= .7
    for dy in (-1.38, -.45, .45, 1.38): box((fx + f * .14, y + dy, 1.25), (.08, .07, 2.0), mat('4a2a1a', .4), bevel=.01)
    box((fx + f * .1, y, .18), (.22, 2.9, .36), surface('wood', '5a3320',.46,15,.014), bevel=.03)
    for k in range(10):     # striped awning
        c = awn if k % 2 else 'efe3cc'; yy = y - 1.35 + k * .30
        box((fx + f * .42, yy, 2.52), (.95, .30, .07), cloth(c), bevel=.02, rot=(0, f * .45, 0))
        box((fx + f * .86, yy, 2.22), (.04, .27, .2), cloth(c), bevel=.03)
    for k in range(7): ball((fx + f * .80, y - 1.3 + k * .43, 2.02), .06, glow('ffd27a', 14))
    for z in (3.35, 4.6):
        if z + .5 > h: break
        for dy in (-.8, .8):
            box((fx, y + dy, z), (.1, .8, 1.0), mat('3a2418', .6), bevel=.02); box((fx + f * .04, y + dy, z), (.05, .66, .86), glow('ffc46a', 2.2), bevel=.005)
            box((fx + f * .08, y + dy, z), (.03, .05, .86), mat('3a2418'), bevel=.004); box((fx + f * .08, y + dy, z), (.03, .66, .05), mat('3a2418'), bevel=.004)
    for k in range(9): box((fx + f * .22, y - 1.2 + k * .3, 3.0), (.04, .03, .5), mat('15121a', .4), bevel=.005)
    box((fx + f * .22, y, 3.26), (.07, 2.6, .05), mat('15121a', .4), bevel=.01)
    for sx in (-1, 1): box((x + sx * .66, y, h + .34), (1.6, d + .3, .14), surface('slate','5a3a44',.68,26,.015), bevel=.03, rot=(0, sx * .5, 0))
    # Individual carved stone base courses, pilasters, real door and hardware.
    masonry=surface('stone base','75645a',.78,20,.018)
    for dy in (-1.48,1.48):
        box((fx+f*.045,y+dy,h*.5),(.16,.20,h),masonry,bevel=.025)
    for z in (.40,2.84,h-.13):
        box((fx+f*.08,y,z),(.23,3.37,.14),masonry,bevel=.024)
    for n in range(9):
        box((fx+f*.125,y-1.48+n*.365,.10),(.14,.35,.19),masonry,bevel=.021)
    # Window display reads as wood and glass, not a solid luminous wall.
    door_y=y+1.02
    box((fx+f*.17,door_y,1.06),(.12,.66,1.74),surface('door oak','493221',.42,20,.013),bevel=.025)
    box((fx+f*.245,door_y,1.41),(.035,.44,.70),mat('dcad71',.24,emit=.7),bevel=.015)
    box((fx+f*.25,door_y,1.41),(.035,.044,.70),mat('493221'),bevel=.004)
    ball((fx+f*.27,door_y-.22,.93),.042,mat('c7a16a',.28))
    # Roof eaves and layered slate courses.
    for sx in (-1,1):
        for j in range(4):
            dx=.27+j*.30
            box((x+sx*dx,y,h+.68-dx*.55),( .37,3.74,.09),surface('slate','5a3a44',.68,26,.015),bevel=.018,rot=(0,sx*.5,0))
    point((fx + f * .9, y, 1.8), 45)

def leafclump(name, col):
    def build(g):
        r = random.Random(sum(map(ord, name)))
        me = bpy.data.meshes.new(name); v = []; fs = []
        for i in range(70):
            c = [r.gauss(0, .2) for _ in range(3)]; a = r.uniform(0, 6.3); b = r.uniform(-.8, .8); L = r.uniform(.1, .17)
            u = (math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); w = (-math.sin(a) * .45, math.cos(a) * .45, .1)
            n = len(v)
            v += [tuple(c[k] - u[k] * L for k in range(3)), tuple(c[k] + w[k] * L for k in range(3)), tuple(c[k] + u[k] * L for k in range(3)), tuple(c[k] - w[k] * L for k in range(3))]
            fs.append((n, n + 1, n + 2, n + 3))
        me.from_pydata(v, [], fs); me.materials.append(mat(col, .55)); cast.link(bpy.data.objects.new(name, me), g)
    return proto(name, build)

def foliage(leaves, center, spread, n, s=1.0):
    for _ in range(n):
        place(R.choice(leaves), tuple(center[k] + R.gauss(0, spread[k]) for k in range(3)), R.uniform(0, 6), s * R.uniform(.8, 1.25))

def lantern(loc):
    x, y, z = loc
    strand([(x, y, z + .35), (x, y, z + 1.2)], .012, mat('15100c'), None)
    cyl((x, y, z - .28), .2, .48, glow('ffb24a', 5)); cyl((x, y, z + .2), .23, .07, mat('5a3a1a', .4)); cyl((x, y, z - .33), .14, .07, mat('5a3a1a', .4))
    for a in range(10): box((x + .205 * math.cos(a * .628), y + .205 * math.sin(a * .628), z - .04), (.025, .025, .48), mat('6a4418', .4), bevel=.004)
    point((x, y, z - .5), 25)

def bulbs(a, b, sag, n, r=.045):
    pts = [tuple(a[k] + (b[k] - a[k]) * i / n - (sag * math.sin(math.pi * i / n) if k == 2 else 0) for k in range(3)) for i in range(n + 1)]
    strand(pts, .006, mat('1a1210'), None)
    for p in pts: ball((p[0], p[1], p[2] - .05), r, glow('ffd68a', 11))

def bunting(a, b, sag, n):
    pts = [tuple(a[k] + (b[k] - a[k]) * i / n - (sag * math.sin(math.pi * i / n) if k == 2 else 0) for k in range(3)) for i in range(n + 1)]
    strand(pts, .01, mat('2a1a14'), None)
    for i, p in enumerate(pts[:-1]):
        me = bpy.data.meshes.new('f'); me.from_pydata([(-.16, 0, 0), (.16, 0, 0), (0, 0, -.38)], [], [(0, 1, 2)]); me.materials.append(mat(['c0392b', 'f0a830', 'f3e2c0'][i % 3], .8))
        cast.link(bpy.data.objects.new('f', me)).location = p

def lamp(x, y):
    iron = mat('17141a', .35)
    cyl((x, y, 0), .14, .25, iron); cyl((x, y, 0), .06, 3.3, iron)
    box((x, y, 3.62), (.36, .36, .5), glow('ffcf80', 6), bevel=.04, taper=1.3)
    box((x, y, 3.96), (.62, .62, .18), iron, bevel=.04, taper=.3); ball((x, y, 4.12), .07, iron)
    for dx in (-.2, .2):
        for dy in (-.2, .2): box((x + dx, y + dy, 3.62), (.035, .035, .54), iron, bevel=.006)
    point((x, y - .4, 3.6), 70)

def flowers(x, y, z, cols, n, spread=.28):
    for i in range(n):
        p = (x + R.gauss(0, spread * .5), y + R.gauss(0, spread * .5), z + abs(R.gauss(0, spread * .28)))
        ball(p, R.uniform(.045, .075), mat(R.choice(cols), .6))
    for i in range(n // 3): ball((x + R.gauss(0, spread * .5), y + R.gauss(0, spread * .5), z - .04), .08, mat('2f6a34', .8))

def pot(x, y, cols):
    cyl((x, y, 0), .24, .42, mat('a45a3a', .7, .4, 20)); cyl((x, y, .4), .28, .07, mat('b4664a', .7)); flowers(x, y, .55, cols, 45)

def tower(y=19.0, base=1.45, steps=True):
    stone = surface('masonry','b99a86',.74,12,.025); trim = surface('stone trim','d9bfa0',.68,18,.019); gold = mat('e0ab45', .25, emit=.6); dome = mat('4a5a7a', .35, .3, 20)
    for i in range(7 if steps else 0): box((0, y - 4.4 + i * .42, .11 + i * .2), (8.5 - i * .35, .5, .22), stone, bevel=.04)
    for side in (-1, 1): box((side * 1.62, y, base + 1.6), (1.35, 2.8, 3.2), stone, bevel=.08)
    box((0, y + .9, base + 1.6), (1.9, .2, 3.2), glow('ffae55', 1.3), bevel=0)
    for i in range(17):      # arch
        a = math.pi * i / 16; box((-1.02 * math.cos(a), y - 1.35, base + 2.15 + 1.02 * math.sin(a)), (.34, .34, .34), trim, bevel=.05, rot=(0, a, 0))
    box((0, y, base + 3.75), (4.6, 2.8, .9), stone, bevel=.06)
    def cornice(z, w): box((0, y, z), (w, w * .66, .18), trim, bevel=.05); box((0, y, z + .16), (w - .3, w * .66 - .25, .14), trim, bevel=.04)
    cornice(base + 4.25, 5.0)
    box((0, y, base + 5.7), (3.4, 2.3, 2.7), stone, bevel=.06)
    for dx in (-1.55, -1.05, 1.05, 1.55): cyl((dx, y - 1.2, base + 4.45), .11, 2.5, trim)
    for side in (-1, 1):     # red banners
        box((side * 1.3, y - 1.34, base + 5.75), (.48, .04, 1.9), cloth('a32b2b'), bevel=.005)
        box((side * 1.3, y - 1.37, base + 6.66), (.56, .05, .09), gold, bevel=.01)
    box((0, y - 1.17, base + 5.6), (.8, .08, 1.3), glow('ffc46a', 2.4), bevel=.2)
    cornice(base + 7.1, 4.0)
    box((0, y, base + 8.75), (3.1, 2.3, 3.0), stone, bevel=.1)
    cyl((0, y - 1.16, base + 8.75), 1.28, .12, gold).rotation_euler.x = math.pi / 2
    cyl((0, y - 1.24, base + 8.75), 1.12, .1, glow('fff0c4', 1.3)).rotation_euler.x = math.pi / 2
    zc = base + 8.75
    for k, n in enumerate(('XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = k * math.tau / 12; world.text(n, (.88 * math.sin(a), y - 1.37, zc + .88 * math.cos(a)), .2, mat('1c1008'))
    hands = []
    for ang, L, w in ((0, .78, .05), (-.55, .5, .08)):
        h = empty('h', (0, y - 1.40, zc)); hands.append(h); box((0, 0, L / 2), (w, .02, L), mat('1c1008'), h); h.rotation_euler.y = ang
    cornice(base + 10.35, 3.9)
    for dx in (-1.75, 1.75):
        for z in (4.45, 7.3, 10.55):
            ww = dx * (1.25 if z < 5 else (1.0 if z < 8 else .97))
            cyl((ww, y - .9, base + z), .1, .5, trim); cone((ww, y - .9, base + z + .5), .15, .35, gold)
    cyl((0, y, base + 10.5), 1.15, 1.25, stone, seg=8)
    for k in range(8):
        a = k * math.tau / 8 + math.pi / 8; box((1.08 * math.sin(a), y - 1.08 * math.cos(a), base + 11.1), (.4, .08, .75), glow('ffc46a', 3), bevel=.15, rot=(0, 0, a))
    cyl((0, y, base + 11.75), 1.3, .16, trim, seg=24)
    d = ball((0, y, base + 11.9), 1.1, dome); d.scale.z = .95
    cyl((0, y, base + 12.85), .28, .5, trim, seg=8); ball((0, y, base + 13.45), .2, gold); cone((0, y, base + 13.6), .07, .6, gold)
    for z, w in ((base + 4.5, 2.5), (base + 7.35, 2.0), (base + 10.6, 1.95)):
        bulbs((-w, y - w * .66, z), (w, y - w * .66, z), 0, 18, .035)
    for side in (-1, 1):
        bulbs((side * .15, y - 1.5, base + 5.0), (side * 2.4, y - 1.55, base + 2.3), .5, 16)
        bulbs((side * .9, y - 1.5, base + 4.6), (side * 4.6, y - 3.5, base + .9), .7, 18)
        flowers(side * 2.1, y - 2.4, base + .3, ['e8507a', 'f2a0b8', 'ffffff'], 90, .6)
    point((0, y - 5, 3.0), 110, size=1.0); point((0, y - 6, 9.0), 180, (1, .72, .45), 1.5)
    return hands

def backdrop():
    homes = []
    for i, c in enumerate(('6a5058', '7a5a48', '54506a', '8a6a58')):
        def build(g, c=c, i=i):
            box((0, 0, 1.0), (1.8, 1.6, 2.0), mat(c, .9), g, .05); prism(2.0, 1.8, 2.0, .7, mat('4a3038', .8), g)
            for x in (-.45, .45):
                for z in (.6, 1.35):
                    if (x > 0) or z > 1 or i % 2: box((x, -.82, z), (.34, .05, .42), glow('ffbe5e', 3.5), g, .01)
        homes.append(proto(f'bh{i}', build))
    hill = mat('2a3050', .95, .9, .8)
    for x, y, rx, h in ((-9, 62, 22, 14), (20, 70, 24, 10), (-32, 70, 20, 11)):
        o = ball((x, y, 0), 1, hill); o.scale = (rx, 14, h)
    for _ in range(190):
        x = R.uniform(-22, 16); y = R.uniform(27, 49); place(R.choice(homes), (x, y, max(0, (y - 27) * .2) - .2), R.uniform(-.3, .3), R.uniform(.7, 1.1))
    for i in range(11):
        for side in (-1, 1): place(R.choice(homes), (side * R.uniform(6.5, 11), 9 + i * 1.7, 0), side * -.6, R.uniform(1.1, 1.7))
    r = random.Random(3)
    for c, col, rad in (((-2.4, 44, 14.5), 'cfe0ff', 2.3), ((2.3, 46, 11.8), 'ff9ac0', 1.5), ((-11, 50, 17), 'ffd27a', 1.8)):
        for k in range(90):
            z = 1 - 2 * (k + .5) / 90; a = k * 2.4; q = math.sqrt(1 - z * z); d = (q * math.cos(a), q * math.sin(a), z)
            for t in (1.0, .78, .56): ball(tuple(c[j] + d[j] * rad * t for j in range(3)), .05 * t, glow(col, 7))

def sky():
    w = bpy.data.worlds.new('s'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); ramp = nt.nodes.new('ShaderNodeValToRGB')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.5; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.5)
    nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs['Vector']); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].position = .0; e[0].color = cast.rgb('d98a78'); e[1].position = .65; e[1].color = cast.rgb('101a48')
    ramp.color_ramp.elements.new(.18).color = cast.rgb('6a5a90'); ramp.color_ramp.elements.new(.34).color = cast.rgb('2c3870')
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .52; mr.inputs['From Max'].default_value = .75; mr.inputs['To Max'].default_value = .55
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value']); nt.links.new(mr.outputs[0], mix.inputs['Factor'])
    nt.links.new(ramp.outputs[0], mix.inputs['A']); mix.inputs['B'].default_value = cast.rgb('a8768e')
    nt.links.new(mix.outputs['Result'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .9

def residents():
    specs = []
    for i in range(9):
        def build(g, i=i):
            c = world.resident(i, (0, 0, 0), 0); c.expression(['happy', 'neutral', 'happy'][i % 3]); c.root.parent = g
        specs.append(proto(f'r{i}', build))
    return specs

def build(frames):
    stage.reset(); R.seed(7); cobbles(); tower(); backdrop(); sky()
    shop(-3.85, -2.4, -1, '8a5a44', 'b5362f', 5.6); shop(-4.15, 1.2, -1, 'a07a5a', '7a2f4a', 4.8); shop(-4.15, 4.9, -1, '6a5868', 'b5662f', 5.2); shop(-4.15, 8.6, -1, '94705c', '3a6a5a', 4.6)
    shop(4.9, 3.5, 1, '8a6a60', 'b5362f', 4.6); shop(4.9, 7.4, 1, '6a5a6a', '3a5a7a', 5.0)
    leaves = [leafclump(f'leaf{i}', c) for i, c in enumerate(('5a7a28', '7a8a2a', '3f6428', 'a89a30'))]
    bark = mat('4a2e20', .9, .9, 14)
    strand([(-4.6, -2.0, 0), (-4.2, -1.9, 3.2), (-3.2, -1.7, 5.0), (-1.4, -1.6, 5.7)], .26, bark, None)
    strand([(-4.1, -1.9, 3.6), (-2.6, -1.8, 4.1), (-1.1, -1.7, 4.3)], .07, bark, None)
    foliage(leaves, (-2.9, -1.6, 5.8), (.9, .5, .4), 120); foliage(leaves, (-.9, -1.5, 6.1), (.6, .4, .3), 45)
    for x, y, h in ((-4.0, 7.0, 3.6), (-2.9, 13.5, 2.5), (4.6, 12.5, 2.3)):
        cyl((x, y, 0), .15, h, bark); foliage(leaves, (x, y, h + .7), (.55, .55, .45), 90, 1.2)
    lantern((-2.55, -1.6, 4.45)); lantern((-1.35, -1.7, 3.65))
    flowers(-2.65, -2.4, 4.0, ['d8307a', 'e85a9a', 'b82868'], 260, .9); flowers(-2.55, -3.0, 3.2, ['d8307a', 'e85a9a'], 110, .5)
    pot(-2.15, -3.2, ['ffffff', 'f4f0dc']); pot(-2.55, -.2, ['ffffff', 'ffd86a'])
    for y, z in ((2.2, 4.0), (9.0, 4.3)): bunting((-4.6, y, z + .4), (4.8, y + .5, z), .9, 22)
    lamp(2.45, -.3); lamp(3.9, 8.5); lamp(-3.9, 11)
    for k in range(26): ball((2.45 + .11 * math.cos(k * .9), -.3 + .11 * math.sin(k * .9), .4 + k * .11), .028, glow('ffd68a', 11))
    cyl((2.15, -.3, 2.55), .24, .28, mat('6a4428', .8), seg=12); flowers(2.15, -.3, 2.9, ['e85a9a', 'ffffff', 'f2a0b8'], 70, .3)
    # flower stall
    wood = mat('6a4024', .5, .4, 18)
    box((2.15, -1.8, .92), (1.5, 1.0, .1), wood, bevel=.02)
    for dx in (-.65, .65):
        for dy in (-.4, .4): box((2.15 + dx, -1.8 + dy, .45), (.1, .1, .9), wood, bevel=.01)
    flowers(2.05, -1.8, 1.08, ['ffc21f', 'f08a10', 'ffdf50'], 130, .55)
    for k in range(22): ball((1.75 + .06 * math.sin(k), -2.35, 1.0 - k * .035), .065, mat('f6f0e0' if k % 6 else 'c8281e', .6))
    for x, y, c in ((1.5, -2.3, ['c8281e', 'e8483a']), (2.15, -2.9, ['ffc21f', 'f6f0e0'])):
        cyl((x, y, 0), .34, .42, mat('a8743a', .8, .9, 30), seg=14); flowers(x, y, .46, c, 70, .34)
    # ladder and lamp hanger
    for dx in (-.28, .28): strand([(2.45 + dx, .9, 0), (2.55 + dx, .2, 2.5)], .045, wood, None)
    for k in range(8): box((2.45 + k * .012, .9 - k * .09, .28 * (k + .7)), (.56, .06, .06), wood, bevel=.01)
    man = world.resident(31, (2.45, .65, .95), math.pi * .85); man.root.scale = (.72,) * 3; man.shoulders[0].rotation_euler.x = man.shoulders[1].rotation_euler.x = -2.4
    helper = world.resident(32, (1.9, .7, 0), -1.9); helper.root.scale = (.74,) * 3; helper.shoulders[1].rotation_euler.x = -1.5
    baker = world.resident(5, (-2.75, -1.6, .2), math.pi / 2); baker.root.scale = (.72,) * 3; baker.expression('happy'); baker.shoulders[1].rotation_euler.x = -1.2
    kid = world.resident(12, (-2.0, -1.6, .1), -math.pi / 2); kid.root.scale = (.6,) * 3; kid.shoulders[1].rotation_euler.x = -1.2
    box((-2.37, -1.62, 1.35), (.24, .2, .32), mat('c89a62', .8), bevel=.04)
    # crowd: nine reusable residents, instanced
    people = residents()
    for i in range(110):
        y = R.uniform(6.5, 16.5); x = R.uniform(-3.6, 3.6); z = max(0, min(1.45, (y - 14.4) * .48))
        place(people[i % 9], (x, y, z), R.uniform(-3.14, 3.14), R.uniform(.46, .6))
    actors = []
    for spec in (dict(who='res', id=41, at=(-.55, 2.6, 0), face=.6), dict(who='res', id=43, at=(.25, 2.7, 0), face=-.5),
                 dict(who='grandpa', at=(1.35, 2.3, 0), to=(1.0, .9, 0), face=-.25, act='walk'),
                 dict(who='girl', at=(2.0, 1.2, 0), to=(.7, .7, 0), face=-1.2, act='run', expr='happy'),
                 dict(who='niko', at=(-.95, -4.3, 0), to=(-.6, -2.6, 0), face=math.pi - .12, act='walk')):
        c = show.make_actor(spec, len(actors)); c.root.scale = tuple(v * (.8 if spec['who'] != 'niko' else .9) for v in c.root.scale); actors.append((c, spec))
    girl = actors[3][0]; spark = empty('spark', (0, -.1, -.6), girl.elbows[1])
    for k in range(26):
        d = (R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1)); n = math.sqrt(sum(v * v for v in d))
        strand([(0, 0, 0), tuple(v / n * .2 for v in d)], .006, glow('fff0a0', 25), spark)
    # light: low warm key, cool fill
    for name, rot, e, col, ang in (('key', (62, 0, -38), 2.3, (1, .62, .36), 4), ('fill', (55, 0, 55), .65, (.45, .55, 1), 20)):
        l = bpy.data.lights.new(name, 'SUN'); l.energy = e; l.color = col; l.angle = math.radians(ang)
        cast.link(bpy.data.objects.new(name, l)).rotation_euler = tuple(map(math.radians, rot))
    cam = stage.camera((0, -9.4, 2.35), (0, 4, 3.55), 33); cam.data.clip_end = 300
    aim = empty('aim', (-.4, -2.8, 1.6)); cam.data.dof.use_dof = True; cam.data.dof.focus_object = aim; cam.data.dof.aperture_fstop = 1.4
    sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, frames
    for f in range(1, frames + 1):
        t = (f - 1) / FPS; u = (f - 1) / max(1, frames - 1)
        for i, (c, a) in enumerate(actors): show.pose(c, a, f, t, u, i)
        cam.location = (0, -9.4 + 1.5 * u, 2.35); cam.keyframe_insert('location', frame=f)

def main():
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    frames = int(os.environ.get('OWIW_FRAMES', 36)); want = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else range(1, frames + 1)
    build(frames); stage.render_settings(int(os.environ.get('OWIW_W', 540)), int(os.environ.get('OWIW_H', 960)), int(os.environ.get('OWIW_SAMPLES', 12)))
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 8
    for f in want:
        p = f'{out}/{f:04d}.png'
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p + '.part.png'; bpy.ops.render.render(write_still=True); os.replace(sc.render.filepath, p); print('FRAME', f, flush=True)

if __name__ == '__main__': main()
