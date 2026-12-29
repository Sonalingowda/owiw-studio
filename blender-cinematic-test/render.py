import bpy, math, random, os
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
random.seed(24)
OUT=Path(os.environ.get('OWIW_OUT',str(Path(__file__).resolve().parent)))
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
def rgba(h):
 h=h.strip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
def mat(name,h,rough=.65,metal=0,bump=0,scale=110,emit=0,trans=0):
 m=bpy.data.materials.new(name);m.diffuse_color=rgba(h);m.use_nodes=True
 n=m.node_tree.nodes;p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=rgba(h);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal;p.inputs['Transmission Weight'].default_value=trans
 if emit:p.inputs['Emission Color'].default_value=rgba(h);p.inputs['Emission Strength'].default_value=emit
 if bump:
  noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=2
  bn=n.new('ShaderNodeBump');bn.inputs['Strength'].default_value=bump;bn.inputs['Distance'].default_value=.022
  m.node_tree.links.new(noise.outputs['Fac'],bn.inputs['Height']);m.node_tree.links.new(bn.outputs['Normal'],p.inputs['Normal'])
 return m
def objparent(o,p):
 if p:o.parent=p
 return o
def empty(name,loc=(0,0,0),p=None):
 o=bpy.data.objects.new(name,None);scene.collection.objects.link(o);o.location=loc;return objparent(o,p)
def box(name,loc,d,m,p=None,b=.04,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.dimensions=d;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.location=loc;objparent(o,p)
 if rot:o.rotation_euler=rot
 if b:
  md=o.modifiers.new('soft molded seam','BEVEL');md.width=b;md.segments=4
  md=o.modifiers.new('weight normals','WEIGHTED_NORMAL')
 o.data.materials.append(m);return o
def uv(name,loc,scale,m,p=None,rot=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12);o=bpy.context.object;o.name=name;o.location=loc;o.scale=scale;objparent(o,p)
 if rot:o.rotation_euler=rot
 for f in o.data.polygons:f.use_smooth=True
 o.data.materials.append(m);return o
def cyl(name,loc,r,depth,m,p=None,rot=None):
 bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=r,depth=depth);o=bpy.context.object;o.name=name;o.location=loc;objparent(o,p)
 if rot:o.rotation_euler=rot
 md=o.modifiers.new('round rims','BEVEL');md.width=.025;md.segments=3
 o.modifiers.new('normals','WEIGHTED_NORMAL');o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def tube(name,pts,r,m,p=None,rad=None):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=8;cu.bevel_depth=r;cu.bevel_resolution=4
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for i,(b,v) in enumerate(zip(sp.bezier_points,pts)):
  b.co=v;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
  if rad:b.radius=rad[i]
 o=bpy.data.objects.new(name,cu);scene.collection.objects.link(o);objparent(o,p);o.data.materials.append(m);return o
def key(o,f,data,val):
 setattr(o,data,val);o.keyframe_insert(data_path=data,frame=f)
def anim(o,data,values):
 for f,v in values:key(o,f,data,v)
