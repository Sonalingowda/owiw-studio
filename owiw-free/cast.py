"""The locked OWIW cast, built from primitives so every episode gets the identical model."""
import bpy, math, random
from mathutils import Vector

def rgb(h):
    c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v < .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)

_MATS = {}
def mat(h, rough=.75, bump=0.0, scale=60, emit=0.0):
    key = (h, rough, bump, scale, emit)
    if key in _MATS: return _MATS[key]
    m = bpy.data.materials.new(h); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = rgb(h); p.inputs['Roughness'].default_value = rough
    if emit:
        p.inputs['Emission Color'].default_value = rgb(h); p.inputs['Emission Strength'].default_value = emit
    if bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .03
        nt.links.new(tc.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs['Fac'], b.inputs['Height'])
        nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    _MATS[key] = m; return m

def cloth(h): return mat(h, .95, .35, 45)

def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o

def empty(name, loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new(name, None), parent); o.location = loc; return o

def box(loc, dim, m, parent=None, bevel=.04, rot=(0, 0, 0), taper=1.0):
    x, y, z = [d / 2 for d in dim]; t = taper
    v = [(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x*t,-y*t,z),(x*t,-y*t,z),(x*t,y*t,z),(-x*t,y*t,z)]
    f = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me = bpy.data.meshes.new('b'); me.from_pydata(v, [], f); me.materials.append(m)
    o = link(bpy.data.objects.new('b', me), parent); o.location = loc; o.rotation_euler = rot
    if bevel:
        md = o.modifiers.new('bevel', 'BEVEL'); md.width = min(bevel, min(dim) * .45); md.segments = 3
        for p in me.polygons: p.use_smooth = True
        md.harden_normals = True
    return o

def strand(points, radius, m, parent):
    """A tapered sculpted lock of hair or a cord."""
    cu = bpy.data.curves.new('s', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 2; cu.use_fill_caps = True
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(points) - 1)
    for i, (bp, pt) in enumerate(zip(sp.bezier_points, points)):
        bp.co = pt; bp.handle_left_type = bp.handle_right_type = 'AUTO'
        bp.radius = [1.0, 1.15, .8, .25][min(i, 3)] if len(points) > 2 else 1
    cu.materials.append(m)
    return link(bpy.data.objects.new('s', cu), parent)

# Spec read off the approved reference sheet.
SPECS = {
 'ziggy':   dict(h=.92, hair='5b3043', style='bob',   top='4e2c47', sleeve='4e2c47', legs='3a3638', shoes='d8d3ca', shorts=True),
 'dex':     dict(h=.97, hair='3f2a1f', style='swept', top='2f4a45', sleeve='e6dcc4', legs='2c2827', shoes='1f1c1c'),
 'mimi':    dict(h=.91, hair='844449', style='pony',  top='e9e1cd', sleeve='e9e1cd', legs='c79328', shoes='6b4a36', short_sleeve=True),
 'niko':    dict(h=1.0, hair='5a3b28', style='curly', top='a84a22', sleeve='a84a22', legs='bba787', shoes='c9bba3'),
 'grandpa': dict(h=.95, hair='b8b6b4', style='swept', top='5a4232', sleeve='5a4232', legs='3b302a', shoes='4a3124'),
 'null':    dict(h=1.08, hair=None, style='hood', top='343943', sleeve='343943', legs='242831', shoes='111013'),
}
SKIN = 'dfae82'

