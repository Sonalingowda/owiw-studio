"""Small cast-review still using real episode geometry; no animation or audio render."""
import bpy, sys, os
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if len(args)!=1: raise SystemExit('Usage: blender -b -P cast_review.py -- /path/to/lineup.png')
out=Path(args[0]).resolve();out.parent.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).resolve().parent))
import cast,stage
stage.reset()
for i,name in enumerate(('ziggy','dex','mimi','niko','grandpa','null')):
    c=cast.Character(name,((i-2.5)*1.02,0,0),-.14);c.expression('neutral' if name in ('grandpa','null') else 'smirk')
cast.cat((-3.0,-.45,0))
stage.box_floor('858185');stage.wall('858185',3.0);stage.lights(power=1.25)
camera=stage.camera((0,-10,2.6),(0,0,1.36),53);camera.data.type='ORTHO';camera.data.ortho_scale=7.2
stage.render_settings(960,480,48)
sc=bpy.context.scene;sc.render.threads_mode='FIXED';sc.render.threads=4
sc.render.filepath=str(out);bpy.ops.render.render(write_still=True)