skin=mat('Niko | warm matte figurine vinyl','#dbad85',.73,bump=.085,scale=150)
hair=mat('Niko | sculpted walnut hair','#4b3329',.48,bump=.12,scale=150)
hairhi=mat('Niko | hair ridges','#624338',.56)
orange=mat('Niko | russet cotton fleece','#ae4c23',.86,bump=.32,scale=180)
orange2=mat('Niko | cuff ribbing','#86391f',.85,bump=.25,scale=160)
stitch=mat('Niko | seam thread','#bd663c',.8)
cream=mat('Niko | cotton cord','#d8b18e',.85,bump=.2)
sand=mat('Niko | beige cargo twill','#ad9c82',.85,bump=.28,scale=170)
sand2=mat('Niko | cargo seams','#847259',.85)
shoe=mat('Niko | charcoal gray sneaker','#5f5a54',.77,bump=.15)
sole=mat('Niko | ivory rubber sole','#bcb5a7',.7)
black=mat('Niko | face ink','#29201a',.76)
wood=mat('shop walnut wood','#492e21',.72,bump=.2,scale=18)
woodlight=mat('worn oiled edge','#60432e',.64,bump=.13,scale=40)
brass=mat('aged brass','#b18349',.36,.78)
wall=mat('shop wall dark olive','#333e39',.87,bump=.2,scale=26)
floor=mat('stone floor','#65594e',.85,bump=.2,scale=50)
glass=mat('old glass','#9ec8bb',.25,trans=.82)
gold=mat('suspended amber memory','#ffb64a',.35,emit=3.2)
cyan=mat('faint teal magic','#79c6cc',.5,emit=1.5)
dark=mat('Null | matte black wool','#242527',.84,bump=.2)
dark2=mat('Null | coat edges','#333337',.75,bump=.1)
glove=mat('Null | dark leather glove','#1e1c1e',.66,bump=.16)
# Niko: same look direction as the user's locked sheet, manually constructed approximation.
root=empty('Niko root',(0,.0,0))
body=empty('Niko torso',(0,0,0),root)
box('cargo waist',(0,0,1.03),(.68,.43,.26),sand,body,.065)
box('orange hoodie body',(0,0,1.55),(.73,.49,.85),orange,body,.122)
box('ribbed hoodie hem',(0,-.004,1.14),(.72,.49,.13),orange2,body,.045)
for i in range(18):
 x=-.32+i*.038
 tube('hem woven rib',[(x,-.251,1.10),(x,-.254,1.19)],.005,stitch,body)
box('kangaroo pocket',(0,-.245,1.38),(.51,.076,.25),orange,body,.04)
for s in (-1,1):tube('pocket opening',[(s*.23,-.292,1.47),(s*.15,-.294,1.38),(s*.11,-.292,1.32)],.009,orange2,body)
uv('folded hood behind neck',(0,.16,1.98),(.425,.31,.28),orange,body)
tube('hood opening',[(-.34,-.01,1.90),(-.23,-.23,1.95),(0,-.27,2.05),(.23,-.23,1.95),(.34,-.01,1.9)],.064,orange,body)
for s in (-1,1):
 tube('drawstring',[(s*.1,-.282,1.97),(s*.13,-.29,1.76),(s*.16,-.283,1.65)],.016,cream,body)
 cyl('drawstring tip',(s*.16,-.283,1.63),.015,.055,brass,body)
box('neck',(0,0,2.12),(.28,.25,.16),skin,body,.052)
head=empty('Niko head control',(0,0,2.14),body)
box('soft square head',(0,0,.35),(.78,.64,.70),skin,head,.115)
for s in (-1,1):uv('ear',(s*.387,.01,.31),(.065,.09,.112),skin,head)
# Small dark eyes, broad eyebrows, minimal mouth. No oversized eyeballs.
eyes=[];brows=[]
for s in (-1,1):
 eyes.append(box('eye',(s*.155,-.323,.355),(.054,.014,.083),black,head,.014))
 brows.append(box('brow',(s*.155,-.327,.487),(.163,.024,.044),hair,head,.014))
mouth=tube('calm mouth',[(-.095,-.326,.20),(0,-.331,.183),(.095,-.326,.20)],.011,black,head)
worry=tube('worried mouth',[(-.079,-.327,.162),(0,-.332,.196),(.079,-.327,.162)],.012,black,head)
worry.hide_render=True
# Clay-sculpted curved layered hair locks, separate large wavy strands with inset ridges.
uv('hair cap',(0,.035,.65),(.426,.355,.22),hair,head)
box('back hair',(0,.233,.46),(.72,.2,.47),hair,head,.105)
for s in (-1,1):
 tube('temple shaped lock',[(s*.33,.14,.65),(s*.39,-.04,.60),(s*.37,-.14,.46)],.095,hair,head,[1,1,.45])
locks=[
 [(-.36,-.075,.68),(-.37,-.19,.80),(-.23,-.24,.82),(-.12,-.29,.67)],
 [(-.24,-.07,.79),(-.21,-.19,.90),(-.04,-.23,.88),(.05,-.31,.72)],
 [(-.02,-.02,.84),(.02,-.18,.94),(.18,-.23,.84),(.24,-.31,.69)],
 [(.18,.03,.82),(.29,-.09,.88),(.39,-.16,.76),(.30,-.28,.63)],
 [(.34,.095,.73),(.42,.02,.69),(.42,-.12,.56)],
 [(-.3,.10,.73),(-.22,.12,.88),(.02,.12,.87),(.16,.05,.77)]]
