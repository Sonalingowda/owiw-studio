"""Bright open-world layer around the persistent square: huge instanced town, roads, mountains, sky."""
import bpy, math, random
import cast, stage
from cast import box, mat, empty
from sets import ball, cyl

def cone(loc, r, h, m, seg=8, parent=None):
    v = [(r * math.cos(i * math.tau / seg), r * math.sin(i * math.tau / seg), 0) for i in range(seg)] + [(0, 0, h)]
    me = bpy.data.meshes.new('cone'); me.from_pydata(v, [], [(i, (i + 1) % seg, seg) for i in range(seg)] + [tuple(range(seg))[::-1]]); me.materials.append(m)
    o = cast.link(bpy.data.objects.new('cone', me), parent); o.location = loc; return o

def proto(name, build):
    """Build once into a hidden collection; place cheap instances of it."""
    root = empty(name); build(root)
    col = bpy.data.collections.new(name)
    for o in [root] + list(root.children_recursive):
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    return col

def place(col, loc, rz=0, s=1.0):
    o = empty('i', loc); o.instance_type = 'COLLECTION'; o.instance_collection = col; o.rotation_euler.z = rz; o.scale = (s, s, s); return o

def prism(w, d, z, h, m, parent):
    v = [(-w/2, -d/2, z), (w/2, -d/2, z), (0, -d/2, z+h), (-w/2, d/2, z), (w/2, d/2, z), (0, d/2, z+h)]
    me = bpy.data.meshes.new('r'); me.from_pydata(v, [], [(0,1,2),(3,5,4),(0,2,5,3),(1,4,5,2),(0,3,4,1)]); me.materials.append(m)
    return cast.link(bpy.data.objects.new('r', me), parent)

def cottage(wall, roof, lit):
    def build(g):
        white = mat('fbf7ee', .7); glass = mat('ffd25e', emit=2.5) if lit else mat('4f8fd8', .15)
        box((0, 0, 1.3), (2.6, 2.4, 2.6), mat(wall, .75), g, .06)
        prism(2.6, 2.4, 2.6, 1.3, mat(wall, .75), g)
        for sx in (-1, 1): box((sx * .78, 0, 3.27), (2.05, 2.8, .16), mat(roof, .6), g, .04, (0, sx * .785, 0))
        box((.7, .5, 3.7), (.4, .4, .9), mat('a8503c', .8), g, .03)
        for x, z in ((-.7, 1.9), (.7, 1.9), (.7, .85)):
            box((x, -1.23, z), (.72, .06, .72), white, g, .02); box((x, -1.27, z), (.56, .04, .56), glass, g, .01)
            box((x, -1.30, z), (.05, .02, .56), white, g, 0); box((x, -1.30, z), (.56, .02, .05), white, g, 0)
        box((-.6, -1.23, .65), (.7, .07, 1.3), mat('6b3f2a', .5), g, .03)
        box((0, -1.5, 1.45), (2.8, .7, .12), mat(roof, .6), g, .03)
        for x in (-1.3, 0, 1.3): box((x, -1.75, .72), (.1, .1, 1.45), white, g, .02)
    return build

def roundtree(col):
    def build(g):
        box((0, 0, .6), (.3, .3, 1.2), mat('7a4a28', .9), g, .05)
        for x, y, z, r in ((0, 0, 1.9, .95), (.55, .1, 1.6, .6), (-.5, -.15, 1.65, .65), (.05, .05, 2.55, .6)): ball((x, y, z), r, mat(col, .85), g)
    return build

def pinetree(g):
    box((0, 0, .3), (.22, .22, .6), mat('6a4024', .9), g, .03)
    for w, z in ((1.0, .5), (.78, 1.15), (.55, 1.8)): cone((0, 0, z), w, 1.15, mat('2f8a4a', .85), 8, g)

def car(col):
    def build(g):
        box((0, 0, .55), (1.3, 2.4, .6), mat(col, .3), g, .2); box((0, .15, 1.05), (1.15, 1.3, .55), mat(col, .3), g, .2)
        box((0, .15, 1.08), (1.19, 1.0, .34), mat('a8dcff', .1), g, .08)
        for x in (-.66, .66):
            for y in (-.75, .75):
                w = cyl((x - .09, y, .32), .32, .18, mat('1b1b20', .7), g); w.rotation_euler.y = math.pi / 2
    return build

