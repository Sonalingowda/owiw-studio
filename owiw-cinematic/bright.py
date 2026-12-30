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
        # Built-in festive eave lights; instanced with the entire house.
        if lit:
            gold=mat('ffcb73', emit=5.5)
            for side in (-1,1):
                for i in range(9):
                    ball((side*1.48,-1.35+i*.337,2.69),.052,gold,g)
            for i in range(9):
                ball((-1.28+i*.32,-1.78,1.48),.045,gold,g)
            for side in (-1,1):
                for yy in (-.6,.48):
                    box((side*1.31,yy,1.76),(.05,.54,.61),white,g,.014)
                    box((side*1.34,yy,1.76),(.03,.41,.47),glass,g,.008)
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

def festival_streets():
    """Reusable New Year's lighting outside the already decorated town square."""
    import hero
    gold=mat('ffd88e', emit=9); iron=mat('302727', .45)
    # Lightweight strings use one shared bulb collection and real hanging cables.
    lights=proto('festival lamp bulb', lambda g: ball((0,0,0),.088,gold,g))
    def strand_lights(a,b,sag,n):
        pts=[tuple(a[k]+(b[k]-a[k])*i/n-(sag*math.sin(math.pi*i/n) if k==2 else 0) for k in range(3)) for i in range(n+1)]
        cast.strand(pts,.014,iron,None)
        for pt in pts:place(lights,pt)
    # Cross-street promenades: warm lights over the roads, posts on sidewalks.
    for y in (-9,24):
        for x in range(-36,37,9):
            if abs(x)<5: continue
            for side in (-1,1):
                cyl((x,y+side*2.1,0),.075,4.0,iron)
                ball((x,y+side*2.1,4.07),.15,gold)
            strand_lights((x,y-2.1,4.0),(x,y+2.1,4.0),.60,9)
        for side in (-1,1):
            for x in (-36,-27,-18,-9,9,18,27):
                if x==-9:continue
                strand_lights((x,y+side*2.1,4),(x+9,y+side*2.1,4),.65,19)
    # Southern arrival avenue, leading into the existing square.
    for y in (-45,-37,-29,-21,-13):
        for side in (-1,1):
            cyl((side*2.65,y,0),.075,4.2,iron)
            ball((side*2.65,y,4.25),.15,gold)
        strand_lights((-2.65,y,4.2),(2.65,y,4.2),.65,13)
    for y in (-45,-37,-29,-21):
        for side in (-1,1):
            strand_lights((side*2.65,y,4.2),(side*2.65,y+8,4.2),.65,17)
    # A physical year sign at the southern entrance. Tilt towards the aerial camera,
    # but retain a genuine mesh in the scene rather than composited lettering.
    for x in (-3.0,3.0):
        box((x,-11.5,2.45),(.22,.22,4.9),iron,bevel=.035)
    box((0,-11.5,4.9),(6.5,.32,.23),iron,bevel=.035)
    cu=bpy.data.curves.new('New Year 2027','FONT');cu.body='2027';cu.size=1.38;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=.06;cu.bevel_depth=.012;cu.materials.append(mat('ffcb70',emit=4))
    sign=cast.link(bpy.data.objects.new('New Year 2027',cu))
    sign.location=(0,-11.53,5.48);sign.rotation_euler.x=math.radians(47)
    # Perimeter streets tie the decoration into an uninterrupted neighborhood.
    for side in (-1,1):
        for y in (-24,-12,0,12,24,36):
            x=side*43.9
            cyl((x,y,0),.065,3.4,iron);ball((x,y,3.47),.15,gold)
            if y<36:strand_lights((x,y,3.4),(x,y+12,3.4),.7,20)
    # Illuminate the streets with a restrained set of real lights, rather than
    # a point light for every bulb.
    for x,y in ((-27,-9),(-9,-9),(9,-9),(27,-9),(-27,24),(-9,24),(9,24),(27,24),(0,-37),(0,-21)):
        hero.point((x,y,4.0),115,(1,.65,.28),1.0)

