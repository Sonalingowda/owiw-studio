import bpy, math, random, os
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
random.seed(73)
OUT=Path(os.environ.get("OWIW_OUT","/workspace/scratch/dca5751e041e/rig-test"))
OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.materials):bpy.data.materials.remove(d)
scene=bpy.context.scene
def rgba(h):
 h=h.lstrip('#');r=[int(h[i:i+2],16)/255 for i in [0,2,4]]
 return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in r)+(1,)
mats={}
def mat(name,h):
 if name in mats:return mats[name]
 m=bpy.data.materials.new(name);m.diffuse_color=rgba(h);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=rgba(h);p.inputs['Roughness'].default_value=.73
 mats[name]=m;return m
def parent(obj,p):
 if p:obj.parent=p
 return obj
def empty(name,loc=(0,0,0),p=None):
 ob=bpy.data.objects.new(name,None);scene.collection.objects.link(ob);ob.location=loc;parent(ob,p);return ob
def box(name,loc,dim,m,p=None,b=.04,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.location=loc;parent(o,p)
 if rot:o.rotation_euler=rot
 if b:
  mod=o.modifiers.new('Rounded molded edge','BEVEL');mod.width=b;mod.segments=3;mod.limit_method='ANGLE'
  mod=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');mod.keep_sharp=True
 o.data.materials.append(m);return o
def uv(name,loc,scale,m,p=None,rot=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10);o=bpy.context.object;o.name=name;o.location=loc;o.scale=scale;parent(o,p)
 if rot:o.rotation_euler=rot
 for poly in o.data.polygons:poly.use_smooth=True
 o.data.materials.append(m);return o
def tube(name,pts,r,m,p=None,res=4):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=res;cu.bevel_depth=r;cu.bevel_resolution=3
 sp=cu.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for b,v in zip(sp.bezier_points,pts):b.co=v;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,cu);scene.collection.objects.link(o);parent(o,p);o.data.materials.append(m);return o
