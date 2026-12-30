"""The one persistent town. Fixed layout (metres): square at origin, clock tower at (0,12), covered statue at (4.6,5),
mountains and dam at y=45, shops and houses ring the square. Never move these between shots."""
import bpy, math, random
from mathutils import noise
import cast, stage, bright
from cast import box, mat, cloth, empty, strand
from sets import ball, cyl, pane, house, pine

def text(body, loc, size, m, parent=None):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = body; cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.extrude = .02
    cu.materials.append(m); o = cast.link(bpy.data.objects.new('t', cu), parent); o.location = loc
    o.rotation_euler.x = math.pi / 2; return o

def resident(i, loc, facing):
    r = random.Random(100 + i)
    top = r.choice(['3f6f8f', '8f3f5a', '5f7f3f', '7a5aa0', 'b07a30', '386b63', 'a04a3a', '555a70'])
    spec = dict(h=r.uniform(.84, 1.02), style=r.choice(['swept', 'bob', 'pony', 'curly']), top=top, sleeve=top,
                legs=r.choice(['2f2b30', '4a4038', '33405a', '6a5a44']), shoes=r.choice(['2a2020', 'c8c0b0', '5a3a2a']),
                hair=r.choice(['2a1b14', '6a3f22', 'b89050', '33303a', '8a3a2a', '9a9aa0']), skin=r.choice(['dfae82', 'c28a62', '9a6444', 'eec29c']))
    c = cast.Character(f'res{i}', loc, facing, spec); return c

GIRL = dict(h=.66, style='pony', top='d9607a', sleeve='d9607a', legs='3a4a6a', shoes='e8e0d0', hair='3a2216', skin='c8906a')

