"""Test actual geometry, timeline continuity and opt-in compositor configuration."""
import json, os, sys, math
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
import bpy, stage, bright, show
from mathutils import Vector
def geom(night):
    stage.reset()
    ob=bright.mountain_ridge(13,82,36,'74a882',night,73)
    assert len(ob.data.vertices)==19*52
    assert len(ob.data.polygons)>1800
    assert set(p.material_index for p in ob.data.polygons)=={0,1,2}
    assert all(p.use_smooth for p in ob.data.polygons)
    return [tuple(v.co) for v in ob.data.vertices]
assert geom(False)==geom(True)
print('PASS: natural ridge, integrated rock/snow material zones, same day/night geometry',flush=True)
os.environ['OWIW_CINEMATIC_GLOW']='1'
stage.render_settings(270,480,8)
sc=bpy.context.scene
assert sc.use_nodes and any(n.type=='GLARE' for n in sc.node_tree.nodes)
print('PASS: opt-in highlight compositor',flush=True)
shots=json.loads((root/'stories/new_year_cut_review.json').read_text())['shots']
n=round(2*show.FPS)
# Compare shot 2 first frame to the exact same absolute instant of an
# uninterrupted shot 1; fireworks and fixed-character animation must match.
def snapshot(result, frame):
    sc=bpy.context.scene;sc.frame_set(frame);bpy.context.view_layer.update()
    fireworks=sorted((o.name,tuple(o.location),tuple(o.scale)) for o in sc.objects if o.type=='EMPTY' and o.name.startswith('fw'))
    poses=[(tuple(c.root.location),tuple(c.head.rotation_euler),tuple(c.shoulders[0].rotation_euler)) for c,a in result['people']]
    return fireworks,poses,tuple(result['camera'].location)
a=show.build(shots[0],n+1); x=snapshot(a,n+1)
b=show.build(shots[1],n); y=snapshot(b,1)
assert len(x[0])==7 and x[0]==y[0],(x[0],y[0])
for aa,bb in zip(x[1],y[1]):
    for av,bv in zip(aa,bb):assert (Vector(av)-Vector(bv)).length<1e-5
assert (Vector(x[2])-Vector(y[2])).length>1
print('PASS: firework and cast phase continuity across intentional camera cut',flush=True)