def model(name,loc,skin='#e7b58a',hair='#473025',shirt='#355d5e',pants='#333638',style='vest',glasses=False,grand=False):
 root=empty(name+' · ROOT MOTION',loc); torso=empty(name+' · torso',(0,0,0),root)
 sk=mat(name+' skin',skin);ha=mat(name+' hair',hair);ha2=mat(name+' hair highlights','#6a4b38' if not grand else '#c7c3bc')
 outer=mat(name+' outfit',shirt);tr=mat(name+' trousers',pants);cream=mat('warm ivory','#e8dfcd');dark=mat('soft black','#25201e');shoe=mat(name+' boots','#3b3030' if grand else '#26292b')
 lip=mat(name+' mouth','#644232');detail=mat(name+' seams','#283e40' if style=='vest' else '#60493d')
 # Shape proportions match the approved square-headed collectible character direction.
 box(name+' pelvis',(0,0,1.12),(.62,.43,.23),tr,torso,.055)
 box(name+' knitted torso',(0,0,1.67),(.76,.47,.85),outer,torso,.09)
 # hem and neckline, buttons, ribbing and cable-knit raised relief
 box(name+' ribbed hem',(0,-.005,1.27),(.75,.49,.13),outer,torso,.035)
 for ix in range(10):
  x=-.31+ix*.069;box(name+' knit hem line',(x,-.255,1.27),(.016,.014,.09),detail,torso,.006)
 if style in ('vest','cardigan'):
  box(name+' shirt opening',(0,-.246,1.91),(.30,.025,.39),cream,torso,.025)
  for si in [-1,1]:
   box(name+' collar',(si*.112,-.274,2.03),(.23,.039,.14),cream,torso,.02,(0,si*.27,0))
   tube(name+' neckline',[(si*.27,-.272,2.01),(si*.16,-.28,1.84),(0,-.28,1.62)],.025,outer,torso)
  for col in [-.27,-.18,.18,.27]:
   for dir in [-1,1]:
    pts=[(col+sin(k*pi)*.015+dir*.012,-.248,1.37+k*.08) for k in range(8)]
    tube(name+' cable knit',pts,.009,detail,torso,3)
  if style=='cardigan':
   box(name+' button placket',(0,-.257,1.62),(.085,.04,.56),outer,torso,.015)
   for z in [1.4,1.57,1.74]:uv(name+' button',(0,-.287,z),(.033,.018,.033),mat('wood button','#a58b6b'),torso)
 else:
  for x in [-.11,.11]:tube(name+' hoodie cords',[(x,-.26,1.99),(x,-.28,1.76),(x*.7,-.29,1.68)],.014,cream,torso)
  box(name+' kangaroo pocket',(0,-.26,1.47),(.48,.06,.22),outer,torso,.04)
 box(name+' neck',(0,0,2.16),(.28,.26,.19),sk,torso,.05)
 head=empty(name+' · head tilt',(0,0,2.22),torso)
 box(name+' beveled square head',(0,0,.38),(.78,.66,.73),sk,head,.115)
 for si in [-1,1]:
  uv(name+' ear',(si*.39,0,.37),(.075,.10,.12),sk,head)
  uv(name+' cheek',(si*.23,-.322,.28),(.085,.024,.041),mat(name+' cheek', '#d69d7d' if skin=='#e7b58a' else skin),head)
 # eyes and brows are independent expression controls; no speaking mouth
 eyes=[];brows=[]
 for si in [-1,1]:
  x=si*.155
  e=box(name+' eye',(x,-.333,.405),(.064,.021,.085),dark,head,.018);eyes.append(e)
  brow=box(name+' eyebrow',(x,-.337,.537),(.17,.028,.039),ha,head,.013);brows.append(brow)
  if glasses:
   gm=mat('amber glasses','#b48339')
   pts=[(x-.13,-.365,.52),(x+.13,-.365,.52),(x+.13,-.365,.29),(x-.13,-.365,.29),(x-.13,-.365,.52)]
   tube(name+' rounded eyeglass frame',pts,.014,gm,head,3)
 if glasses:tube(name+' bridge',[(-.035,-.371,.418),(0,-.38,.43),(.035,-.371,.418)],.013,mat('amber glasses','#b48339'),head)
 uv(name+' understated nose',(0,-.348,.33),(.057,.054,.058),sk,head)
 # Mouth states: changing expressions, not lip sync.
 mouth={}
 for key,pts in {
  'smile':[(-.105,-.34,.245),(0,-.35,.211),(.105,-.34,.245)],
  'flat':[(-.091,-.34,.226),(0,-.348,.225),(.091,-.34,.226)],
  'worry':[(-.10,-.34,.200),(0,-.35,.242),(.10,-.34,.200)],
 }.items():
  mouth[key]=tube(name+' mouth '+key,pts,.014,lip,head)
 mouth['surprise']=uv(name+' mouth surprise',(0,-.345,.223),(.045,.018,.055),lip,head)
 # Sculpted hair cap and layered locks. Swept irregular strands, not rectangular hair.
 uv(name+' sculpted hair cap',(0,.025,.68),(.425,.353,.215),ha,head)
 box(name+' hair back',(0,.22,.50),(.72,.23,.48),ha,head,.10)
 for i in range(7):
  x=-.32+i*.102;z=.71+.075*sin(i*pi/6);rot=(.12,(-.35+i*.09),-.35)
  uv(name+' swept hair lock '+str(i),(x,-.225,z),(.17,.177,.13),ha,head,rot)
  tube(name+' hair sculpt groove '+str(i),[(x-.10,-.337,z+.03),(x-.02,-.374,z+.073),(x+.11,-.33,z+.048)],.009,ha2,head,3)
 for si in [-1,1]:
  uv(name+' temple hair',(si*.37,.0,.59),(.093,.25,.17),ha,head,(.05,.15*si,0))
 if grand:
  for si in [-1,1]:
   for dz in [0,.041]:
    tube(name+' wrinkle',[(si*.24,-.335,.32+dz),(si*.29,-.331,.30+dz)],.008,mat('wrinkle','#a47357'),head)
 # Physical pivots for shoulders, elbows, hips and knees.
 arms=[];legs=[]
 for si in [-1,1]:
  ar=empty(name+' shoulder '+str(si),(si*.45,0,1.95),torso)
  sleeve=cream if style=='vest' else outer
  box(name+' upper sleeve',(0,0,-.22),(.27,.33,.47),sleeve,ar,.069)
  el=empty(name+' elbow '+str(si),(0,0,-.43),ar)
  box(name+' lower sleeve',(0,0,-.20),(.235,.29,.42),sleeve,el,.056)
  box(name+' cuff',(0,0,-.38),(.245,.30,.09),sleeve,el,.023)
  box(name+' mitten hand',(0,-.01,-.49),(.23,.23,.21),sk,el,.057)
  uv(name+' thumb',(si*-.105,-.06,-.47),(.059,.077,.071),sk,el)
  arms.append((ar,el))
  leg=empty(name+' hip '+str(si),(si*.18,0,1.13),torso)
  box(name+' trouser upper',(0,0,-.25),(.32,.39,.55),tr,leg,.065)
  knee=empty(name+' knee '+str(si),(0,0,-.51),leg)
  box(name+' trouser lower',(0,0,-.215),(.31,.36,.48),tr,knee,.050)
  box(name+' trouser cuff',(0,0,-.42),(.32,.37,.09),tr,knee,.02)
  box(name+' shoe',(0,-.085,-.49),(.37,.56,.21),shoe,knee,.07)
  box(name+' shoe sole',(0,-.095,-.59),(.39,.58,.063),mat('sole','#514b43' if grand else '#414344'),knee,.025)
  tube(name+' trouser seam',[(si*.16,-.09,-.02),(si*.17,-.09,-.20),(si*.16,-.09,-.44)],.009,detail,leg)
  legs.append((leg,knee))
 return dict(root=root,torso=torso,head=head,arms=arms,legs=legs,eyes=eyes,brows=brows,mouth=mouth)
