"""Blender integration assertions for ground contact, bell grip and hand transparency."""
import json, sys, math
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
import bpy, show
from mathutils import Vector
shots=json.loads((root/'stories/erases_part1.json').read_text())['shots']
def frame(n):
    bpy.context.scene.frame_set(n); bpy.context.view_layer.update()
# Real run actor: measure ankle height above ground when its foot is in stance.
result=show.build(shots[9], 50)
actor,a=next((c,a) for c,a in result['people'] if a['who']=='niko')
assert len(actor.hips)==2 and not actor.knees and not actor.ankles
assert actor.root['leg_rig']=='rigid-hip-only'
samples=[]
for hip in actor.hips:
    assert sum(o.name.startswith('Cargo leg ') for o in hip.children)==1
    assert all(o.type=='MESH' for o in hip.children)
for f in range(1,51):
    frame(f)
    floor = []
    for hip in actor.hips:
        sole=next(o for o in hip.children if o.name.startswith('Sole '))
        floor.append(min((sole.matrix_world @ Vector(v)).z for v in sole.bound_box))
    samples.extend(floor)
    assert abs(min(floor)-actor.root.location.z)<.025, floor
assert max(samples)-min(samples)>.12, max(samples)-min(samples)
print('PASS: rigid single-piece legs, support contact and full-leg swing',round(min(samples),3),round(max(samples),3),flush=True)
# Rope end reaches the character's right hand exactly after grab.
result=show.build(shots[5], 24)
actor=next(c for c,a in result['people'] if a['who']=='niko')
rope=result['town'].rope
frame(22)
hand=actor.elbows[1].matrix_world @ Vector((0,-.055,-.49))
end=rope.matrix_world @ rope.data.splines[0].bezier_points[-1].co
assert (hand-end).length<.015, (hand-end).length
print('PASS: bell cord attached to rigged hand',flush=True)
# Independent shader opacity is keyed from opaque to transparent.
result=show.build(shots[11], 24)
assert len(result['fade'])>=10
frame(1); assert max(p.default_value for p in result['fade'])==0
frame(24); assert min(p.default_value for p in result['fade'])>.99
print('PASS: both hand meshes continuously fade to zero opacity',flush=True)

for action in show.ACTIONS:
    show.stage.reset()
    actor=show.make_actor({'who':'niko','act':action},0)
    show.pose(actor,{'who':'niko','act':action,'at':(0,0,0),'to':(0,-1,0)},1,.5,.5,0)
    assert not actor.knees and not actor.ankles and len(actor.hips)==2
print('PASS: all Niko actions use knee-free geometry')
