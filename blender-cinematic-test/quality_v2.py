"""Quality retest of the real animated memory-shop shot. Does not modify the locked cast reference."""
import bpy, os, math
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
p=Path(__file__).resolve().parent
scene=bpy.context.scene
s=scene
# Reuse the same geometry helpers, without executing the scene reset.
source=(p/'render.py').read_text()
exec(source[source.index('def rgba('):source.index('skin=mat(')])
# Replace the monster-shaped placeholder in this particular scene with a human customer.
vill=bpy.data.objects['mysterious customer']
for ob in list(vill.children):
 if ob.name.startswith(('hood outer','shadow face','tiny distant eye')):
  bpy.data.objects.remove(ob,do_unlink=True)
skin=mat('customer warm skin','#cba784',.85)
hair=mat('customer swept dark brown hair','#4e3b31',.8)
shirt=mat('customer dark teal knit vest','#315852',.8)
blouse=mat('customer warm cream shirt','#c7bca7',.85)
trousers=mat('customer dark trousers','#3a3936',.8)
ink=mat('customer muted facial features','#302922',.85)
spec=mat('customer gold eyewear','#8f713d',.55)
for ob in vill.children:
 if ob.name.startswith('black long coat'):
  ob.data.materials.clear();ob.data.materials.append(shirt)
  ob.dimensions=(.65,.46,.87);ob.location.z=1.56
 if ob.name.startswith('coat flap'):ob.hide_render=True
box('customer trousers',(0,0,.88),(.60,.43,.55),trousers,vill,.05)
box('customer collar',(0,-.20,1.91),(.29,.09,.22),blouse,vill,.04)
for ob in vill.children_recursive:
 if ob.name.startswith(('coat upper sleeve','coat forearm')):
  ob.data.materials.clear();ob.data.materials.append(blouse)
 elif ob.name.startswith(('gloved hand','glove finger')):
  ob.data.materials.clear();ob.data.materials.append(skin)
head=empty('customer head',(0,0,2.20),vill)
box('customer head shape',(0,0,.24),(.65,.55,.59),skin,head,.095)
for k in (-1,1):
 uv('customer ear',(k*.32,0,.24),(.056,.08,.095),skin,head)
 box('customer eye',(k*.13,-.28,.28),(.043,.013,.061),ink,head,.012)
 box('customer brow',(k*.13,-.282,.39),(.135,.014,.032),hair,head,.008)
 # Thin rounded spectacle frames; unobstructed eyes and no glowing features.
 x=k*.13
 tube('customer spectacle rim',[(x-.103,-.303,.20),(x-.103,-.303,.345),(x+.103,-.303,.345),(x+.103,-.303,.20),(x-.103,-.303,.20)],.010,spec,head)
tube('customer spectacle bridge',[(-.027,-.303,.29),(.027,-.303,.29)],.009,spec,head)
tube('customer mouth',[(-.066,-.28,.12),(0,-.284,.12),(.066,-.28,.12)],.009,ink,head)
# Keep the human customer in the vertical composition and allow his arm to approach the jar.
for f,loc in [(100,(1.18,-.02,0)),(144,(.99,-.05,0))]:key(vill,f,'location',loc)
for f,lens in [(103,43),(144,41)]:key(s.camera.data,f,'lens',lens) 
uv('customer hair cap',(0,.03,.51),(.35,.285,.16),hair,head)
for i in range(4):
 x=-.24+i*.12
 tube('customer swept hair',[(x,-.04,.54),(x+.03,-.11,.65),(x+.15,-.19,.55)],.067,hair,head,[.9,1,.35])
# Use deterministic-ish direct lighting: no stochastic glass/transmission, no secondary rays,
# matte shading and sharp point light shadows to avoid noise from large-area soft shadows.
s.render.engine='CYCLES';s.cycles.use_denoising=False;s.cycles.samples=int(os.getenv('SAMPLES','12'))
s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=0;s.cycles.transmission_bounces=0;s.cycles.transparent_max_bounces=8
s.cycles.use_light_tree=False;s.cycles.use_adaptive_sampling=False;s.camera.data.dof.use_dof=False
for m in bpy.data.materials:
 if not m.use_nodes:continue
 n=m.node_tree.nodes; pr=n.get('Principled BSDF')
 if not pr:continue
 if pr.inputs['Emission Strength'].default_value==0 and m.name!='old glass':
  pr.inputs['Emission Color'].default_value=pr.inputs['Base Color'].default_value
  pr.inputs['Emission Strength'].default_value=.25
  pr.inputs['Specular IOR Level'].default_value=0
  pr.inputs['Roughness'].default_value=.9
  # Cloth detail retained in the mesh seams, avoiding pixel-sized texture noise.
  for link in list(pr.inputs['Normal'].links):m.node_tree.links.remove(link)
# Glass rendered as transparent with discrete stylized highlights, not stochastic refraction.
g=bpy.data.materials['old glass'];n=g.node_tree.nodes;n.clear()
out=n.new('ShaderNodeOutputMaterial');tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.86,.97,.95,1)
g.node_tree.links.new(tr.outputs[0],out.inputs[0])
high=mat('glass glint','#8fbab7',.72,emit=.15)
for root in [o for o in s.objects if o.type=='EMPTY' and (o.name.startswith('shelf jar') or o.name=='the shared memory')]:
 glass=next((o for o in root.children if o.name.startswith('glass jar body')),None)
 if not glass:continue
 r=glass.dimensions.x/2; h=glass.dimensions.z
 for sign in (-1,1):
  x=sign*r*.68;y=-r*.73
  tube('glass edge glint',[(x,y,.09*h),(x,y,h*.5),(x,y,h*.90)],max(.004,r*.018),high,root)
for ob in s.objects:
 if ob.type=='LIGHT':
  if ob.data.type=='AREA':
   energy=ob.data.energy;ob.data.type='POINT';ob.data.energy=energy*.85
  ob.data.shadow_soft_size=0
# Avoid stochastic emissive-geometry & environment light picking. One direct key with
# emissive fill is deterministic except for subpixel antialiasing.
for m in bpy.data.materials:
 if hasattr(m.cycles,'emission_sampling'):m.cycles.emission_sampling='NONE'
if hasattr(s.world.cycles,'sampling_method'):s.world.cycles.sampling_method='NONE'
for ob in s.objects:
 if ob.type=='LIGHT':
  if ob.name=='warm hanging lamp':
   ob.location=(-2.4,-3.6,4.3);ob.data.energy=680;ob.data.color=(1,.87,.73)
  else:ob.hide_render=True
# Preserve cinematic colored light without making faces unreadable.
s.view_settings.exposure=.25
s.render.resolution_x=int(os.getenv('W','360'));s.render.resolution_y=int(os.getenv('H','640'));s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.threads_mode='FIXED';s.render.threads=8
s.render.fps=24;s.frame_start=1;s.frame_end=144
s.frame_set(118)
if os.getenv('ANIMATE'):
 (p/'quality_frames').mkdir(exist_ok=True)
 s.render.filepath=str(p/'quality_frames'/'frame_')
 bpy.ops.wm.save_as_mainfile(filepath=str(p/'OWIW_Memory_Shop_Quality.blend'))
 bpy.ops.render.render(animation=True)
else:
 s.render.filepath=str(p/'quality-v2-test.png');bpy.ops.render.render(write_still=True)