def key(obj,frame,prop,val):
 setattr(obj,prop,val);obj.keyframe_insert(data_path=prop,frame=frame)
def pose(c,frame,mood='flat',head=(0,0,0),arm=None,leg=None):
 key(c['head'],frame,'rotation_euler',head)
 for i,b in enumerate(c['brows']):
  si=-1 if i==0 else 1; x=si*.155
  y=.537+(0.055 if mood=='surprise' else .035 if mood=='worry' else 0)
  key(b,frame,'location',(x,-.337,y));key(b,frame,'rotation_euler',(0,si*(-.30 if mood=='worry' else .09 if mood=='smile' else 0),0))
 for i,e in enumerate(c['eyes']):key(e,frame,'scale',(1,1,.65 if mood=='smile' else 1.25 if mood=='surprise' else 1))
 for n,o in c['mouth'].items():key(o,frame,'hide_render',n!=mood)
 if arm:
  for (a,e),(ax,az,ex) in zip(c['arms'],arm):key(a,frame,'rotation_euler',(ax,0,az));key(e,frame,'rotation_euler',(ex,0,0))
 if leg:
  for (a,e),(ax,ex) in zip(c['legs'],leg):key(a,frame,'rotation_euler',(ax,0,0));key(e,frame,'rotation_euler',(ex,0,0))
def lin(obj):
 if obj.animation_data and obj.animation_data.action:
  for fc in obj.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
def camera(name,loc,target,lens=49):
 data=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,data);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();data.lens=lens;return o
