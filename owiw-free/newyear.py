"""New Year episode blocking rigs. Shared square geography; event-local visual effects.
All geometry is original procedural Blender geometry. This is previsualization,
not a final fluid simulation or cinematic crowd system."""
import bpy, math, random
from mathutils import Vector
import cast, sets, stage, acting
from cast import box, mat, empty, strand

ACTIONS={'countdown','wish_demo','bell_mishap','preview_disaster','cancel_wish','cliffhanger','recap_wave','dam_repair','alternate_flood','counter_wish','restore_reveal','hero_payoff'}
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
    g=empty('countdown_clock',(0,4,0)); bronze=mat('ae7936',.32); gold=mat('ffd67d',.28,emit=.8)
    box((0,0,1.5),(2.8,1.1,3),mat('445669',.58),g,.09)
    box((0,-.61,1.25),(1.28,.05,1.55),mat('22343e',.23),g,.06)
    box((0,-.65,1.75),(1.0,.08,.13),bronze,g,.025)
    box((0,-.66,.54),(.85,.08,.16),gold,g,.02)
    box((0,0,3.25),(3.2,1.35,.30),bronze,g,.065)
    box((0,-.76,3.23),(1.65,.055,.48),mat('17232c'),g,.045)
    box((0,0,4.7),(3.45,.7,2.9),mat('283b49'),g,.20)
    # original gold clock structure, luminous readable dial
    torus((0,-.39,4.85),1.35,.09,gold,g)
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
def square():
    rng=random.Random(2026)
    box((0,3,-.1),(32,30,.2),mat('515c6a',.65),bevel=0)
    for x in range(-6,7):
        for y in range(-4,10): box((x*.84,y*.84,.012),(.82,.82,.024),mat(['68717a','737982','606b76'][(x+y)%3]),bevel=.004)
    for side in (-1,1):
        for y in (-3,1,5,9): sets.house(side*7,y,side,rng)
        for y in (-1,4,9):
            sets.pine((side*4.8,y,0),1.5)
            box((side*3.7,y,1.65),(.11,.11,3.3),mat('202d39'),bevel=.02)
            sets.ball((side*3.7,y,3.32),.15,mat('ffd58b',emit=9))
    for x,y,h in [(-10,20,10),(-3,21,12),(5,20,11),(13,25,8)]:mountain(x,y,h)
    stage.wall('182d4b',31)
    stage.lights((.88,.86,1),(.5,.74,1),1.15,(.10,.13,.19))
    # bell arch is visible in the same position in every square shot
    for x in (-4.2,-2.4): box((x,3,1.8),(.25,.25,3.6),mat('9e825e'),bevel=.05)
    box((-3.3,3,3.61),(2.1,.45,.27),mat('9e825e'),bevel=.04)
    bell=empty('emergency_bell',(-3.3,3,3.22))
    box((0,0,-.22),(.74,.65,.50),mat('b88846',.3),bell,.10,taper=.55)
    sets.ball((0,0,-.53),.13,mat('8a5a2f'),bell)
    rope=strand([(-3.3,3,2.72),(-3.3,2.9,1.86),(-3.3,2.76,1.18)],.035,mat('ad9466'),None)
    # Covered plinth only; statue geometry is constructed exclusively in Part 2 reveal action.
    box((4,5,.30),(1.7,1.7,.60),mat('555d65'),bevel=.06)
    cover=box((4,5,1.63),(1.5,1.5,2.16),mat('9b3734',.9),bevel=.14,taper=.7)
    clock,hand,digits=build_clock()
    return bell,rope,cover,clock,hand,digits
