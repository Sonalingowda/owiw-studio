"""Verify the real festival tracking shot and rigid-leg movement at each frame."""
import json, math, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
import bpy, show
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
s=json.loads((root/'stories/new_year_motion_review.json').read_text())['shots'][0]
frames=round(s['seconds']*show.FPS)
result=show.build(s,frames)
scene=bpy.context.scene
show.stage.render_settings(270,480,6)
cam=result['camera']; people=result['people']
niko=next(c for c,a in people if a['who']=='niko')
moving=[(c,a) for c,a in people if a.get('act')=='walk']
assert len(moving)==4
assert all(not c.knees and not c.ankles for c,a in people)
start={c.root.name:Vector(a['at']) for c,a in moving}
min_edge=1.; min_sep=100.; previous=None; motion=[]
for f in range(1,frames+1):
    scene.frame_set(f);bpy.context.view_layer.update()
    assert (cam.location-niko.root.location-Vector(s['cam']['from'])).length<1e-4
    if previous is not None: motion.append((cam.location-previous).length)
    previous=cam.location.copy()
    for c,a in moving:
        soles=[o for hip in c.hips for o in hip.children if o.name.startswith('Sole ')]
        assert len(soles)==2
        floor=min((o.matrix_world@Vector(v)).z for o in soles for v in o.bound_box)
        assert abs(floor-c.root.location.z)<.026,(f,c.root.name,floor)
    for i,(c,a) in enumerate(people):
        for d,b in people[i+1:]:
            min_sep=min(min_sep,(c.root.location-d.root.location).length)
    for o in niko.root.children_recursive:
        if o.type!='MESH' or o.hide_render: continue
        for v in o.bound_box:
            p=world_to_camera_view(scene,cam,o.matrix_world@Vector(v))
            assert p.z>0
            min_edge=min(min_edge,p.x,1-p.x,p.y,1-p.y)
for c,a in moving:
    assert (c.root.location-Vector(a['to'])).length<1e-4
    assert (c.root.location-start[c.root.name]).length>1
assert min_edge>.035,min_edge
assert min_sep>1.0,min_sep
assert len(motion)==frames-1 and max(motion)<.12 and motion[0]<max(motion)*.15 and motion[-1]<max(motion)*.15
print(f'PASS: {frames} actual scene frames; {len(moving)} separated walkers; all characters knee-free; minimum spacing {min_sep:.2f} m; Niko frame margin {min_edge:.3f}; exact tracking offsets and eased camera movement',flush=True)