def cam_key(c,f,loc,target):
 key(c,f,'location',loc);key(c,f,'rotation_euler',(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler())
def label(name,text,loc,size,material,rot=(pi/2,0,0)):
 cu=bpy.data.curves.new(name,'FONT');cu.body=text;cu.align_x='CENTER';cu.size=size;cu.extrude=.006;obj=bpy.data.objects.new(name,cu);scene.collection.objects.link(obj);obj.location=loc;obj.rotation_euler=rot;obj.data.materials.append(material);return obj
# HOME SET: actual family room, a door, framed art, sofa, plant, window, carpet
floor=mat('wood floor','#b89b7d');wall=mat('home wall','#d5c8ad');walldark=mat('walnut','#76563e');green=mat('sage couch','#657e70');rug=mat('dusty red rug','#9d5f54');trim=mat('warm trim','#e5d6b8')
box('Home floor',(0,0,-.06),(10,10,.12),floor,b=.0)
for i in range(-10,11):box('floor plank joint',(i*.45,0,.003),(.012,10,.008),walldark,b=0)
box('home back wall',(0,3,1.8),(10,.20,3.6),wall,b=.02)
box('home side wall',(-4,0,1.8),(.20,6,3.6),wall,b=.02)
box('baseboard',(0,2.86,.13),(10,.12,.25),trim,b=.02)
box('rug',(0,-.0,.024),(4.6,3.0,.035),rug,b=.05)
box('sofa base',(0,2.12,.45),(3.4,.95,.66),green,b=.13)
box('sofa seat',(0,1.98,.87),(3.13,.84,.24),green,b=.12)
box('sofa back',(0,2.52,1.25),(3.27,.33,.90),green,b=.13)
for x in [-1.62,1.62]:box('sofa arm',(x,2.09,1.08),(.29,.90,.60),green,b=.09)
box('window dark',(-2.5,2.86,2.25),(1.92,.09,1.31),mat('blue evening window','#7a9bb6'),b=.04)
for x in [-3.48,-2.5,-1.52]:box('window muntin',(x,2.78,2.25),(.07,.1,1.42),trim,b=.01)
for z in [1.55,2.25,2.95]:box('window muntin',(-2.5,2.78,z),(2.0,.1,.07),trim,b=.01)
box('front door',(3.1,2.86,1.25),(1.17,.10,2.50),walldark,b=.03)
uv('brass knob',(2.68,2.78,1.20),(.055,.05,.055),mat('brass','#c29a52'))
box('side table',(-2.2,1.8,.63),(.7,.65,.1),walldark,b=.035)
for x in [-2.45,-1.95]:
 for y in [1.56,2.04]:box('table legs',(x,y,.31),(.065,.065,.62),walldark,b=.01)
box('plant pot',(-2.2,1.8,.81),(.32,.32,.27),mat('pot','#b66b51'),b=.055)
for j in range(8):uv('plant leaf',(-2.2+.12*sin(j),1.8+.11*cos(j),1.03+(j%2)*.1),(.105,.07,.24),mat('leaf','#55784a'),rot=(.5*sin(j),.35*cos(j),j))
# Two consistent models.
dex=model('Dex',(-1.0,-.2,.05),glasses=True)
gp=model('Grandpa',(1.0,-.2,.05),skin='#e7b58a',hair='#a19b92',shirt='#806149',pants='#4a443f',style='cardigan',grand=True)
# Street set outside the family room. Real paths and residents share the same character builder.
street_y=16
box('street asphalt',(3,street_y,-.09),(22,5,.15),mat('road','#4e5760'),b=.01)
box('pedestrian pavement',(3,street_y-3,-.02),(22,1.8,.12),mat('pavement','#b7b2a8'),b=.02)
box('grass strip',(3,street_y+3.8,-.08),(22,2.6,.12),mat('lawn','#728f62'),b=.01)
for j in range(7):
 x=-7+j*3.45; h=2.7+(j%3)*.36; color=['#b9b3a4','#bf8b74','#9bb4b0','#b3a1bd'][j%4]
 box('town house',(x,street_y+4,h/2),(2.9,2.3,h),mat('house '+str(j),color),b=.055)
 box('roof',(x,street_y+4,h+.18),(3.1,2.5,.38),mat('roof','#657078'),b=.06)
 box('door',(x,street_y+2.83,.71),(.62,.08,1.42),walldark,b=.03)
 for q in [-1,1]:
  box('window',(x+q*.9,street_y+2.81,1.78),(.63,.05,.65),mat('windowlight','#e9c891'),b=.04)
  box('window cross',(x+q*.9,street_y+2.77,1.78),(.055,.06,.68),trim,b=.008)
 # Lamp and greenery between houses.
 if j%2==0:
  box('lamp post',(x+1.55,street_y+2.2,1.35),(.08,.08,2.7),mat('metal','#465259'),b=.018)
  box('lamp head',(x+1.55,street_y+2.2,2.75),(.32,.32,.25),mat('lamp','#eec77d'),b=.04)
# Shop facade at journey end.
box('memory shop facade',(10,street_y+1.95,1.65),(3.4,1.5,3.3),mat('shop exterior','#594052'),b=.08)
box('shop doorway',(10,street_y+1.15,1.15),(1.3,.12,2.3),mat('entrance','#32293f'),b=.03)
box('shop sign',(10,street_y+1.10,2.74),(3.1,.14,.54),mat('shop sign','#71544a'),b=.05)
label('shop lettering','MEMORY SHOP',(10,street_y+1.01,2.62),.23,trim)
# Every resident is a full-sized character with the same silhouette and detailing.
for j,(x,y) in enumerate([(-4,15.6),(-1,17.3),(2,15.5),(4.1,17.3),(6.3,15.6),(8.6,17.2),(10.8,14.1)]):
 palette=[('#c39168','#49342c','#a66c41','#4d4f57'),('#ae7655','#3e2d2c','#607889','#454c55'),('#efc39f','#63442c','#73516c','#363a3a'),('#d69e79','#51402c','#537c67','#74716a')]
 sk,ha,sh,pa=palette[j%4];r=model('Resident %02d'%j,(x,y,.04),sk,ha,sh,pa,style='hoodie' if j%2 else 'cardigan')
 r['root'].rotation_euler.z=(-1)**j*.65
 pose(r,1,'flat',arm=[(0,0,0),(0,0,0)])
 # natural head turns to passing protagonist, not bouncing in place.
 pose(r,143,'flat',head=(0,0,.18))
 pose(r,211,'smile',head=(0,0,-.18))
# Keyframes (16 fps, 15s) — physical action precedes reaction; animated MOUTH STATES are expressions, not lip sync.
FPS=16
F=lambda t:1+round(t*FPS)
rest=[(0,0,0),(0,0,0)]
for c in [dex,gp]:
 pose(c,F(0),'smile' if c==dex else 'flat',arm=rest,leg=[(0,0),(0,0)])
key(dex['root'],F(0),'rotation_euler',(0,0,1.05));key(gp['root'],F(0),'rotation_euler',(0,0,-.88))
pose(dex,F(.8),'smile',head=(.06,0,-.06),arm=rest)
# Right shoulder extends towards Grandpa, with a bent elbow.
pose(dex,F(2.4),'smile',head=(-.04,0,.05),arm=[(0,0,0),(-1.05,-.08,-.45)])
pose(dex,F(4.6),'smile',head=(.02,0,-.04),arm=[(0,0,0),(-1.05,-.08,-.45)])
pose(gp,F(3.3),'flat',head=(.12,-.04,0),arm=rest)
pose(gp,F(5.5),'worry',head=(.12,-.14,.04),arm=rest)
pose(gp,F(6.9),'surprise',head=(-.07,.11,-.07),arm=[(-.33,.12,-.25),(0,0,0)])
pose(dex,F(5.4),'flat',head=(0,.09,-.08),arm=[(0,0,0),(-.9,0,-.20)])
pose(dex,F(7.6),'worry',head=(.14,-.05,.04),arm=rest)
pose(dex,F(8.8),'surprise',head=(-.04,0,0),arm=rest)
# actual journey root displacement from x=-5.5 to x=9.5, visible across houses. Cut from room at 9 sec.
key(dex['root'],F(8.95),'location',(-1,-.2,.05))
key(dex['root'],F(9),'location',(-5.5,street_y-.3,.05))
key(dex['root'],F(9),'rotation_euler',(0,0,pi/2))
key(dex['root'],F(14.65),'location',(9.5,street_y-.25,.05))
key(dex['root'],F(14.65),'rotation_euler',(0,0,pi/2))
key(dex['root'],F(15),'location',(9.75,street_y+.3,.05))
# running stance/stride: alternating limbs and knee flex; full root translation and footfalls.
for i in range(38):
 t=9+i*.15
 if t>14.65:break
 a=sin(i*pi/2);b=cos(i*pi/2)
 pose(dex,F(t),'worry',head=(-.08,0,0),arm=[(-.62*a,0,-.75),(.62*a,0,-.75)],leg=[(.60*a,max(0,-a)*.75),(-.60*a,max(0,a)*.75)])
 key(dex['torso'],F(t),'location',(0,0,.035+.06*abs(b)))
pose(dex,F(15),'worry',arm=rest,leg=[(0,0),(0,0)])
lin(dex['root'])
# Three motivated cameras, only cut if new story information appears.
c1=camera('Handshake · medium two-shot',(.05,-5.7,2.15),(0,-.15,1.75),43)
c2=camera('Grandpa reaction · closeup',(2.7,-3.8,2.75),(1,-.18,2.52),63)
c3=camera('Dex realization · closeup',(-2.4,-3.2,2.55),(-1,-.18,2.52),62)
c4=camera('Run · establishing',(-2,10.1,3.35),(-1,15.7,1.5),42)
c5=camera('Run · lateral tracking',(2.0,11.1,2.65),(1.0,15.7,1.45),38)
cam_key(c5,F(11),(1.0,10.0,2.65),(-.1,15.7,1.6));cam_key(c5,F(14.85),(10.4,11.4,2.6),(9.4,15.8,1.55));lin(c5)
for t,cam in [(0,c1),(4.8,c2),(7.8,c3),(9,c4),(11,c5)]:
 marker=scene.timeline_markers.new(cam.name,frame=F(t));marker.camera=cam
scene.camera=c1
# clean studio style. Workbench as hardware-independent preview, with real smooth bevel normals.
scene.render.engine='BLENDER_WORKBENCH'
shade=scene.display.shading;shade.light='STUDIO';shade.studiolight_rotate_z=.5;shade.color_type='MATERIAL';shade.show_shadows=True;shade.show_cavity=True;shade.cavity_type='BOTH';shade.curvature_ridge_factor=1.18;shade.curvature_valley_factor=.78;shade.show_specular_highlight=True;shade.background_type='WORLD';scene.world.color=(.12,.14,.18)
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.render.resolution_x=480;scene.render.resolution_y=854;scene.render.resolution_percentage=100;scene.render.fps=FPS
scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB';scene.frame_start=1;scene.frame_end=15*FPS
scene.frame_set(F(3.2));scene.render.filepath=str(OUT/'handshake-keyframe.png');bpy.ops.render.render(write_still=True)
scene.frame_set(F(6.2));scene.render.filepath=str(OUT/'grandpa-reaction.png');bpy.ops.render.render(write_still=True)
scene.frame_set(F(12.4));scene.render.filepath=str(OUT/'running-keyframe.png');bpy.ops.render.render(write_still=True)
scene.frame_set(1);scene.render.filepath=str(OUT/'frames'/'frame_');(OUT/'frames').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'OWIW_Character_Acting_Prototype.blend'))
print('KEYFRAMES AND BLEND READY',flush=True)
# Render actual frame sequence.
if os.environ.get('OWIW_STILLS_ONLY')!='1':bpy.ops.render.render(animation=True)