def make_wave():
    # Curved translucent-looking stylized crest, original mesh, not fluid simulation.
    g=empty('flood_wave',(0,11,0));verts=[];faces=[];N=32;M=12
    for j in range(M+1):
        k=j/M
        for i in range(N+1):
            x=-11+22*i/N
            z=7.5*k+.5*math.sin(x*.65)*k*k
            y=-2.6*math.sin(k*math.pi*.72)+.35*math.sin(x*.75+j*.3)
            verts.append((x,y,z))
    for j in range(M):
        for i in range(N):
            a=j*(N+1)+i;faces.append((a,a+1,a+N+2,a+N+1))
    wave=mesh_obj('water_wall',verts,faces,mat('176783',.25,emit=.09),g)
    for p in wave.data.polygons:p.use_smooth=True
    for i in range(23):
        x=-10+i*.9;z=7.5+.5*math.sin(x*.65)
        sets.ball((x,-2.1+.35*math.sin(x*.75),z),.38,mat('d1eaf0',.4,emit=.55),g)
    return g
def crowd(exclude):
    rng=random.Random(80); people=[]
    for i in range(8):
        name=['ziggy','dex','mimi','grandpa'][i%4]
        if name in exclude:continue
        c=cast.Character(name,((-1 if i%2==0 else 1)*(2.0+.45*(i//2)),1.0+(i//2)*1.25,0),(.35 if i%2==0 else -.35))
        c.expression('happy'); c.root.scale*=rng.uniform(.86,1.0)
        # Wardrobe variations are local to background models; never touch the main cast.
        top=cast.SPECS[name]['top']; new=mat(['385b70','765c91','6e7044','98734b','474b64'][i%5],.85)
        for o in c.body.children_recursive:
            if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith(top):
                o.data.materials[0]=new
        people.append(c)
    return people
def bronze_statue():
    c=cast.Character('niko',(4,5,.60),-.12)
    bronze=mat('b68142',.35,emit=.1)
    for o in c.root.children_recursive:
        if o.type in ('MESH','CURVE') and hasattr(o.data,'materials'):
            o.data.materials.clear();o.data.materials.append(bronze)
    c.shoulders[0].rotation_euler.x=-1.4;c.elbows[0].rotation_euler.x=-.55
    strand([(3.6,5,3.3),(3.6,5,1.7)],.035,bronze,None)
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
    stage.wall('a9c0c9',23);stage.lights((1,.91,.80),(.65,.8,1),1.15,(.25,.27,.29));return crack,patch
def build(shot,frames,fps,offset=0):
    stage.reset();act=shot['action'];part=shot.get('part',1)
    dam=shot['set']=='dam'
    if dam: crack,repair=dam_set()
    else:bell,rope,cover,clock,h,digits=square()
    names=list(shot['cast']);people={}
    for i,name in enumerate(names):
        loc=((-0.66+i*1.35),0,0); facing=.25 if i==0 else -.4
        if act=='bell_mishap':loc=(-3.05,1.65,0)
        elif act in ('cancel_wish','counter_wish'):loc=(-.5+i*1.12,2.20,0);facing=math.pi
        elif dam:loc=(-.7+i*1.4,2.5,0);facing=math.pi
        elif act=='hero_payoff':loc=(2.3,2,0);facing=-.20
        c=cast.Character(name,loc,facing);c.expression(shot['cast'][name]);people[name]=c
    lead=people[names[0]];extras=[] if dam else crowd(names)
    wave=make_wave() if act in WAVE else None
    statue=bronze_statue() if act in ('restore_reveal','hero_payoff') else None
    if statue and act=='hero_payoff':cover.hide_render=True
    wish=paper((0,3.25,1.5)) if not dam and act not in ('bell_mishap','hero_payoff') else None
    pen=pencil() if act in ('wish_demo','preview_disaster','counter_wish') else None
    umb=[umbrella((-1.6,.4,.14),True),umbrella((-.25,.45,.14),False,'548a9c')] if act=='wish_demo' else []
    cracks=[]
    if act in WAVE and not dam:
        for i in range(3): cracks.append(strand([(i-1,-2,.03),(i-.8,-.75,.035),(i-1.35,.4,.032),(i-.6,1.5,.03)],.045,mat('232b35'),None))
    fireworks=[]
    if act=='hero_payoff':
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
    elif act=='wish_demo':pos,tgt,lens=(-1.25,-5.8,2.45),(-.35,.0,1.55),47
    elif act=='bell_mishap':pos,tgt,lens=(-5.6,-5.9,3.0),(-3.3,2.5,2.1),46
    elif act=='dam_repair':pos,tgt,lens=(2,-7,4.7),(0,4,2.7),40
    elif act in ('cliffhanger','recap_wave'):pos,tgt,lens=(.9,-5.9,1.1),(0,3.5,4.25),36
    elif act=='cancel_wish':pos,tgt,lens=(3,-6.8,2.6),(0,2.9,2.65),40
    elif act=='counter_wish':pos,tgt,lens=(3.6,-3.8,2.45),(0,2.85,1.9),46
    elif act in ('restore_reveal','hero_payoff'):pos,tgt,lens=(2.3,-3.9,3.0),(3.4,4.1,2.05),48
    else:pos,tgt,lens=(1.5,-8.5,4.2),(0,3.1,3.1),38
    cam=stage.camera(pos,tgt,lens);sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=frames;sc.render.fps=fps
    duration=frames/fps
    for f in range(1,frames+1):
        t=(f-1)/fps;u=(f-1)/max(1,frames-1)
        if not dam:
            h.rotation_euler.y=-.25-2.4*u;acting.key(h,f,'rotation_euler')
            value='23:59'
            if act in WAVE:value='00:10' if u<.55 else ('00:01' if act=='counter_wish' and u<.9 else '00:05')
            if act=='counter_wish' and u>.9:value='00:00'
            if act=='hero_payoff':value='2027'
            for v,o in digits:o.hide_render=v!=value;acting.key(o,f,'hide_render')
        for i,c in enumerate(extras):
            c.head.rotation_euler.z=.14*math.sin(t+i);c.head.rotation_euler.x=.06*math.sin(2*t+i)
            acting.key(c.head,f,'rotation_euler')
            if act in WAVE:
                c.root.scale.z=c.root.scale.x*(1-.55*acting.ramp(u,.4,.9)) if act!='restore_reveal' else c.root.scale.x
                acting.key(c.root,f,'scale')
        if wave:
            wave.location.y=13-6*acting.ease(u)
            if act=='restore_reveal':wave.scale.z=1-acting.ramp(u,0,.45);wave.location.y=7+9*u
            if act=='alternate_flood':wave.location.y=6;wave.scale.z=.6
            acting.key(wave,f,'location','scale')
        for i,cr in enumerate(cracks):
            cr.hide_render=u<.3 or (act=='restore_reveal' and u>.35);acting.key(cr,f,'hide_render')
        for socket in fades:socket.default_value=.80*acting.ramp(u,.4,.95) if act!='recap_wave' else .6;socket.keyframe_insert('default_value',frame=f)
        for c in people.values():
            c.expression(shot['cast'][c.name],f)
            for eye in c.eyes:eye.scale.z=.1 if (t+.2)%2.8<.085 else 1;acting.key(eye,f,'scale')
        if act=='bell_mishap':
            lead.body.rotation_euler.y=.95*acting.pulse(u,.1,.3,.65,.92)
            lead.body.location.z=-.5*acting.pulse(u,.1,.3,.65,.92)
            acting.key(lead.body,f,'rotation_euler','location')
            acting.arm(lead,1,(-3.3,2.76,1.2));acting.key(lead.shoulders[1],f,'rotation_quaternion');acting.key(lead.elbows[1],f,'rotation_quaternion')
            bell.rotation_euler.y=.3*math.sin(t*7)*acting.ramp(u,.25,.38);acting.key(bell,f,'rotation_euler')
            for c in extras:
                c.expression('happy',f)
        if act in ('cancel_wish','counter_wish'):
            if act=='cancel_wish':
                # World-space sprint to the clock. Character faces north.
                lead.root.rotation_euler.z=math.pi
                lead.root.location.y=-1.5+(3.75*acting.ramp(u,0,.47));acting.key(lead.root,f,'location')
                if u<.47:
                    for i in range(2):
                        lead.hips[i].rotation_euler.x=.5*math.sin(t*10+i*math.pi)
                        lead.knees[i].rotation_euler.x=.30*max(0,math.sin(t*10+i*math.pi))
                        acting.key(lead.hips[i],f,'rotation_euler');acting.key(lead.knees[i],f,'rotation_euler')
                else:
                    for i in range(2):lead.hips[i].rotation_euler.x=0;lead.knees[i].rotation_euler.x=0;acting.key(lead.hips[i],f,'rotation_euler');acting.key(lead.knees[i],f,'rotation_euler')
            reach=Vector((0,3.28,1.48+.07*math.sin(t*8)))
            acting.arm(lead,1,reach);acting.key(lead.shoulders[1],f,'rotation_quaternion');acting.key(lead.elbows[1],f,'rotation_quaternion')
            if act=='counter_wish' and 'mimi' in people:
                girl=people['mimi']; acting.arm(girl,0,(.15,3.28,1.48));acting.key(girl.shoulders[0],f,'rotation_quaternion');acting.key(girl.elbows[0],f,'rotation_quaternion')
                bpy.context.view_layer.update()
                if wish:wish.location=acting.hand(lead,1).lerp(acting.hand(girl,0),acting.ramp(u,.25,.62));wish.location.y+=.12*acting.ramp(u,.75,.98);acting.key(wish,f,'location')
        elif act in ('wish_demo','preview_disaster'):
            acting.arm(lead,1,lead.root.location+Vector((.25,-.55,1.44)));acting.key(lead.shoulders[1],f,'rotation_quaternion');acting.key(lead.elbows[1],f,'rotation_quaternion')
            bpy.context.view_layer.update()
            if wish:wish.location=acting.hand(lead,1)+Vector((0,-.04,.08));acting.key(wish,f,'location')
            if pen:pen.location=wish.location+Vector((.06,-.03,.07*math.sin(t*8)));acting.key(pen,f,'location')
            for obj in umb:obj.scale=(1-acting.ramp(u,.50,.90),)*3;acting.key(obj,f,'scale')
        elif act=='dam_repair':
            for i,c in enumerate(people.values()):
                c.root.location.y=1.4+1.4*acting.ramp(u,0,.3);acting.key(c.root,f,'location')
                acting.arm(c,1,(i*.5,3.95,1.8+.35*math.sin(t*4)));acting.key(c.shoulders[1],f,'rotation_quaternion');acting.key(c.elbows[1],f,'rotation_quaternion')
            repair.scale.z=acting.ramp(u,.4,.85);crack.hide_render=u>.88;acting.key(repair,f,'scale');acting.key(crack,f,'hide_render')
        for i,g in enumerate(fireworks):
            q=(u*2.2+i*.16)%1;g.scale=(max(.03,q*1.4),)*3
            g.hide_render=q<.07 or q>.9;acting.key(g,f,'scale','hide_render')
        if statue and act=='restore_reveal':
            cover.location.x=4+2.8*acting.ramp(u,.38,.78);cover.location.z=1.63-.8*acting.ramp(u,.60,.95);cover.hide_render=u>.96;acting.key(cover,f,'location','hide_render')
        if act=='hero_payoff':
            # The statue is already revealed; fireworks are still a separate VFX task.
            lead.head.rotation_euler.z=.22*acting.ease(u);acting.key(lead.head,f,'rotation_euler')
        cp=Vector(pos).lerp(Vector(tgt),.08*acting.ease(u));cam.location=cp;cam.rotation_euler=(Vector(tgt)-cp).to_track_quat('-Z','Y').to_euler();acting.key(cam,f,'location','rotation_euler')
    return sc
