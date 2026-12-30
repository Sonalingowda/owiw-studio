"""Render a short actual engine animation of approved Niko v2, no audio.
Usage: blender -b -t 4 --python-exit-code 1 -P review_niko_motion.py -- /tmp/niko-motion
"""
import os, sys
from pathlib import Path
os.environ['OWIW_NIKO_AVATAR']='block-v2'
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy, stage, show
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0]); out.mkdir(parents=True,exist_ok=True)
stage.reset()
a={'who':'niko','act':'walk','at':(0,0,0),'to':(0,-1.5,0),'expr':'happy'}
c=show.make_actor(a,0)
assert c.root['character_asset']=='niko-block-v2'
assert c.rigid_legs and len(c.hips)==2 and not c.knees and not c.ankles
stage.box_floor('767a85');stage.wall('767a85',4);stage.lights(power=1.45,world=(.25,.25,.28))
# Fixed camera; show real forward translation relative to floor, not treadmill motion.
cam=stage.camera((5,-6.4,2.4),(0,-.75,1.35),55)
cam.data.type='ORTHO';cam.data.ortho_scale=3.8
sc=bpy.context.scene;stage.render_settings(270,480,16)
sc.render.fps=24;sc.frame_start=1;sc.frame_end=48
sc.render.threads_mode='FIXED';sc.render.threads=4
for frame in range(1,49):
    t=(frame-1)/24; u=(frame-1)/47
    a['expr']='happy' if u<.65 else 'surprised'
    show.pose(c,a,frame,t,u,0)
sc.frame_set(1);p0=c.root.location.copy()
sc.frame_set(48);assert (c.root.location-p0).length>1.4
sc.render.filepath=str(out/'frame_')
sc.frame_set(12)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Niko_V2_rigid_legs.blend'))
bpy.ops.render.render(animation=True)