class Character:
    def __init__(self, name, loc=(0, 0, 0), facing=0.0):
        s = SPECS[name]; random.seed(sum(map(ord, name)))
        self.name = name
        self.root = empty(name, loc); self.root.rotation_euler.z = facing; self.root.scale = (s['h'],) * 3
        self.body = empty('body', (0, 0, 0), self.root)
        skin = mat(SKIN, .6); dark = mat('1b1412', .4)
        top, sleeve, legs, shoes = cloth(s['top']), cloth(s['sleeve']), cloth(s['legs']), mat(s['shoes'], .55, .2)
        B = self.body
        # legs
        self.hips, self.knees, self.ankles = [], [], []
        for side in (-1, 1):
            hip = empty('hip', (side * .17, 0, 1.12), B); knee = empty('knee', (0, 0, -.52), hip)
            bare = s.get('shorts')
            box((0, 0, -.25), (.30, .30, .55), legs, hip, .06)
            box((0, 0, -.25), (.22, .22, .54) if bare else (.29, .29, .56), skin if bare else legs, knee, .05)
            if not bare: box((0, 0, -.47), (.32, .32, .11), legs, knee, .04)
            ankle = empty('ankle', (0, 0, -.52), knee)
            box((0, -.06, -.03), (.31, .46, .17), shoes, ankle, .07)
            box((0, -.06, -.11), (.33, .48, .05), mat('e8e0d0' if name in ('niko', 'ziggy', 'mimi') else '17130f', .6), ankle, .015)
            self.ankles.append(ankle)
            if bare or name in ('niko', 'mimi'):
                box((side * .15, -.01, -.3), (.07, .2, .2), legs, hip, .02)
            self.hips.append(hip); self.knees.append(knee)
        box((0, 0, 1.13), (.66, .34, .18), legs, B, .05)
        # torso
        box((0, 0, 1.52), (.70, .38, .66), top, B, .10, taper=.94)
        self.chest = B
        if name == 'niko':
            box((0, 0, 1.22), (.72, .40, .12), cloth('8f3d1c'), B, .04)
            box((0, -.205, 1.37), (.44, .04, .24), top, B, .03, taper=.75)
            box((0, .10, 1.86), (.62, .34, .18), top, B, .09)
            strand([(-.24, -.10, 1.86), (0, -.24, 1.78), (.24, -.10, 1.86)], .055, top, B)
            for x in (-.09, .09):
                strand([(x, -.25, 1.78), (x * 1.1, -.215, 1.66), (x * 1.15, -.215, 1.52)], .012, mat('b98a54'), B)
                box((x * 1.15, -.215, 1.50), (.035, .035, .07), mat('8a5f36'), B, .008)
        if name == 'ziggy':
            box((0, -.195, 1.55), (.16, .02, .55), cloth('2b2529'), B, .005)
            box((0, -.21, 1.50), (.015, .01, .55), mat('bdb8b0', .3), B, .003)
            box((0, 0, 1.22), (.72, .40, .11), cloth('43243d'), B, .04)
            box((0, .12, 1.85), (.58, .30, .17), top, B, .08)
            for x in (-.11, .11): strand([(x, -.21, 1.84), (x, -.23, 1.68), (x, -.215, 1.55)], .011, mat('d8d3ca'), B)
        if name == 'dex':
            box((0, 0, 1.22), (.71, .39, .10), top, B, .03)
            for x in (-.22, -.11, 0, .11, .22):
                for dx in (-.018, .018):
                    strand([(x + dx, -.195, 1.26), (x - dx, -.198, 1.40), (x + dx, -.195, 1.54)], .011, top, B)
            box((0, -.19, 1.76), (.22, .02, .20), mat('e6dcc4'), B, .005, (0, math.pi, 0), taper=.1)
            for x in (-.09, .09): box((x, -.20, 1.83), (.14, .03, .07), mat('efe7d2'), B, .01, (0, x * 4, 0))
        if name == 'mimi':
            y = cloth('c79328')
            box((0, 0, 1.30), (.71, .39, .24), y, B, .05); box((0, -.19, 1.52), (.42, .05, .30), y, B, .02)
            box((0, -.225, 1.50), (.22, .02, .17), y, B, .01)
            for x in (-.19, .19):
                box((x, -.20, 1.73), (.075, .03, .28), y, B, .01); box((x, -.22, 1.65), (.06, .02, .06), mat('b9b2a4', .3), B, .01)
        if name == 'grandpa':
            box((0, -.19, 1.70), (.24, .02, .32), mat('e6dcc4'), B, .005, (0, math.pi, 0), taper=.15)
            for x in (-.22, -.15):
                for sx in (x, -x):
                    strand([(sx, -.195, 1.25), (sx + .03, -.2, 1.45), (sx - .02, -.195, 1.65), (sx, -.18, 1.80)], .014, top, B)
            for z in (1.27, 1.39, 1.51): box((0, -.205, z), (.05, .025, .05), mat('2b1d14', .4), B, .02)
            for x in (-.21, .21): box((x, -.20, 1.34), (.20, .025, .14), top, B, .01)
        if name == 'null':
            box((0, 0, .92), (.80, .46, .90), top, B, .03, taper=.82)
            box((0, -.235, 1.15), (.03, .02, 1.3), mat('0b0a0d'), B, .004)
            for x in (-.15, .15): box((x, -.22, 1.68), (.20, .03, .34), top, B, .008, (0, x * 2.2, 0), taper=.4)
            box((0, 0, 1.22), (.74, .42, .09), mat('121116', .5), B, .01)
        # arms
        self.shoulders, self.elbows = [], []
        for side in (-1, 1):
            sh = empty('shoulder', (side * .43, 0, 1.76), B); el = empty('elbow', (side * .04, 0, -.38), sh)
            box((side * .02, 0, -.18), (.22, .25, .46), sleeve, sh, .08)
            fore = skin if s.get('short_sleeve') else sleeve
            box((0, 0, -.16), (.19, .22, .36), fore, el, .06)
            if not s.get('short_sleeve'):
                cuff = {'niko': '8f3d1c', 'ziggy': '43243d', 'dex': 'e6dcc4', 'grandpa': '4a3527', 'null': '262a31'}[name]
                box((0, 0, -.32), (.23, .26, .10), cloth(cuff), el, .03)
            box((0, -.01, -.46), (.19, .21, .20), mat('30333a') if name == 'null' else skin, el, .06)
            sh.rotation_euler.y = -side * .07
            self.shoulders.append(sh); self.elbows.append(el)
        # head
        self.head = H = empty('head', (0, 0, 1.88), B)
        self.brows, self.eyes, self.mouth, self.corners = [], [], None, []
        if name == 'null':
            hood = cloth('343943')
            box((0, .06, .36), (.70, .58, .72), hood, H, .08, taper=.72)
            box((0, -.225, .31), (.46, .03, .50), mat('020203', 1), H, .02, taper=.7)
            for x, r in ((-.29, -.14), (.29, .14)): box((x, -.22, .33), (.13, .16, .66), hood, H, .03, (0, -r, 0))
            box((0, -.24, .66), (.52, .22, .12), hood, H, .03, (.28, 0, 0))
            for x in (-.09, .09): self.eyes.append(box((x, -.248, .33), (.045, .015, .045), mat('36e4ee', emit=9), H, .012))
            return
        box((0, 0, .06), (.20, .20, .14), skin, H, .03)
        box((0, 0, .36), (.58, .50, .54), skin, H, .09)
        for x in (-.125, .125):
            self.eyes.append(box((x, -.253, .34), (.062, .014, .088), dark, H, .02))
            br = box((x, -.262, .445), (.135, .022, .036 if name != 'grandpa' else .055),
                     mat('cfccc8') if name == 'grandpa' else mat('2e1c14'), H, .008)
            br['x'] = x; self.brows.append(br)
        box((0, -.258, .265), (.045, .03, .05), skin, H, .012)
        self.mouth = box((0, -.253, .185), (.12, .012, .022), mat('6e3b2c'), H, .006)
        self.corners = [box((x, -.253, .185), (.03, .012, .022), mat('6e3b2c'), H, .004) for x in (-.07, .07)]
        if name == 'dex':
            gold = mat('b07a2c', .3)
            for x in (-.13, .13):
                pts = [(x + .092 * math.cos(a), -.28, .34 + .092 * math.sin(a)) for a in [i * math.tau / 8 for i in range(9)]]
                strand(pts, .011, gold, H)
            strand([(-.04, -.28, .35), (.04, -.28, .35)], .01, gold, H)
        if name == 'grandpa':
            line = mat('b98560', .7)
            for x in (-.17, .17):
                box((x, -.251, .25), (.09, .008, .012), line, H, .002, (0, x * 2.5, 0))
                box((x * .6, -.251, .20), (.012, .008, .08), line, H, .002, (0, -x * 2.0, 0))
            for z in (.51, .545): box((0, -.251, z), (.30, .008, .009), line, H, .002)
        self._hair(s['style'], mat(s['hair'], .65, .25, 30), H)

    def _hair(self, style, m, H):
        box((0, .05, .60), (.62, .50, .15), m, H, .07)
        box((0, .245, .40), (.60, .10, .46), m, H, .05)
        j = lambda a=.035: random.uniform(-a, a)
        if style in ('curly', 'swept'):
            for i in range(9):
                x = -.29 + i * .072; lift = .17 if style == 'curly' else .12
                strand([(x * .7, .20, .62), (x + j(), .02, .65 + lift * .9 + j()), (x + .09, -.20, .66 + j()),
                        (x + .12 + j(), -.275, .55 + j())], .060, m, H)
            for i in range(6):
                x = -.25 + i * .1
                strand([(x, -.02, .66), (x + j(.07), .2, .76 + j()), (x + j(.07), .31, .58), (x, .30, .42)], .058, m, H)
            for side in (-1, 1):
                for k in range(3):
                    strand([(side * .24, -.12 + k * .13, .66), (side * .34, -.10 + k * .13, .56), (side * .31, -.13 + k * .13, .40 + j())], .048, m, H)
        elif style in ('bob', 'pony'):
            low = .06 if style == 'bob' else .40
            for side in (-1, 1):
                for k in range(5):
                    y = -.16 + k * .10
                    strand([(side * .04, y, .70), (side * .30, y - .02, .62 + j()), (side * .37, y, .34 + j()), (side * .31 + j(), y - .03, low + j(.06))], .058, m, H)
                strand([(side * .02, -.10, .71), (side * .20, -.29, .62), (side * .31, -.27, .44), (side * .33, -.22, .24)], .050, m, H)
            for i in range(6):
                x = -.28 + i * .112
                strand([(x * .5, 0, .70), (x, .30, .60), (x * 1.05, .33, .30), (x, .28, .10 if style == 'bob' else .42)], .060, m, H)
            if style == 'pony':
                box((0, .30, .66), (.14, .14, .14), mat('5a2a30'), H, .04)
                for i in range(8):
                    x = j(.14)
                    strand([(x * .3, .30, .66), (x - .12, .45, .80 + j()), (x - .26, .47, .50), (x - .30 + j(.06), .40, .12 + j(.1))], .055, m, H)

    def expression(self, e, frame=None):
        tilt = dict(neutral=0, happy=-.06, worried=.30, angry=-.34, surprised=.08, scared=.34, smirk=-.10)[e]
        up = dict(surprised=.06, scared=.05, happy=.015).get(e, 0)
        for br in self.brows:
            side = 1 if br['x'] > 0 else -1
            br.rotation_euler.y = side * tilt; br.location.z = .445 + up
        if self.mouth:
            w, h = dict(surprised=(.085, .10), scared=(.13, .075), happy=(.17, .04), worried=(.10, .022)).get(e, (.12, .022))
            self.mouth.scale = (w / .12, 1, h / .022)
        lift = dict(happy=(.028, .028), smirk=(0, .026), worried=(-.022, -.022)).get(e, (0, 0))
        for c, dz in zip(self.corners, lift): c.location.z = .185 + dz; c.hide_render = e in ('surprised', 'scared', 'neutral', 'angry')
        k = 1.35 if e in ('surprised', 'scared') else 1.0
        if self.name != 'null':
            for eye in self.eyes: eye.scale = (1, 1, k)
        if frame is not None:
            for br in self.brows:
                br.keyframe_insert('rotation_euler', frame=frame)
                br.keyframe_insert('location', frame=frame)
            if self.mouth: self.mouth.keyframe_insert('scale', frame=frame)
            for c in self.corners:
                c.keyframe_insert('location', frame=frame); c.keyframe_insert('hide_render', frame=frame)
            for eye in self.eyes: eye.keyframe_insert('scale', frame=frame)

def cat(loc=(0, 0, 0)):
    root = empty('morph', loc); m = mat('a89f91', .9, .2); d = mat('17130f')
    box((0, .05, .18), (.26, .34, .28), m, root, .02, taper=.65)
    box((0, -.06, .40), (.32, .24, .24), m, root, .025)
    for x in (-.1, .1):
        box((x, -.06, .57), (.11, .07, .13), m, root, .008, taper=.05)
        box((x * .65, -.186, .41), (.035, .012, .045), d, root, .006)
        box((x * .7, -.13, .05), (.08, .10, .10), m, root, .02)
    strand([(.08, .2, .08), (.28, .24, .14), (.30, .2, .40)], .035, m, root)
    return root
