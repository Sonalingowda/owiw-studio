"""Build actual engine avatar and render three approval views, then save a Blender scene.
Run: blender -b -t 4 --python-exit-code 1 -P review_niko_avatar.py -- /tmp/niko-review
No narration, voice, or episode render is started.
"""
import os,sys
from pathlib import Path
os.environ['OWIW_NIKO_AVATAR']='block-v2'
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
import bpy,cast,stage,show
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=1: raise SystemExit('Specify the output directory after --')
out=Path(args[0]).resolve();out.mkdir(parents=True,exist_ok=True)
stage.reset();c=show.make_actor({'who':'niko','act':'walk'},0)
assert c.root['character_asset']=='niko-block-v2'
stage.box_floor('767a85');stage.wall('767a85',4.0);stage.lights(power=1.45, world=(.25,.25,.28))
cam=stage.camera((.9,-7.5,2.25),(0,0,1.40),65)
sc=bpy.context.scene;stage.render_settings(540,810,48);sc.render.threads_mode='FIXED';sc.render.threads=4
cam.data.type='ORTHO';cam.data.ortho_scale=3.20
# Save one exact model with working engine-driven posing.
a={'who':'niko','act':'walk','at':(0,0,0),'to':(0,-1.2,0),'expr':'happy','face':0}
sc.frame_start=1;sc.frame_end=48;sc.render.fps=24
for f in range(1,49): show.pose(c,a,f,(f-1)/24,(f-1)/47,0)
show.pose(c, {'who':'niko','act':'idle','expr':'happy'}, 49, .4, 0, 0)
for ankle in c.ankles:
    ankle.rotation_euler=(0,0,0); ankle.keyframe_insert(data_path='rotation_euler',frame=49)
# Preview stills use the very same model; a chosen frame of the engine motion is used as action view.
for name,position,frame in [('front',(0,-7.5,2.15),49),('three-quarter',(4,-6,2.3),49),('walk',(3,-7,2.1),25)]:
    sc.frame_set(frame);bpy.context.view_layer.update();target=c.root.location+Vector((0,0,1.4))
    cam.location=target+Vector(position)-Vector((0,0,1.4));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
sc.frame_set(49);cam.location=(0,-7.5,2.15);cam.rotation_euler=(Vector((0,0,1.4))-cam.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath='//niko_review.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Niko_block_v2.blend'))
print('VERIFIED asset ID:',c.root['character_asset'], 'with',len(c.root.children_recursive),'rigged scene objects',flush=True)
