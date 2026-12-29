"""Headless scene and continuity checks. Run from OWIW directory with Blender."""
import pathlib,sys,math,json,bpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
import newyear,stage
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
root=pathlib.Path(__file__).resolve().parents[1]
def load(part,idx):
 return json.loads((root/'stories'/'town_erases_past'/f'part{part}.json').read_text())['shots'][idx]
def build(part,idx):
 return newyear.build(load(part,idx),36,24)
def frame(sc,idx):
 sc.frame_set(idx);bpy.context.view_layer.update()
sc=build(1,3);w=bpy.data.objects['flood_wave'];alarm=bpy.data.objects['clock_red_alarm']
frame(sc,1);start=w.scale.z;assert alarm.hide_render
frame(sc,34);assert w.scale.z>start+.5;assert w.location.y<20
# Actual keyframed wave spray geometry moves, and the countdown exists in the same set.
spray=[o for o in w.children if o.type=='MESH' and o.name!='water_wall']
assert len(spray)>=70
frame(sc,8);p=spray[0].location.copy()
frame(sc,25);assert (p-spray[0].location).length>.005
assert not any(o.name=='statue_velvet_cover' and o.hide_render for o in bpy.data.objects)
assert len([o for o in bpy.data.objects if o.name=='niko'])==1
print('Preview wave growth, spray, alarm and no statue leak PASS',flush=True)
sc=build(1,2);lead=bpy.data.objects['niko'];rope=bpy.data.objects['emergency_rope']
frame(sc,1);y=lead.location.y
frame(sc,17);assert lead.location.y>y+.7;assert abs(rope.rotation_euler.y)>.001
print('Bell spatial traversal and rope movement PASS',flush=True)
sc=build(2,4);cover=bpy.data.objects['statue_velvet_cover'];statue=bpy.data.objects['niko.001']
frame(sc,1);assert not cover.hide_render;assert all(o.hide_render for o in statue.children_recursive)
frame(sc,36);assert cover.hide_render;assert any(not o.hide_render for o in statue.children_recursive if o.type=='MESH')
v=world_to_camera_view(sc,sc.camera,Vector((4,5,2.5)));assert .15<v.x<.85 and .15<v.y<.85
print('Statue reveal visibility and camera projection PASS',flush=True)
sc=build(2,1);worker=bpy.data.objects['dex'];frame(sc,1);y=worker.location.y;frame(sc,35);assert worker.location.y>y+1
print('Dam workers travel PASS',flush=True)
# Test preset-specific weather with actions and the shared camera layout intact.
for env in ('day','snow','storm'):
 shot=dict(load(1,0),environment=env)
 sc=newyear.build(shot,8,24)
 clock=bpy.data.objects['countdown_clock']
 assert tuple(clock.location)==newyear.world_layout.LANDMARKS['clock']
 if env=='snow':
  weather=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('f4f7ff'))
 elif env=='storm':
  weather=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name.startswith('b3d6ee'))
 else:continue
 frame(sc,1);p=weather.location.copy();frame(sc,8);assert (p-weather.location).length>.02
 print(env,'precipitation motion PASS',flush=True)