class Town:
    def __init__(self, flooded=False, fireworks=False, statue_revealed=False, seed=3, night=True):
        r = random.Random(seed); self.r = r; self.anim = []; self.houses = []; self.cracks = []
        self.street(night)
        self.statue(statue_revealed); self.mountains(); bright.build(self, night); bright.sky(night)
        stage.area((-6, -2, 9), 700 if night else 250, 6, (1, .82, .62), (0, 8, 1))
        if night:
            stage.area((4,-7,5),360,5.5,(.72,.84,1.0),(0,1,1.4))
            stage.area((-4,-4,4.5),300,4.5,(1.0,.79,.57),(0,1,1.4))
        if fireworks: self.fireworks(wide=fireworks == "wide")
        if flooded: self.water(0, 0, 1.6, 1.6)

    def point(self, loc, e, col):
        l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = .25
        o = cast.link(bpy.data.objects.new('p', l)); o.location = loc; return o

    def street(self, night):
        """Festival square. Same shops, trees and tower in every shot."""
        import hero
        hero.R.seed(7); hero.cobbles(6.2, 11)
        cols = [('8a5a44', 'b5362f'), ('a07a5a', '7a2f4a'), ('6a5868', 'b5662f'), ('94705c', '3a6a5a'), ('8a6a60', '3a5a7a')]
        for side in (-1, 1):
            for i in range(5):
                before = set(bpy.data.objects)
                wall, awn = cols[(i + (side > 0) * 2) % 5]; hero.shop(side * 7.6, -2 + i * 3.6, side, wall, awn, 4.6 + (i % 3) * .5)
                self.houses.append([o for o in bpy.data.objects if o not in before and not o.parent and o.type != 'LIGHT'])
        leaves = [hero.leafclump(f'leaf{i}', c) for i, c in enumerate(('5a7a28', '7a8a2a', '3f6428', 'a89a30'))]
        for x, y in ((-5.4, .5), (5.6, 1.5), (-5.2, 9.5), (5.4, 10.5)):
            cyl((x, y, 0), .16, 3.0, mat('4a2e20', .9, .9, 14)); hero.foliage(leaves, (x, y, 3.8), (.55, .55, .45), 80, 1.2)
        for y, z in ((3.0, 4.6), (8.0, 5.0)): hero.bunting((-6.3, y, z), (6.3, y + .4, z), 1.0, 30); hero.bulbs((-6.3, y + 2, z + .5), (6.3, y + 2, z + .5), .9, 30)
        for x, y in ((-4.9, 4.0), (4.9, 7.8), (-4.6, -3.0)): hero.lamp(x, y)
        for x, y, c in ((-5.6, -1.6, ['ffc21f', 'f08a10']), (5.7, 4.6, ['e85a9a', 'ffffff']), (-5.6, 7.0, ['c8281e', 'f6f0e0'])): hero.pot(x, y, c)
        # Street furniture, seats and shop signs in stable locations.
        wood=hero.surface('bench wood','6e4831',.58,18,.013); iron=mat('41434a',.42)
        for x,y,side in ((-5.35,2.6,-1),(5.35,8.8,1)):
            for dy in (-.53,.53):
                box((x,y+dy,.28),(.45,.085,.56),iron,bevel=.023)
                box((x+side*.19,y+dy,.65),(.07,.085,1.02),iron,bevel=.015)
            for dx in (-.17,0,.17):box((x+dx,y,.57),(.155,1.38,.075),wood,bevel=.02)
            for z in (.78,.99):box((x+side*.22,y,z),(.075,1.38,.17),wood,bevel=.018)
        hands = hero.tower(12.0, base=0.0, steps=False); self.hands = hands
        self.face_mat = mat('fff0c4', emit=1.3)
        gold = mat('e0ab45', .25, emit=.35)
        box((0, 10.5, 1.25), (1.0, .2, 1.3), gold, bevel=.04); box((0, 10.38, 1.25), (.8, .04, 1.1), pane()); box((0, 10.36, 1.75), (.5, .03, .06), mat('0a0806'))
        box((0, 10.45, 1.2), (.7, .05, .9), mat('ffd98a', emit=.5))
        self.bell = empty('bell', (2.25, 7.15, 3.6))
        for r, z, h in ((.42, -.72, .08), (.35, -.66, .14), (.29, -.54, .2), (.24, -.36, .18), (.17, -.2, .1)): cyl((0, 0, z), r, h, gold, self.bell)
        wood = mat('4a2a1a', .6, .5, 20); box((3.5, 7.15, 1.95), (.22, .22, 3.9), wood); box((2.85, 7.15, 3.85), (1.55, .18, .18), wood)
        self.rope = strand([(2.25, 7.15, 2.9), (2.3, 7.1, 2.1), (2.22, 7.05, 1.0)], .055, mat('d8b478', .9, emit=.25), None)

    def statue(self, revealed):
        stone = mat('6f6a70', .7, .4, 9); x, y = 4.6, 5.0
        box((x, y, .35), (1.5, 1.5, .7), stone, bevel=.06)
        bronze = 'a8703a'
        c = cast.Character('niko', (x, y, .7), -.3); c.root.scale = (.82,) * 3
        bm = mat(bronze, .28)
        for o in c.root.children_recursive:
            if o.type in ('MESH', 'CURVE'): o.data.materials.clear(); o.data.materials.append(bm)
        c.shoulders[1].rotation_euler.x = -2.3; c.elbows[1].rotation_euler.x = -.4
        strand([(x + .5, y - .5, 3.0), (x + .55, y - .55, 2.0), (x + .5, y - .5, .9)], .04, bm, None)
        self.statue_root = c.root
        self.cover = empty('cover', (x, y, 0))
        box((0, 0, 1.75), (1.85, 1.85, 2.9), cloth('8a2f3a'), self.cover, .35, taper=.55)
        for k in range(10):
            a = k * math.tau / 10
            strand([(.55 * math.cos(a), .55 * math.sin(a), 3.0), (.78 * math.cos(a), .78 * math.sin(a), 1.8), (.98 * math.cos(a), .98 * math.sin(a), .35)], .07, cloth('7a2632'), self.cover)
        if revealed: self.cover.location.z = -20

    def mountains(self):     # the dam that the story turns on: same place in every shot
        wall = mat('b4b3b8', .85, .5, 3); shade = mat('8d8c96', .9, .5, 3)
        box((0, 41.2, 5.5), (19, 1.6, 11), wall, bevel=.12)
        box((0, 40.9, 11.15), (19.6, 2.3, .4), shade, bevel=.08)
        for x in (-9.4, -5.6, -1.9, 1.9, 5.6, 9.4): box((x, 40.25, 5.6), (.7, .5, 11.4), wall, bevel=.1, taper=.9)
        for z in (2.2, 4.4, 6.6, 8.8): box((0, 40.37, z), (19, .06, .07), shade, bevel=0)
        for k in range(48): box((-9.4 + k * .4, 40.0, 11.6), (.07, .07, .55), shade, bevel=0)
        r = random.Random(8)
        for side in (-1, 1):
            for i in range(26):      # rocky, wooded gorge walls
                x = side * r.uniform(10.5, 16); y = r.uniform(39, 46); h = r.uniform(3, 12) * (1 - (abs(x) - 10) * .05)
                box((x, y, h / 2), (r.uniform(2, 4), r.uniform(2, 4), h), mat(r.choice(['6f7266', '7d7a70', '5f6a58']), .95, 1.0, 1.5), bevel=.8, taper=.6)
                for _ in range(3): ball((x + r.uniform(-1, 1), y - 1, h * r.uniform(.8, 1.0)), r.uniform(.5, 1.0), mat('3f6a34', .9, 1.0, 3))

    def fireworks(self, gold=False, wide=False):
        r = random.Random(11); cols = ['ffd25a', 'ffb02e'] if gold else ['ff5d7a', '6fd0ff', 'ffd25a', 'a97bff']
        spread=((-31,-16,14),(31,-14,16),(-24,12,17),(24,14,18),(-16,30,15),(18,30,15),(0,23,20)) if wide else None
        for i in range(7):
            c = spread[i] if wide else (r.uniform(-9, 9), r.uniform(16, 24), r.uniform(8, 17)); m = mat(cols[i % len(cols)], emit=9)
            g = empty('fw', c); t0 = (.55+i*.105) if wide else r.uniform(0, 2.2)
            count=58 if wide else 46
            for k in range(count):
                z = 1 - 2 * (k + .5) / count; a = k * 2.4; q = math.sqrt(1 - z * z)
                d = (q * math.cos(a), q * math.sin(a), z)
                outer = 4.0 if wide else 2.3
                ball(tuple(v * outer for v in d), .095 if wide else .07, m, g)
                ball(tuple(v * outer*.70 for v in d), .055 if wide else .04, m, g)
                if wide and k%2==0:
                    strand([tuple(v * outer*factor for v in d) for factor in (.52,.75,1.0)],.025,m,g)
            def up(f, t, g=g, t0=t0, z0=c[2]):
                k = ((t - t0) % 2.4) / 1.4
                s = max(.001, math.sin(min(1, k) * math.pi / 2)) if k < 1 else .001
                g.scale = (s, s, s); g.location.z = z0 - .5 * k * k
                g.keyframe_insert('scale', frame=f); g.keyframe_insert('location', frame=f)
            self.anim.append(up)

    def water(self, y0, y1, z0, z1, curl=False, start=0, dur=1):
        """curl=False: flood surface. curl=True: towering wave travelling from y0 to y1, height z0 to z1."""
        water = mat('1d5f8a', .08); water.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = cast.rgb('0b3550')
        water.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .5
        if not curl:
            box((0, 8, z0 / 2 - .2), (44, 40, z0), water, bevel=0)
            for _ in range(160): ball((self.r.uniform(-16, 16), self.r.uniform(-8, 24), z0 - .2), self.r.uniform(.05, .18), mat('cfe8f5', .3))
            return
        prof = [(2.6, 0), (1.5, .32), (.7, .62), (.1, .88), (-.4, 1.0), (-.95, .96), (-1.3, .8), (-1.05, .76), (-.65, .77), (-.35, .6), (-.3, .3), (-.55, 0)]
        fine = []
        for (a0, b0), (a1, b1) in zip(prof, prof[1:]):
            fine += [(a0 + (a1 - a0) * k / 5, b0 + (b1 - b0) * k / 5) for k in range(5)]
        fine.append(prof[-1])
        def surf(x, j):
            py, pz = fine[j]
            swell = 1 + .22 * noise.noise((x * .16, j * .05, 0))
            q = (x * .75, j * .22, 1.3)
            return (x, py * 2.2 + .55 * noise.noise(q) + .16 * noise.noise((x * 2.6, j * .8, 4)),
                    max(0, pz * swell + .045 * noise.noise((x * 1.7, j * .5, 7)) + .02 * noise.noise((x * 5, j * 1.5, 2))))
        xs = [-22 + i * .22 for i in range(201)]; n = len(fine)
        verts = [surf(x, j) for x in xs for j in range(n)]
        faces = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(xs) - 1) for j in range(n - 1)]
        me = bpy.data.meshes.new('wave'); me.from_pydata(verts, [], faces)
        for p in me.polygons: p.use_smooth = True
        sea = bpy.data.materials.new('sea'); sea.use_nodes = True; nt = sea.node_tree; pr = nt.nodes['Principled BSDF']
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = .72
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .6, 6)
        add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.inputs[1].default_value = 1.5
        ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
        e[0].position = .55; e[0].color = cast.rgb('083048'); e[1].position = 1.0; e[1].color = cast.rgb('f2fbff')
        ramp.color_ramp.elements.new(.92).color = cast.rgb('2f8aa0'); ramp.color_ramp.elements.new(.75).color = cast.rgb('10506e')
        nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs['Vector'])
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        nt.links.new(nz.outputs['Fac'], add.inputs[0]); nt.links.new(sep.outputs['Z'], add.inputs[2])
        add2 = nt.nodes.new('ShaderNodeMath'); add2.operation = 'ADD'; add2.inputs[1].default_value = -.55
        nt.links.new(add.outputs[0], add2.inputs[0]); nt.links.new(add2.outputs[0], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs[0], pr.inputs['Base Color']); nt.links.new(ramp.outputs[0], pr.inputs['Emission Color'])
        pr.inputs['Emission Strength'].default_value = .22; pr.inputs['Roughness'].default_value = .18
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .7; bump.inputs['Distance'].default_value = .15
        nt.links.new(nz.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs[0], pr.inputs['Normal'])
        me.materials.append(sea)
        w = cast.link(bpy.data.objects.new('wave', me))
        foam = mat('eef9ff', .6, emit=.8); r = random.Random(6); spray = []
        crest = [j for j in range(n) if fine[j][1] > .78]
        for i in range(2600):
            x = r.uniform(-18, 18); j = r.choice(crest); px, py, pz = surf(x, j)
            o = ball((0, 0, 0), r.choice([.025, .035, .05, .08, .12]), foam)
            spray.append((o, x, py + r.gauss(0, .25), pz + abs(r.gauss(0, .05)), r.uniform(0, 6.3), r.uniform(.3, 1.0)))
        def up(f, t):
            k = max(0, min(1, (t - start) / dur)); h = z0 + (z1 - z0) * k; y = y0 + (y1 - y0) * k
            w.location = (0, y, 0); w.scale = (1, 1 + k * .4, h)
            w.keyframe_insert('location', frame=f); w.keyframe_insert('scale', frame=f)
            for o, x, py, pz, ph, v in spray:
                c = (t * v + ph) % 1.0
                o.location = (x + .25 * math.sin(ph + t), y + py * (1 + k * .4) - 1.4 * c, pz * h + 1.3 * math.sin(c * math.pi) * v - .9 * c * c)
                o.keyframe_insert('location', frame=f)
        self.anim.append(up)

    def disaster(self):
        """Red clock, cracked paving, flickering houses, water pouring off the mountain."""
        b = self.face_mat.node_tree.nodes['Principled BSDF']
        for k in ('Base Color', 'Emission Color'): b.inputs[k].default_value = cast.rgb('ff2a1f')
        r = random.Random(5)
        for c in range(5):
            x, y = r.uniform(-5, 5), r.uniform(-1, 6); pts = []
            for i in range(7): x += r.uniform(-.7, .7); y += r.uniform(.3, .8); pts.append((x, y, .03))
            self.cracks.append(strand(pts, .045, mat('08060a'), None))
        for x in (-6, 7):
            for k in range(3): strand([(x + k, 44, 14 - k), (x + k * 1.3, 39, 8), (x + k * 1.6, 33, 1)], .35, mat('bfe6ff', .1, emit=1.2), None)
        red = self.point((0, 8, 7), 700, (1, .1, .05))
        def up(f, t):
            red.data.energy = 250 + 600 * abs(math.sin(t * 7)); red.data.keyframe_insert('energy', frame=f)
            for i, group in enumerate(self.houses):
                hide = math.sin(t * 17 + i * 2.1) > .72
                for o in group: o.hide_render = hide; o.keyframe_insert('hide_render', frame=f)
        self.anim.append(up)

    def update(self, f, t, clock_speed=1.0):
        for u in self.anim: u(f, t)
        self.hands[0].rotation_euler.y = -.6 + t * .5 * clock_speed; self.hands[1].rotation_euler.y = -.5 + t * .04 * clock_speed
        for h in self.hands: h.keyframe_insert('rotation_euler', frame=f)