def build(T, night=False):
    r = random.Random(21); anim = T.anim
    box((0, 40, -.22), (240, 240, .3), mat('58bd4a' if not night else '1f5a45', .9, .5, 2), bevel=0)
    # main road north, two cross streets, sidewalks
    for x0, y0, w, d in ((0, -30, 4.0, 40), (0, 32, 4.0, 22), (0, -9, 90, 3.4), (0, 24, 90, 3.4)):
        box((x0, y0, -.02), (w, d, .09), mat('3d414f', .8), bevel=0)
        along_y = d > w
        for side in (-1, 1):
            if along_y: box((x0 + side * (w/2 + .65), y0, -.01), (1.1, d, .13), mat('e4e2ea', .8), bevel=.02)
            else: box((x0, y0 + side * (d/2 + .65), -.01), (w, 1.1, .12), mat('e4e2ea', .8), bevel=.02)
        n = int(max(w, d) // 3)
        for k in range(n):
            a = -max(w, d)/2 + k * 3 + 1
            box((x0 + (0 if along_y else a), y0 + (a if along_y else 0), .03), (.14 if along_y else 1.4, 1.4 if along_y else .14, .02), mat('ffd23c', .6), bevel=0)
    lit = night
    homes = [proto(f'h{i}', cottage(w, rf, lit and i % 3 != 2)) for i, (w, rf) in enumerate(
        (('f4c542', '3f5a78'), ('e4583e', '3b3f52'), ('5aa9e6', 'b8433a'), ('f29bb2', '4a4f66'), ('8fd18a', '8a4a32'), ('b79ae8', '2f6b6b'), ('fff1d6', 'c4513f')))]
    trees = [proto('t0', roundtree('4fb83f')), proto('t1', roundtree('b6d63a')), proto('t2', pinetree)]
    cars = [proto(f'c{i}', car(c)) for i, c in enumerate(('e8453a', '2f9e8f', 'ffc21f', '4a7fe0'))]
    # neighbourhood rows, leaving the square, roads and the dam approach clear
    for y in (-27, -20, -14, -4, 2, 8, 14, 19, 29, 35):
        for k in range(-9, 10):
            x = k * 4.3 + r.uniform(-.4, .4)
            if abs(x) < 5.5 and not (-7 <= y <= 18): continue
            if -8 < y < 18 and abs(x) < 13.5: continue        # the square and its own houses
            if y in (-27, -20, -14) and abs(x) < 7: continue
            if y in (29, 35) and abs(x) < 12: continue   # dam approach
            face = 0 if y not in (19,) else math.pi
            if -8 < y < 18: face = math.pi/2 * (-1 if x > 0 else 1)
            place(r.choice(homes), (x, y + r.uniform(-.3, .3), 0), face, r.uniform(.9, 1.1))
            if r.random() < .7: place(r.choice(trees), (x + 2.1, y + r.uniform(-1.5, 1.5), 0), r.uniform(0, 6), r.uniform(.8, 1.15))
    for _ in range(420):   # forest climbing toward the mountains
        x, y = r.uniform(-60, 60), r.uniform(43.5, 62)
        if abs(x) < 6: continue
        place(trees[2], (x, y, 0), r.uniform(0, 6), r.uniform(.9, 1.8))
    for x, y, h, col in ((-38, 78, 30, '7fae8a'), (-15, 86, 40, '8fa9d6'), (13, 82, 36, '74a882'), (38, 76, 28, '8fa9d6'), (-60, 70, 24, '74a882'), (60, 70, 26, '7fae8a'), (0, 96, 46, 'a9bde4')):
        rad = h * .72; cone((x, y, 0), rad, h, mat(col if not night else '33456e', .95), 7)
        cone((x, y, h * .66), rad * .345, h * .345, mat('f7f9ff', .8), 7)
    for i in range(0 if night else 9):
        cx, cy, cz = r.uniform(-45, 45), r.uniform(45, 75), r.uniform(20, 34); g = empty('cloud', (cx, cy, cz))
        for x, z, s in ((0, 0, 2.4), (2.4, -.5, 1.6), (-2.3, -.4, 1.8), (.9, 1.2, 1.5)): ball((x, 0, z), s, mat('ffffff', .9, emit=.35 if not night else .03), g)
        def up(f, t, g=g, cx=cx): g.location.x = cx + t * .5; g.keyframe_insert('location', frame=f)
        anim.append(up)
    if not night:
        b = empty('balloon', (-17, 40, 19))
        ball((0, 0, 0), 2.2, mat('ff5a3c', .5), b).scale.z = 2.6
        for a in range(6): box((2.05*math.cos(a*1.047), 2.05*math.sin(a*1.047), 0), (.5, .5, 3.0), mat('ffd23c', .5), b, .2, (0, 0, a*1.047))
        box((0, 0, -3.3), (.9, .9, .8), mat('8a5a30', .8), b, .1)
        def up(f, t): b.location.z = 19 + .5 * math.sin(t * .8); b.location.x = -17 + t * .25; b.keyframe_insert('location', frame=f)
        anim.append(up)
    for i in range(10):    # moving traffic
        lane = -1 if i % 2 else 1
        horiz = i < 8; yy = -9 if i < 4 else 24
        start = -40 + i * 11 % 80
        o = place(cars[i % 4], (start, yy + lane * .8, 0) if horiz else (lane * .9, -44 + (i - 8) * 4, 0), (-lane * math.pi/2) if horiz else (0 if lane < 0 else math.pi))
        v = lane * r.uniform(3, 5)
        def up(f, t, o=o, p=o.location.copy(), v=v, horiz=horiz):
            if horiz: o.location.x = (p.x + v * t + 40) % 80 - 40
            else: o.location.y = p.y + abs(v) * t * (1 if v < 0 else -1)
            o.keyframe_insert('location', frame=f)
        anim.append(up)

def sky(night):
    if night:
        import hero; hero.sky()
        sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.0; sun.color = (1, .64, .4); sun.angle = .07
        cast.link(bpy.data.objects.new('sun', sun)).rotation_euler = (math.radians(60), 0, math.radians(-35))
        fill = bpy.data.lights.new('fill', 'SUN'); fill.energy = .7; fill.color = (.45, .55, 1); fill.angle = .35
        cast.link(bpy.data.objects.new('fill', fill)).rotation_euler = (math.radians(55), 0, math.radians(55))
        return
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    low, high = ('f2a2b8', '24306e') if night else ('cfe9ff', '4f8ff0')
    ramp.color_ramp.elements[0].color = cast.rgb(low); ramp.color_ramp.elements[1].color = cast.rgb(high); ramp.color_ramp.elements[1].position = .5
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = .85 if night else 1.0
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 1.3 if night else 3.2; sun.angle = .05
    sun.color = (.65, .72, 1) if night else (1, .93, .8)
    cast.link(bpy.data.objects.new('sun', sun)).rotation_euler = (math.radians(48), math.radians(-28), 0)