for i,pts in enumerate(locks):
 tube('sculpted swept lock '+str(i),pts,.113,hair,head,[.7,1,.92,.38] if len(pts)==4 else [.8,1,.35])
 if len(pts)==4:
  tube('fine sculpt line',[(x,y-.074,z+.05) for x,y,z in pts],.012,hairhi,head,[.35,1,.85,.28])
arms=[]
for s in (-1,1):
 arm=empty('shoulder '+str(s),(s*.41,0,1.84),body)
 box('upper sleeve',(0,0,-.22),(.29,.34,.48),orange,arm,.085)
 elbow=empty('elbow '+str(s),(0,0,-.42),arm)
 box('forearm sleeve',(0,0,-.195),(.268,.30,.43),orange,elbow,.075)
 box('rib cuff',(0,0,-.39),(.26,.30,.095),orange2,elbow,.026)
 hand=empty('hand '+str(s),(0,0,-.47),elbow)
 box('rounded palm',(0,0,-.037),(.218,.22,.20),skin,hand,.055)
 uv('thumb',(s*-.105,-.04,-.015),(.056,.067,.077),skin,hand)
 for i in range(3):
  tube('finger crease',[(s*.11,-.086,-.058+i*.025),(s*.11,-.063,-.06+i*.025)],.004,skin,hand)
 arms.append((arm,elbow,hand))
for s in (-1,1):
 hip=empty('hip '+str(s),(s*.18,0,1.03),body)
 box('cargo thigh',(0,0,-.24),(.34,.41,.54),sand,hip,.065)
 box('cargo pocket',(s*.16,-.015,-.25),(.075,.27,.23),sand,hip,.025)
 box('cargo flap',(s*.198,-.012,-.17),(.035,.285,.065),sand2,hip,.01)
 knee=empty('knee '+str(s),(0,0,-.5),hip)
 box('cargo trouser leg',(0,0,-.21),(.32,.38,.47),sand,knee,.051)
 box('turnup',(0,0,-.42),(.33,.39,.09),sand,knee,.018)
 box('shoe',(0,-.073,-.48),(.37,.55,.19),shoe,knee,.07)
 box('sole',(0,-.08,-.57),(.38,.56,.073),sole,knee,.025)
 box('toe cap',(0,-.244,-.46),(.31,.16,.1),sole,knee,.035)
 for j in range(3):tube('laces',[(-.10,-.12-j*.045,-.377),(.10,-.12-j*.045,-.377)],.012,sole,knee)
# Set: timber-lined mysterious memory store. Scale is physically consistent.
box('floor',(0,0,-.12),(10,10,.2),floor,b=.0)
box('back wall',(0,2.8,2.1),(8,.22,4.2),wall,b=.01)
box('right wall',(4,0,2.1),(.2,7,4.2),wall,b=.01)
box('left wall',(-4,0,2.1),(.2,7,4.2),wall,b=.01)
for x in [-3.7,-1.85,0,1.85,3.7]:box('walnut vertical support',(x,2.59,2.25),(.14,.24,4.1),wood,b=.018)
# Shelves and jars: mostly in rear, hero jar on the counter.
def jar(name,x,y,z,r=.20,h=.50,hero=False):
 root=empty(name,(x,y,z))
 cyl('glass jar body',(0,0,h*.49),r,h*.89,glass,root)
 cyl('jar lid',(0,0,h*.96),r*1.05,h*.115,brass,root)
 cyl('jar base rim',(0,0,h*.05),r*1.01,.035,brass,root)
 uv('memory light',(0,0,h*.45),(r*.39,r*.39,h*.19),gold if hero or random.random()<.7 else cyan,root)
 for j in range(3 if hero else 1):
  tube('memory curl',[(r*.52*cos(k*.8+j),r*.52*sin(k*.8+j),h*.13+k*h*.083) for k in range(9)],.008,gold if hero else cyan,root)
 if hero:
  for j in range(8):
   a=j*pi/4
   o=uv('floating sparks',(r*.55*cos(a),r*.55*sin(a),h*(.27+.05*j)),(.016,.016,.016),gold,root)
   anim(o,'location',[(1,o.location.copy()),(72,(r*.55*cos(a+.9),r*.55*sin(a+.9),h*(.32+.048*j))),(144,(r*.5*cos(a+1.8),r*.5*sin(a+1.8),h*(.25+.055*j)))])
 return root
