"""Inspect actual evaluated Blender rig poses and key position throughout the transfer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import bpy,show
from mathutils import Vector
from ticket_episode import P2
built=show.build(P2[8],144)
key=built['key_transfer']
roles={a['handoff']:c for c,a in built['people']}
def grip(role,idx):
    return roles[role].elbows[idx].matrix_world @ Vector((0,-.09,-.49))
for f in (1,62,70,78,144):
    bpy.context.scene.frame_set(f)
    source,dest=grip('give',0),grip('receive',1)
    pos=key.matrix_world.translation
    print('HANDOVER',f,'hands apart',round((source-dest).length,3),'source',round((source-pos).length,3),'dest',round((dest-pos).length,3),flush=True)
    if f<=62:assert (source-pos).length<.001
    if f>=78:assert (dest-pos).length<.001
    if f==70:assert (source-dest).length<.14
    assert all(c.rigid_legs and not c.knees for c in roles.values())
print('PASS key prop grip and rigid legs',flush=True)