# Fixed, irregular ridge meshes. Geometry and material zones are deterministic
# across day/night; snow follows the actual surface instead of floating cones.
def mountain_ridge(x, y, h, color, night, seed):
    from mathutils import noise, Vector
    r=random.Random(seed); rings=18; sectors=52
    radius=h*.72; phase=r.uniform(0,math.tau)
    verts=[]; faces=[]; face_z=[]
    for j in range(rings+1):
        t=j/rings
        for k in range(sectors):
            a=k*math.tau/sectors
            irregular=1+.16*math.sin(3*a+phase)+.09*math.sin(7*a+phase*1.3)
            radial=radius*t*irregular
            xx=radial*math.cos(a)+h*.10*(1-t)*math.sin(phase)
            yy=radial*math.sin(a)*.78+h*.06*(1-t)*math.cos(phase)
            # Crag ridges converge at the crest; different angles produce
            # separate steep gullies instead of a repeating pyramid.
            ridge=.15*math.sin(a*5+phase+2*t)+.10*math.cos(a*9-phase)
            n=noise.noise_vector(Vector((xx*.11,yy*.11,seed*.013)))[0]
            z=h*max(0,(1-t)**1.18+(ridge+n*.11)*math.sin(math.pi*t))
            if j==0: xx+=.035*math.cos(a); yy+=.035*math.sin(a)
            verts.append((xx,yy,z))
    for j in range(rings):
        for k in range(sectors):
            a=j*sectors+k;b=j*sectors+(k+1)%sectors;c=b+sectors;d=a+sectors
            faces.extend(((a,d,b),(b,d,c)))
    faces.append(tuple(range(sectors)))
    mesh=bpy.data.meshes.new('Mountain ridge mesh');mesh.from_pydata(verts,[],faces);mesh.update()
    import hero
    rock=hero.surface('ridge rock',color if not night else '39475f',.87,4,.09)
    rock_dark=hero.surface('ridge slate','465367' if night else '63766a',.84,5,.07)
    snow=hero.surface('ridge snow','c2d0de' if night else 'edf2f4',.78,7,.06)
    for m in (rock,rock_dark,snow):mesh.materials.append(m)
    for poly in mesh.polygons:
        cx,cy,cz=poly.center
        snowline=h*(.68+.075*math.sin(cx*.3+seed)+.045*math.cos(cy*.5))
        poly.material_index=2 if cz>snowline else (1 if noise.noise_vector(Vector((cx*.18,cy*.18,cz*.09)))[1]>.16 else 0)
        poly.use_smooth=True
    obj=cast.link(bpy.data.objects.new('Mountain ridge %02d'%seed,mesh));obj.location=(x,y,0)
    return obj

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
    # Smaller lanes link each residential block to the two main cross streets.
    # They stay outside the existing central plaza and shop lots.
    asphalt=mat('414650', .72, .20, 14); curb=mat('a09b92', .75)
    for side in (-1,1):
        outer=side*42.35
        box((outer,4,-.01),(2.8,68,.10),asphalt,bevel=.025)
        for dx in (-1.65,1.65):
            box((outer+dx,4,.01),(.35,68,.09),curb,bevel=.02)
        for y in (-23.5,-17,-2,5,11,16.5,32):
            start=12.0 if y<-8 or y>20 else 13.8
            end=43.0; mid=side*(start+end)/2
            box((mid,y,-.015),(end-start,1.34,.075),asphalt,bevel=.015)
            for dy in (-.83,.83):
                box((mid,y+dy,.012),(end-start,.26,.065),curb,bevel=.012)
        # One small lit park on each side of the square, keeping the clear
        # space between shops and houses accessible.
        for y in (3,9):
            box((side*10.8,y,.005),(2.6,3.2,.06),mat('8b8275',.86),bevel=.06)
            box((side*10.8,y,.08),(1.8,2.4,.14),mat('456040',.9),bevel=.12)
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
    for i,(x,y,h,col) in enumerate(((-38,78,30,'7fae8a'),(-15,86,40,'8fa9d6'),(13,82,36,'74a882'),(38,76,28,'8fa9d6'),(-60,70,24,'74a882'),(60,70,26,'7fae8a'),(0,96,46,'a9bde4'))):
        mountain_ridge(x,y,h,col,night,71+i)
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
    if night: festival_streets()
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
        sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 1.05; sun.color = (1, .76, .56); sun.angle = .19
        cast.link(bpy.data.objects.new('sun', sun)).rotation_euler = (math.radians(60), 0, math.radians(-35))
        fill = bpy.data.lights.new('fill', 'SUN'); fill.energy = .65; fill.color = (.49, .65, 1); fill.angle = .40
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
