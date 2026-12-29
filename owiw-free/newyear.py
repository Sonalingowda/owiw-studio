"""New Year episode blocking rigs. Shared square geography; event-local visual effects.
All geometry is original procedural Blender geometry. This is previsualization,
not a final fluid simulation or cinematic crowd system."""
import bpy, math, random
from mathutils import Vector
import cast, sets, stage, acting, world_layout
from cast import box, mat, empty, strand

ACTIONS={'countdown','wish_demo','bell_mishap','preview_disaster','cancel_wish','cliffhanger','recap_wave','dam_repair','alternate_flood','alternate_safe','counter_wish','restore_reveal','hero_payoff'}
WAVE={'preview_disaster','cancel_wish','cliffhanger','recap_wave','alternate_flood','counter_wish','restore_reveal'}
def text3(value,loc,size,material,parent=None):
    cu=bpy.data.curves.new('sign','FONT'); cu.body=value; cu.align_x='CENTER'; cu.align_y='CENTER'; cu.size=size; cu.extrude=.008; cu.materials.append(material)
    o=cast.link(bpy.data.objects.new('sign',cu),parent);o.location=loc;o.rotation_euler=(math.pi/2,0,0);return o
def mesh_obj(name,verts,faces,material,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(material)
    o=cast.link(bpy.data.objects.new(name,me),parent);return o
def torus(loc,r,thick,material,parent=None):
    points=[(r*math.cos(i*math.tau/32),0,r*math.sin(i*math.tau/32)) for i in range(33)]
    o=strand(points,thick,material,parent);o.location=loc
    for p in o.data.splines[0].bezier_points: p.radius=1
    return o
def paper(loc=(0,0,0),label=''):
    g=empty('wish',loc);box((0,0,0),(.25,.026,.34),mat('fff0ae',.45,emit=1.15),g,.012)
    if label:
        text3(label,(0,-.019,0),.040,mat('704524'),g)
    else:
        for z in (-.08,0,.08): box((0,-.017,z),(.17,.008,.012),mat('987246'),g,.002)
    return g
def pencil(loc=(0,0,0)):
    g=empty('pencil',loc);box((0,0,0),(.035,.035,.27),mat('dfaa49'),g,.006);box((0,0,.145),(.025,.025,.035),mat('413023'),g,.002,taper=.15);return g
def umbrella(loc,broken=False,color='a54545'):
    g=empty('umbrella',loc); strand([(0,0,0),(0,0,.64)],.018,mat('564f48'),g)
    verts=[(0,0,.65)]+[(.42*math.cos(i*math.tau/10),.42*math.sin(i*math.tau/10),.43+(.1 if broken and i==2 else 0)) for i in range(10)]
    mesh_obj('umbrella_canopy',verts,[(0,1+i,1+(i+1)%10) for i in range(10)],mat(color,.8),g)
    return g
def build_clock():
    g=empty('countdown_clock',world_layout.LANDMARKS['clock']); bronze=mat('ae7936',.32); gold=mat('ffd67d',.28,emit=.8)
    box((0,0,1.5),(2.8,1.1,3),mat('445669',.58),g,.09)
    box((0,-.61,1.25),(1.28,.05,1.55),mat('22343e',.23),g,.06)
    box((0,-.65,1.75),(1.0,.08,.13),bronze,g,.025)
    box((0,-.66,.54),(.85,.08,.16),gold,g,.02)
    box((0,0,3.25),(3.2,1.35,.30),bronze,g,.065)
    box((0,-.76,3.23),(1.65,.055,.48),mat('17232c'),g,.045)
    box((0,0,4.7),(3.45,.7,2.9),mat('283b49'),g,.20)
    # original gold clock structure, luminous readable dial
    torus((0,-.39,4.85),1.35,.09,gold,g)
    alarm=torus((0,-.48,4.85),1.35,.07,mat('ff3238',emit=4),g)
    alarm.name='clock_red_alarm';alarm.hide_render=True
    for i in range(12):
        a=i*math.tau/12
        box((1.11*math.sin(a),-.425,4.85+1.11*math.cos(a)),(.055,.055,.18),gold,g,.008,(0,a,0))
    h=empty('clock_hand',(0,-.47,4.85),g)
    box((0,0,.42),(.065,.045,.84),gold,h,.01)
    box((.25,0,0),(.5,.045,.05),gold,h,.01)
    counter_nodes=[]
    for value in ['00:10','00:05','00:01','00:00','23:59','2027']:
        o=text3(value,(0,-.80,3.23),.38,mat('ffdc84',emit=2.5),g);counter_nodes.append((value,o))
    return g,h,counter_nodes
def mountain(x,y,h):
    v=[(x-5,y-2,0),(x+6,y-2,0),(x+4,y+5,0),(x-4,y+5,0),(x+.6,y+1,h)]
    return mesh_obj('mountain',v,[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat('586b7c',.95))
def square(environment="night"):
    rng=random.Random(2026);houses=[]
    box((0,3,-.1),(32,30,.2),mat('515c6a',.65),bevel=0)
    for x in range(-6,7):
        for y in range(-4,10): box((x*.84,y*.84,.012),(.82,.82,.024),mat(['68717a','737982','606b76'][(x+y)%3]),bevel=.004)
    for side in (-1,1):
        for y in (-3,1,5,9):
            before=set(bpy.context.scene.objects);sets.house(side*7,y,side,rng,snow=environment=="snow")
            root=empty('town_house',(side*7,y,0));houses.append(root)
            for ob in set(bpy.context.scene.objects)-before-{root}:
                local=ob.location.copy();ob.parent=root;ob.location=local-root.location
        for y in (-1,4,9):
            sets.pine((side*(6.8 if side==1 else 4.8),y,0),1.5)
            lamp_x=side*(6.0 if side==1 else 3.7)
            box((lamp_x,y,1.65),(.11,.11,3.3),mat('202d39'),bevel=.02)
            sets.ball((lamp_x,y,3.32),.15,mat('ffd58b',emit=9))
    for x,y,h in [(-10,20,10),(-3,21,12),(5,20,11),(13,25,8)]:mountain(x,y,h)
    # World sky stays open above the mountain silhouettes.
    for i in range(64 if environment in ('night','snow') else 0):
        x=rng.uniform(-27,27);z=rng.uniform(7,22)
        sets.ball((x,34,z),rng.uniform(.018,.046),mat('d3e8ff',emit=2.4))
    for side in (-1,1):
        for y in (0,6):
            box((side*4.3,y,.36),(1.3,.42,.13),mat('8a6546'),bevel=.035)
            for dx in (-.45,.45):
                box((side*4.3+dx,y,.19),(.12,.37,.38),mat('303b48'),bevel=.02)
    for y in (0,4,8):
        pts=[(-4.0+i*.5,y,4.7-.55*math.sin(math.pi*i/16)) for i in range(17)]
        strand(pts,.012,mat('303339'),None)
        for i,(x,yy,z) in enumerate(pts[1:-1]):
            sets.ball((x,yy,z-.075),.045,mat(['ffc67b','ff8157','b1dbff'][i%3],emit=4))
    
    if environment=='day':stage.lights((1,.94,.82),(.77,.87,1),2.0,(.45,.49,.55))
    elif environment=='storm':stage.lights((.65,.75,.9),(.42,.57,.8),1.15,(.12,.15,.21))
    else:stage.lights((1,.86,.70),(.5,.74,1),1.45,(.10,.13,.19))
    # A dark camera background retains the ambient lighting of the square.
    nt=bpy.context.scene.world.node_tree
    base=nt.nodes.get('Background');sky=nt.nodes.new('ShaderNodeBackground')
    sky.inputs['Color'].default_value=cast.rgb({'day':'90b9d8','storm':'34455b','snow':'344052','night':'101d35'}[environment]);sky.inputs['Strength'].default_value=1.0
    ray=nt.nodes.new('ShaderNodeLightPath');mix=nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(ray.outputs['Is Camera Ray'],mix.inputs[0]);nt.links.new(base.outputs[0],mix.inputs[1]);nt.links.new(sky.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('World Output').inputs['Surface'])
    # bell arch is visible in the same position in every square shot
    for x in (-4.2,-2.4): box((x,3,1.8),(.25,.25,3.6),mat('9e825e'),bevel=.05)
    box((-3.3,3,3.61),(2.1,.45,.27),mat('9e825e'),bevel=.04)
    bell=empty('emergency_bell',world_layout.LANDMARKS['bell'])
    box((0,0,-.22),(.74,.65,.50),mat('b88846',.3),bell,.10,taper=.55)
    sets.ball((0,0,-.53),.13,mat('8a5a2f'),bell)
    rope=empty('emergency_rope',(-3.3,3,2.72))
    strand([(0,0,0),(0,-.10,-.86),(0,-.24,-1.54)],.035,mat('ad9466'),rope)
    # Covered plinth only; statue geometry is constructed exclusively in Part 2 reveal action.
    box((4,5,.30),(1.7,1.7,.60),mat('555d65'),bevel=.06)
    cover=make_cover()
    clock,hand,digits=build_clock()
    return bell,rope,cover,clock,hand,digits,houses
def make_cover():
    """A folded, opaque velvet drape with lip at the plinth, animated as one piece."""
    verts=[];faces=[];n=48;rows=18
    for j in range(rows+1):
        t=j/rows;z=.05+2.85*t
        r=(.91-.27*t)*(1+.065*math.sin(12*t))
        if t>.82:r*=max(.03,(1-t)/.18)
        for i in range(n):
            a=i*math.tau/n;rr=r*(1+.09*math.sin(8*a+1.9*t)+.035*math.cos(13*a))
            verts.append((rr*math.cos(a),rr*math.sin(a),z+.025*math.cos(8*a)*(1-t)))
    for j in range(rows):
        for i in range(n):
            k=j*n+i;h=j*n+(i+1)%n;faces.append((k,h,h+n,k+n))
    faces.append(tuple(range(rows*n,(rows+1)*n)))
    o=mesh_obj('statue_velvet_cover',verts,faces,mat('842c38',.82,.22,35))
    for f in o.data.polygons:f.use_smooth=True
    o.location=world_layout.LANDMARKS['statue'];return o

def make_wave():
    """Original stylized breaking wave: solid curled mesh, foam ribbons and spray."""
    g=empty('flood_wave',(0,11,0));verts=[];faces=[];N=52;M=28
    def surface(x,k):
        crest=1+.055*math.sin(x*.54)+.027*math.cos(x*1.2)
        z=12.5*crest*(k if k<.80 else .80+.20*math.sin((k-.8)/.2*math.pi*.82))
        y=1.2-5.2*k**1.9+.32*math.sin(x*.65+k*6)+.14*math.cos(x*1.7-k*9)
        return (x,y,z)
    for j in range(M+1):
        for i in range(N+1):verts.append(surface(-15+30*i/N,j/M))
    for j in range(M):
        for i in range(N):
            a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
    water=mat('176d90',.21, .28, 7,emit=.12)
    wave=mesh_obj('water_wall',verts,faces,water,g)
    for p in wave.data.polygons:p.use_smooth=True
    shell=wave.modifiers.new('water thickness','SOLIDIFY');shell.thickness=.27
    foam=mat('c9eef7',.48,emit=.48)
    blue=mat('67bbd8',.36,emit=.2)
    rng=random.Random(211)
    # Flow ridges follow the crest surface, not a row of disconnected spheres.
    for row in (.77,.82,.87,.93,.98):
        for i in range(13):
            x=-15+i*2.3+rng.uniform(-.4,.4)
            pts=[]
            for j in range(7):
                xx=x+j*.34;k=min(1,row+.018*math.sin(j*.9+i))
                px,py,pz=surface(xx,k);pts.append((px,py-.20,pz+.07))
            strand(pts,rng.uniform(.055,.14),foam if row>.85 else blue,g)
    spray=[]
    for _ in range(76):
        x=rng.uniform(-14,14);px,py,pz=surface(x,.91)
        o=sets.ball((px,py-rng.uniform(.15,1.2),pz+rng.uniform(.1,.85)),rng.uniform(.025,.10),foam,g)
        spray.append((o,o.location.copy(),rng.uniform(0,math.tau)))
    return g,spray

def crowd(exclude,action):
    rng=random.Random(80); people=[]
    for i in range(8):
        name=['ziggy','dex','mimi','grandpa'][i%4]
        if name in exclude:continue
        slot=world_layout.crowd_slots(action)[i];c=cast.Character(name,slot[:3],slot[3])
        c.expression('happy'); c.root.scale*=rng.uniform(.86,1.0)
        # Wardrobe variations are local to background models; never touch the main cast.
        top=cast.SPECS[name]['top']; new=mat(['385b70','765c91','6e7044','98734b','474b64'][i%5],.85)
        for o in c.body.children_recursive:
            if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith(top):
                o.data.materials[0]=new
        people.append(c)
    return people
def bronze_statue():
    c=cast.Character('niko',world_layout.LANDMARKS['statue'],-.12)
    bronze=mat('b68142',.35,emit=.1)
    for o in c.root.children_recursive:
        if o.type in ('MESH','CURVE') and hasattr(o.data,'materials'):
            o.data.materials.clear();o.data.materials.append(bronze)
    c.shoulders[0].rotation_euler.x=-1.4;c.elbows[0].rotation_euler.x=-.55
    strand([(-.45,0,2.7),(-.45,0,1.1)],.035,bronze,c.root)
    return c
def fade_object(obj):
    # Copy per-object surface so no recurring character material is affected.
    if obj.type!='MESH' or not obj.data.materials:return None
    obj.data=obj.data.copy();m=obj.data.materials[0].copy();obj.data.materials[0]=m
    if not m.use_nodes:return None
    nt=m.node_tree;out=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
    if not out or not out.inputs['Surface'].is_linked:return None
    old=out.inputs['Surface'].links[0].from_socket
    mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent')
    nt.links.new(old,mix.inputs[1]);nt.links.new(tr.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],out.inputs['Surface'])
    return mix.inputs[0]
def dam_set():
    box((0,2,-.10),(25,22,.2),mat('687c78'),bevel=0)
    for x,y,h in [(-7,12,10),(2,14,12),(9,13,9)]:mountain(x,y,h)
    wall=box((0,5,2.3),(13,1.7,4.6),mat('87939a',.78),bevel=.1)
    for x in (-5,-2.5,0,2.5,5):box((x,4.0,2.3),(.35,.48,4.6),mat('5d6c75'),bevel=.06)
    box((0,7,.05),(14,6,.1),mat('277b99',.24),bevel=0)
    crack=strand([(-.4,4.06,4.5),(.15,4.03,3.7),(-.3,4.02,3.05),(.4,4.02,2.4),(.1,4.01,1.45)],.057,mat('252b34'),None)
    patch=box((0,3.98,2.9),(.55,.06,3.2),mat('9ca6a4'),bevel=.03)
    for x in (-1.35,1.35):
        box((x,3.28,1.05),(.13,.13,2.1),mat('66727b'),bevel=.025)
    box((0,3.28,.81),(2.8,.75,.15),mat('906b43'),bevel=.03)
    for x in (-1,1):
        for z in (.25,.52):box((x,2.92,z),(.13,.09,.09),mat('906b43'),bevel=.01)
    
    stage.wall('a9c0c9',23);stage.lights((1,.91,.80),(.65,.8,1),1.15,(.25,.27,.29));return crack,patch
def build(shot,frames,fps,offset=0):
    stage.reset();act=shot['action'];part=shot.get('part',1);environment=world_layout.environment_for(shot)
    dam=shot['set']=='dam'
    if dam: crack,repair=dam_set()
    else:bell,rope,cover,clock,h,digits,houses=square(environment)
    names=list(shot['cast']);people={}
    for i,name in enumerate(names):
        loc=((-0.66+i*1.35),0,0); facing=.25 if i==0 else -.4
        if act=='bell_mishap':loc=(-3.05,.9,0);facing=math.pi
        elif act in ('cancel_wish','counter_wish'):loc=(-.5+i*1.12,2.20,0);facing=math.pi
        elif dam:loc=(-.7+i*1.4,2.5,0);facing=math.pi
        elif act=='hero_payoff':loc=(2.3,2,0);facing=-.20
        c=cast.Character(name,loc,facing);c.expression(shot['cast'][name]);people[name]=c
    lead=people[names[0]];extras=[] if dam else crowd(names,act)
    wave,spray=make_wave() if act in WAVE else (None,[])
    statue=bronze_statue() if act in ('restore_reveal','hero_payoff') else None
    if statue and act=='hero_payoff':cover.hide_render=True
    pullers=[]
    if act=='restore_reveal':
        for name,loc,facing in [('dex',(5.3,4.6,0),1.2),('mimi',(5.8,5.4,0),1.5)]:
            c=cast.Character(name,loc,facing);c.expression('happy');pullers.append(c)
        lead.root.location=(2.6,3.1,0);lead.root.rotation_euler.z=-.7
    if act=='hero_payoff':
        lead.root.location=(2.7,3.0,0); lead.root.rotation_euler.z=-.2
    if act in ('cliffhanger','recap_wave'):
        lead.root.location=(-1.7,.6,0);lead.root.rotation_euler.z=-.2
    # Each crowd member uses a fixed original model. Vary reactions, not anatomy.
    crowd_fades=[]
    if act in WAVE:
        for c in extras:
            sockets=[];cache={}
            for o in c.root.children_recursive:
                if o.type=='MESH' and o.data.materials:
                    m=o.data.materials[0]
                    if m.name not in cache:
                        socket=fade_object(o)
                        if socket:cache[m.name]=(o.data.materials[0],socket);sockets.append(socket)
                    else:
                        o.data=o.data.copy();o.data.materials[0]=cache[m.name][0]
            crowd_fades.append(sockets)
    
    wish=paper((0,3.32,1.5),{'preview_disaster':'The day\nI fell','cancel_wish':'The day\nI fell','counter_wish':"Niko's\nlast wish",'wish_demo':'The broken\numbrella'}.get(act,'')) if not dam and act not in ('bell_mishap','hero_payoff') else None
    original_wish=paper((0,3.27,1.40),'The day\nI fell') if act=='counter_wish' else None
    if original_wish:original_wish.name='locked_original_wish'
    if wish and act=='counter_wish':wish.name='counter_wish_paper'
    pen=pencil() if act in ('wish_demo','preview_disaster','counter_wish') else None
    umb=[umbrella((-1.6,.4,.14),True),umbrella((-.25,.45,.14),False,'548a9c')] if act=='wish_demo' else []
    debris=[]
    if act in WAVE and not dam:
        for i,house in enumerate(houses):
            for j in range(3):
                rng=random.Random(400+i*7+j)
                ob=box((house.location.x+rng.uniform(-.8,.8),house.location.y+rng.uniform(-.5,.5),rng.uniform(.35,1.9)),(.22,.25,.18),mat('68717a'),bevel=.025)
                ob.name='town_debris';debris.append((ob,ob.location.copy(),i,j))
    cracks=[]
    if act in WAVE and not dam:
        for i in range(3): cracks.append(strand([(i-1,-2,.03),(i-.8,-.75,.035),(i-1.35,.4,.032),(i-.6,1.5,.03)],.045,mat('232b35'),None))
    crowd_papers=[(c,paper()) for c in extras] if act=='countdown' else []
    fireworks=[]
    if act=='hero_payoff':
        text3('2027',(4,8.5,6.25),.85,mat('ffde8c',emit=3))
        for j,(x,z) in enumerate([(-2,7),(2,8),(6,7.3)]):
            g=empty('firework',(x,8,z))
            for k in range(18):
                a=k*math.tau/18
                strand([(0,0,0),(.55*math.cos(a),0,.55*math.sin(a)),(1.25*math.cos(a),0,1.25*math.sin(a))],.018,mat('ffce70',emit=7),g)
            fireworks.append(g)
    fades=[]
    if act in ('cancel_wish','cliffhanger','recap_wave','counter_wish'):
        for e in lead.elbows:
            for o in e.children:
                if o.type=='MESH' and o.location.z<-.40:
                    socket=fade_object(o)
                    if socket:fades.append(socket)
    # Direct camera against same world map. Framing deliberately varies by story beat.
    if act=='countdown': pos,tgt,lens=(6,-15,10),(0,3,3.0),37
    elif act=='wish_demo':pos,tgt,lens=(-.55,-5.8,2.45),(.02,.0,1.55),40
    elif act=='bell_mishap':pos,tgt,lens=(-2.7,-1.3,2.15),(-3.1,2.5,1.9),32
    elif act=='dam_repair':pos,tgt,lens=(2,-7,4.7),(0,4,2.7),40
    elif act in ('cliffhanger','recap_wave'):pos,tgt,lens=(-2.8,-7.4,1.15),(-.6,3.5,5.8),23
    elif act=='cancel_wish':pos,tgt,lens=(3.5,-7.5,2.8),(0,3.0,4.3),29
    elif act=='counter_wish':pos,tgt,lens=(3.6,-3.8,2.45),(0,2.85,1.9),46
    elif act=='restore_reveal':pos,tgt,lens=(4.1,-2.7,2.55),(3.9,4.4,2.15),37
    elif act=='hero_payoff':pos,tgt,lens=(4.0,-4.0,2.8),(3.9,4.4,3.55),32
    elif act=='preview_disaster':pos,tgt,lens=(.5,-8.5,3.2),(0,3.3,4.5),29
    else:pos,tgt,lens=(1.5,-8.5,4.2),(0,3.1,3.1),38
    cam=stage.camera(pos,tgt,lens);sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=frames;sc.render.fps=fps
    duration=frames/fps
    weather=sets.snowfall(220,(-7,7),(-4,12),7,seed=22) if environment=='snow' else None
    if environment=='storm':
        rng=random.Random(222);drops=[]
        for i in range(170):
            o=box((0,0,0),(.014,.014,.28),mat('b3d6ee',emit=.5),bevel=0,rot=(0,-.18,0))
            drops.append((o,rng.uniform(-7,7),rng.uniform(-4,13),rng.uniform(0,8),rng.uniform(6,9)))
        def weather(f,t):
            for o,x,y,z,v in drops:
                o.location=(x+.4*t,y,(z-v*t)%8);acting.key(o,f,'location')
    for f in range(1,frames+1):
        t=(f-1)/fps;u=(f-1)/max(1,frames-1)
        if weather:weather(f,t)
        if not dam:
            h.rotation_euler.y=-.25-2.4*u;acting.key(h,f,'rotation_euler')
            alarm=bpy.data.objects['clock_red_alarm']
            alarm.hide_render=not (act in WAVE and act!='restore_reveal' and (act!='preview_disaster' or u>.38) and int(t*5)%3!=2)
            acting.key(alarm,f,'hide_render')
            value='23:59'
            if act in WAVE:value='00:10' if u<.55 or act in ('cliffhanger','recap_wave') else ('00:01' if act=='counter_wish' and u<.9 else '00:05')
            if act=='restore_reveal':value='00:00'
            if act=='counter_wish' and u>.9:value='00:00'
            if act=='hero_payoff':value='2027'
            for v,o in digits:o.hide_render=v!=value;acting.key(o,f,'hide_render')
        for i,c in enumerate(extras):
            c.head.rotation_euler.z=.14*math.sin(t+i);c.head.rotation_euler.x=.06*math.sin(2*t+i)
            acting.key(c.head,f,'rotation_euler')
            if act in WAVE:
                amount=.88*acting.ramp(u,.32,.85) if act!='restore_reveal' else .85*(1-acting.ramp(u,.03,.38))
                c.expression('scared' if amount>.15 else 'happy',f)
                c.shoulders[0].rotation_euler.x=-.65*amount
                c.shoulders[1].rotation_euler.x=-.85*amount
                for joint in c.shoulders:acting.key(joint,f,'rotation_euler')
                for socket in crowd_fades[i]:
                    socket.default_value=amount;socket.keyframe_insert('default_value',frame=f)
            elif act in ('countdown','hero_payoff','bell_mishap'):
                c.shoulders[0].rotation_euler.x=-.65-.26*math.sin(4*t+i)
                acting.key(c.shoulders[0],f,'rotation_euler')
        if crowd_papers:
            bpy.context.view_layer.update()
            for c,note in crowd_papers:
                note.location=acting.hand(c,0)+Vector((0,-.025,.09));acting.key(note,f,'location')
        if debris:
            for i,house in enumerate(houses):
                begin=.21+.07*(i%4)
                amount=acting.ramp(u,begin,begin+.48)
                if act=='restore_reveal':amount=1-acting.ramp(u,.02,.40)
                elif act in ('cliffhanger','recap_wave','alternate_flood','counter_wish'):amount=max(.65,amount)
                house.location.z=-2.6*amount;house.rotation_euler.y=(-1 if i<4 else 1)*.20*amount
                house.hide_render=amount>.97
                acting.key(house,f,'location','rotation_euler','hide_render')
                for ob in house.children:ob.hide_render=amount>.97;acting.key(ob,f,'hide_render')
            for ob,base,i,j in debris:
                q=acting.ramp(u,.24+.05*(i%4),.86)
                if act=='restore_reveal':q=1-acting.ramp(u,.01,.40)
                ob.location=base+Vector(((-1 if i<4 else 1)*(.3+j*.35)*q,-.7*q,-min(base.z-.10,base.z*q)))
                ob.rotation_euler=(q*(j+1),q*.7,q*2)
                ob.hide_render=q<.04;acting.key(ob,f,'location','rotation_euler','hide_render')
        if wave:
            wave.location.y=20-9*acting.ease(u)
            if act=='preview_disaster':wave.location.y=23-7*acting.ramp(u,.28,.95);wave.scale.z=.08+.85*acting.ramp(u,.3,.95)
            if act in ('cliffhanger','recap_wave'):wave.location.y=12-1.5*acting.ease(u)
            if act=='restore_reveal':wave.scale.z=max(.001,1-acting.ramp(u,0,.34));wave.location.y=11+15*acting.ramp(u,0,.40)
            if act=='alternate_flood':wave.location.y=10;wave.scale.z=.72
            acting.key(wave,f,'location','scale')
            for o,base,phase in spray:
                o.location=base+Vector((.08*math.sin(t*3+phase),-.35*math.sin(t*2+phase),.29*math.sin(t*3+phase)))
                acting.key(o,f,'location')
        for i,cr in enumerate(cracks):
            cr.hide_render=u<.3 or (act=='restore_reveal' and u>.35);acting.key(cr,f,'hide_render')
        for socket in fades:socket.default_value=.80*acting.ramp(u,.4,.95) if act!='recap_wave' else .6;socket.keyframe_insert('default_value',frame=f)
        for c in people.values():
            c.expression(shot['cast'][c.name],f)
            for eye in c.eyes:eye.scale.z=.1 if (t+.2)%2.8<.085 else 1;acting.key(eye,f,'scale')
        if act=='bell_mishap':
            travel_end=max(.20,duration*.25)
            if t<travel_end:acting.gait(lead,t,travel_end,.9,1.98)
            else:
                lead.root.location.y=1.98+.32*acting.ramp(u,.25,.45)
                for joint in lead.hips+lead.knees+lead.ankles:joint.rotation_euler.x=0
            fall=acting.pulse(u,.24,.43,.66,.9)
            lead.body.rotation_euler.x=.93*fall;lead.body.location.z=-.44*fall
            for joint in lead.knees:joint.rotation_euler.x=.5*fall
            for joint in lead.hips:joint.rotation_euler.x=-.25*fall
            for joint in lead.ankles:joint.rotation_euler.x=-.25*fall
            acting.key(lead.root,f,'location','rotation_euler');acting.key(lead.body,f,'rotation_euler','location')
            for joint in lead.hips+lead.knees+lead.ankles:acting.key(joint,f,'rotation_euler')
            swing=.23*math.sin(t*7)*acting.ramp(u,.36,.47)
            bell.rotation_euler.y=swing;rope.rotation_euler.y=swing*.65
            acting.key(bell,f,'rotation_euler');acting.key(rope,f,'rotation_euler')
            bpy.context.view_layer.update()
            endpoint=rope.matrix_world@Vector((0,-.24,-1.54))
            reach=acting.ramp(u,.24,.43)*(1-acting.ramp(u,.63,.88))
            target=acting.hand(lead,1).lerp(endpoint,reach)
            acting.arm(lead,1,target);acting.key(lead.shoulders[1],f,'rotation_quaternion');acting.key(lead.elbows[1],f,'rotation_quaternion')
            for c in extras:
                c.expression('happy',f)
        if act in ('cancel_wish','counter_wish'):
            if act=='cancel_wish':
                # Use the shared world-space gait while travelling; settle feet at glass.
                lead.root.rotation_euler.z=math.pi
                run_end=max(.35,duration*.47)
                if t<run_end:
                    acting.gait(lead,t,run_end,-1.5,2.25,True)
                else:
                    lead.root.location.y=2.25;lead.body.location.z=0
                    for joint in lead.hips+lead.knees+lead.ankles:joint.rotation_euler.x=0
                acting.key(lead.root,f,'location','rotation_euler');acting.key(lead.body,f,'location')
                for joint in lead.hips+lead.knees+lead.ankles:acting.key(joint,f,'rotation_euler')
            reach=Vector((0,3.28,1.48+.07*math.sin(t*8)))
            acting.arm(lead,1,reach);acting.key(lead.shoulders[1],f,'rotation_quaternion');acting.key(lead.elbows[1],f,'rotation_quaternion')
            if act=='counter_wish' and 'mimi' in people:
                girl=people['mimi'];exchange=Vector((.08,2.75,1.43));slot=Vector((0,3.28,1.75))
                # Shared reachable target for the hand-to-hand exchange, then slot entry.
                acting.arm(lead,1,exchange+Vector((0,0,.045)))
                acting.arm(lead,0,exchange+Vector((-.07,-.04,.12)))
                acting.arm(girl,0,exchange.lerp(slot,acting.ramp(u,.55,.82)))
                for c,i in ((lead,1),(lead,0),(girl,0)):
                    acting.key(c.shoulders[i],f,'rotation_quaternion');acting.key(c.elbows[i],f,'rotation_quaternion')
                bpy.context.view_layer.update()
                l=acting.hand(lead,1);r=acting.hand(girl,0)
                if wish:
                    wish.location=l.lerp(r,acting.ramp(u,.40,.55)).lerp(slot+Vector((0,0,-.14)),acting.ramp(u,.82,.93))
                    wish.hide_render=u>.95
                    for ob in wish.children:ob.hide_render=u>.95;acting.key(ob,f,'hide_render')
                    acting.key(wish,f,'location','hide_render')
                if pen:
                    pen.location=acting.hand(lead,0)+Vector((.015,-.04,.02*math.sin(t*13)))
                    pen.rotation_euler.x=.7
                    pen.hide_render=u>.43
                    for ob in pen.children:ob.hide_render=u>.43;acting.key(ob,f,'hide_render')
                    acting.key(pen,f,'location','rotation_euler','hide_render')
                if original_wish:
                    original_wish.hide_render=u>.95
                    for ob in original_wish.children:ob.hide_render=u>.95;acting.key(ob,f,'hide_render')
                    acting.key(original_wish,f,'hide_render')
        elif act in ('wish_demo','preview_disaster'):
            acting.arm(lead,1,lead.root.location+Vector((.25,-.55,1.44)));acting.key(lead.shoulders[1],f,'rotation_quaternion');acting.key(lead.elbows[1],f,'rotation_quaternion')
            bpy.context.view_layer.update()
            if wish:wish.location=acting.hand(lead,1)+Vector((0,-.04,.08));acting.key(wish,f,'location')
            if pen:pen.location=wish.location+Vector((.06,-.03,.07*math.sin(t*8)));acting.key(pen,f,'location')
            for obj in umb:obj.scale=(1-acting.ramp(u,.50,.90),)*3;acting.key(obj,f,'scale')
        elif act=='dam_repair':
            for i,c in enumerate(people.values()):
                walk_end=max(.2,duration*.30)
                if t<walk_end:acting.gait(c,t,walk_end,.4,2.55,True)
                else:
                    c.root.location.y=2.55;c.body.location.z=0
                    for joint in c.hips+c.knees+c.ankles:joint.rotation_euler.x=0
                acting.key(c.root,f,'location','rotation_euler');acting.key(c.body,f,'location')
                for joint in c.hips+c.knees+c.ankles:acting.key(joint,f,'rotation_euler')
                acting.arm(c,1,(i*.5,3.50,1.8+.25*math.sin(t*4)*acting.ramp(u,.38,.62)));acting.key(c.shoulders[1],f,'rotation_quaternion');acting.key(c.elbows[1],f,'rotation_quaternion')
            repair.scale.z=acting.ramp(u,.4,.85);crack.hide_render=u>.88;acting.key(repair,f,'scale');acting.key(crack,f,'hide_render')
        for i,g in enumerate(fireworks):
            q=(u*2.2+i*.16)%1;g.scale=(max(.03,q*1.4),)*3
            g.hide_render=q<.07 or q>.9;acting.key(g,f,'scale','hide_render')
        if statue and act=='restore_reveal':
            q=acting.ramp(u,.43,.83)
            cover.location.x=4+3.1*q;cover.location.z=.60-.42*acting.ramp(u,.62,.92)
            cover.rotation_euler.y=.85*q;cover.scale.z=1-.64*q;cover.hide_render=u>.95
            acting.key(cover,f,'location','rotation_euler','scale','hide_render')
            for ob in statue.root.children_recursive:
                ob.hide_render=u<.58;acting.key(ob,f,'hide_render')
            for i,c in enumerate(pullers):
                c.root.location.x=5.3+i*.5+1.1*q;acting.key(c.root,f,'location')
                acting.arm(c,0,(4.65+2.0*q,4.6+i*.8,1.64-.45*q))
                acting.key(c.shoulders[0],f,'rotation_quaternion');acting.key(c.elbows[0],f,'rotation_quaternion')
            lead.root.rotation_euler.z=-.7-1.5*acting.ramp(u,.35,.72)
            acting.key(lead.root,f,'rotation_euler')
        if act=='hero_payoff':
            # The statue is already revealed; fireworks are still a separate VFX task.
            lead.head.rotation_euler.z=.22*acting.ease(u);acting.key(lead.head,f,'rotation_euler')
        if act in ('cliffhanger','recap_wave','preview_disaster'):
            acting.gaze(lead,Vector((0,8,8)),.65*acting.ramp(u,.30,.75))
            acting.key(lead.head,f,'rotation_euler')
        elif act in ('counter_wish','wish_demo'):
            if wish:acting.gaze(lead,wish.location,.8);acting.key(lead.head,f,'rotation_euler')
        cp=Vector(pos).lerp(Vector(tgt),.08*acting.ease(u));focus=Vector(tgt);fl=lens
        if act in ('wish_demo','counter_wish','preview_disaster') and wish:
            # A motivated insert for the note; then pull back toward the consequence.
            q=acting.pulse(u,.11,.27,.44,.59)
            cp=cp.lerp(Vector((.45,-2.6,2.5) if act!='counter_wish' else (1.1,.6,2.3)),q*.75)
            focus=focus.lerp(wish.location,q*.88)
            fl=lens+15*q
        cam.location=cp;cam.rotation_euler=(focus-cp).to_track_quat('-Z','Y').to_euler();cam.data.lens=fl
        acting.key(cam,f,'location','rotation_euler');cam.data.keyframe_insert('lens',frame=f)
    return sc