for z in [.57,1.43,2.31,3.19]:
 box('shelf',(0,2.35,z),(7.4,.72,.11),woodlight,b=.024)
 for i in range(10):
  x=-3.24+i*.72+random.uniform(-.045,.045)
  jar('shelf jar',x,2.32,z+.075,.13+random.random()*.045,.36+random.random()*.13)
# foreground countertop just below Niko's waist
box('counter top',(0,-1.12,1.03),(3.45,.92,.155),woodlight,b=.04)
box('counter front',(0,-1.25,.48),(3.34,.68,.94),wood,b=.025)
for i in range(7):
 box('counter panel',(-1.45+i*.48,-1.6,.48),(.40,.055,.73),woodlight,b=.03)
hero=jar('the shared memory',-.40,-.98,1.13,.23,.61,True)
# Paper and normal-sized objects
paper=mat('old receipt','#e3caa4',.92)
box('folded receipt',(.46,-1.04,1.119),(.25,.20,.009),paper,b=.002,rot=(0,0,-.22))
for j in range(5):box('receipt ink line',(.46,-1.04+j*.021-.04,1.125),(.15,.006,.001),black,b=0,rot=(0,0,-.22))
# A foreboding, angular hooded visitor. Only its long gloved arm and hood enter from edge.
vill=empty('mysterious customer',(1.85,.0,0))
box('black long coat',(0,0,1.42),(.61,.46,1.38),dark,vill,.06)
for s in (-1,1):
 box('coat flap',(s*.18,-.25,1.55),(.20,.06,.93),dark2,vill,.026,rot=(0,s*.12,0))
