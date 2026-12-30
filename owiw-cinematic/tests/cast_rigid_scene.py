"""Blender integration checks for persistent knee-free supporting cast."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy, show
from mathutils import Vector
for who in ('ziggy','dex','mimi','grandpa','null','girl','res'):
    show.stage.reset()
    actor=show.make_actor({'who':who,'id':7,'act':'walk'},0)
    assert actor.root['leg_rig']=='rigid-hip-only'
    assert len(actor.hips)==2 and not actor.knees and not actor.ankles
    for hip in actor.hips:
        assert sum(o.name.startswith('Solid leg ') for o in hip.children)==1
        assert all(o.type=='MESH' for o in hip.children)
    a={'who':who,'act':'walk','at':(0,0,0),'to':(0,-2,0)}
    # Evaluate positions at each pose (not a still-only validation).
    for i in range(25):
        show.pose(actor,a,i+1,i/24,i/24,0)
        bpy.context.view_layer.update()
        floor=[min((sole.matrix_world@Vector(v)).z for v in sole.bound_box)
               for hip in actor.hips for sole in hip.children if sole.name.startswith('Sole ')]
        assert len(floor)==2 and abs(min(floor))<.026,(who,i,floor)
    for action in sorted(show.ACTIONS):
        show.pose(actor,dict(a,act=action),30,.5,.5,0)
        assert not actor.knees and not actor.ankles
    print('PASS',who,'single-piece legs, ground support and',len(show.ACTIONS),'action poses',flush=True)
print('PASS: all supporting-cast and resident checks',flush=True)