box('hood outer',(0,0,2.43),(.68,.58,.71),dark,vill,.09,rot=(0,0,0))
box('shadow face',(0,-.30,2.43),(.51,.07,.48),black,vill,.073)
for s in (-1,1):uv('tiny distant eye',(s*.078,-.345,2.46),(.018,.012,.02),cyan,vill)
# Shoulder chain extends horizontally along counter.
va=empty('visitor shoulder',(-.36,-.01,1.89),vill)
box('coat upper sleeve',(0,0,-.24),(.27,.30,.51),dark,va,.046)
ve=empty('visitor elbow',(0,0,-.48),va)
box('coat forearm',(0,0,-.23),(.24,.28,.48),dark,ve,.04)
vh=empty('visitor glove',(0,0,-.49),ve)
box('gloved hand',(0,0,-.06),(.22,.22,.23),glove,vh,.044)
for j in range(3):box('glove finger',(-.065+j*.065,-.015,-.17),(.049,.11,.13),glove,vh,.024)
# Lighting: warm overhead key with teal secondary light and amber jar bounce.
def area(name,loc,target,color,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color
 o=bpy.data.objects.new(name,d);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
area('warm hanging lamp',(-2.4,-2.7,4.8),(0,0,1.5),(1,.76,.52),430,3.2)
area('cool mystery rim',(2.4,1,3.8),(0,0,1.9),(.42,.65,1),350,2.1)
area('soft frontal bounce',(0,-4,2.8),(0,0,1.65),(1,.88,.73),100,4)
d=bpy.data.lights.new('hero memory amber','POINT');d.color=(1,.48,.12);d.energy=16;d.shadow_soft_size=.5
o=bpy.data.objects.new('hero memory glow',d);scene.collection.objects.link(o);o.location=(-.40,-.98,1.50)
# Six seconds at 24fps. Physical shoulder/elbow movement with a reaction after visitor reaches.
FPS=24
# initial pose right hand at rest, then reaches toward jar; other arm braces on counter.
ar,el,ha=arms[0];br,be,bh=arms[1]
anim(ar,'rotation_euler',[(1,(.02,0,-.06)),(25,(-.24,0,-.04)),(61,(-1.15,0,0)),(88,(-1.24,0,0)),(111,(-.72,0,-.10)),(144,(-.38,0,-.08))])
anim(el,'rotation_euler',[(1,(0,0,0)),(25,(-.33,0,0)),(61,(-.50,0,0)),(88,(-.30,0,0)),(111,(-.62,0,0)),(144,(-.5,0,0))])
anim(br,'rotation_euler',[(1,(0,0,.04)),(66,(-.50,0,.07)),(102,(-.68,0,.12)),(144,(-.30,0,.06))])
anim(be,'rotation_euler',[(1,(0,0,0)),(66,(-.5,0,0)),(111,(-.35,0,0)),(144,(-.25,0,0))])
anim(head,'rotation_euler',[(1,(.02,0,-.10)),(24,(.10,.04,-.04)),(62,(.21,.03,-.02)),(91,(.16,.02,.03)),(112,(-.04,-.05,.43)),(144,(-.04,-.06,.50))])
anim(body,'rotation_euler',[(1,(0,0,0)),(64,(.075,0,-.025)),(91,(.075,0,0)),(112,(-.06,.02,.02)),(144,(-.045,0,.01))])
# eye blink and widening, eyebrows react only after the hand arrives
for eye in eyes:anim(eye,'scale',[(1,(1,1,1)),(17,(1,1,1)),(19,(1,1,.09)),(21,(1,1,1)),(91,(1,1,1)),(105,(1,1,1.26)),(144,(1,1,1.15))])
for i,b in enumerate(brows):
 x=(-1 if i==0 else 1)*.155
 anim(b,'location',[(1,(x,-.327,.487)),(87,(x,-.327,.487)),(107,(x,-.327,.541)),(144,(x,-.327,.53))])
 anim(b,'rotation_euler',[(1,(0,0,0)),(87,(0,0,0)),(107,(0,(-1 if i==0 else 1)*-.20,0)),(144,(0,(-1 if i==0 else 1)*-.14,0))])
anim(mouth,'hide_render',[(1,False),(94,False),(95,True),(144,True)])
anim(worry,'hide_render',[(1,True),(94,True),(95,False),(144,False)])
# Visitor moves into frame, reaching from right. Rotate shoulder around Y to move arm left, X toward camera.
anim(vill,'location',[(1,(2.25,.05,0)),(65,(2.25,.05,0)),(100,(1.35,-.02,0)),(144,(1.22,-.05,0))])
anim(va,'rotation_euler',[(1,(0,0,0)),(65,(0,0,0)),(104,(-.64,1.04,0)),(144,(-.70,1.07,0))])
anim(ve,'rotation_euler',[(1,(0,0,0)),(65,(0,0,0)),(104,(-.23,.38,0)),(144,(-.23,.41,0))])
# Smooth full 3D camera push, then slight orbit toward the unexpected customer.
camd=bpy.data.cameras.new('cinema camera');cam=bpy.data.objects.new('cinema camera',camd);scene.collection.objects.link(cam)
scene.camera=cam;camd.lens=48
def camkey(f,loc,target,lens):
 key(cam,f,'location',loc);key(cam,f,'rotation_euler',(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler());key(camd,f,'lens',lens)
camkey(1,(.15,-6.8,2.65),(.23,-.18,1.85),47)
camkey(66,(.03,-5.55,2.42),(.1,-.19,1.85),48)
camkey(103,(.17,-5.30,2.46),(.23,-.20,1.86),47)
camkey(144,(.48,-5.05,2.55),(.32,-.20,1.88),46)
camd.dof.use_dof=True;camd.dof.focus_distance=5.3;camd.dof.aperture_fstop=5.6
# Cycles CPU. Native vs fabricated interpolation. Low sample preview with denoise.
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=int(os.environ.get('SAMPLES','8'));scene.cycles.use_denoising=True
scene.cycles.max_bounces=5;scene.cycles.transmission_bounces=3
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.06,.08,.11,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.4
scene.view_settings.view_transform='AgX';scene.render.resolution_x=int(os.environ.get('W','360'));scene.render.resolution_y=int(os.environ.get('H','640'));scene.render.resolution_percentage=100
scene.render.fps=FPS;scene.frame_start=1;scene.frame_end=144;scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.render.threads_mode='FIXED';scene.render.threads=8
scene.frame_set(65);scene.render.filepath=str(OUT/'test-frame.png')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'OWIW_Memory_Shop_Test.blend'))
if not os.environ.get("BUILD_ONLY"):
 bpy.ops.render.render(write_still=True)
