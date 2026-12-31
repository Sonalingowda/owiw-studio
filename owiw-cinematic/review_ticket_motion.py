"""Render a silent 1-second 24fps excerpt of the locked key handover.
blender -b --python-exit-code 1 --python review_ticket_motion.py -- /path/to/output
OWIW_FPS=24 must be set; no voice or substitute video is produced.
"""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy,show,stage
from ticket_episode import P2
from pipeline_utils import require_free_space
if show.FPS!=24:raise ValueError('Set OWIW_FPS=24 for this exact review window.')
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(parents=True,exist_ok=True)
show.build(P2[8],144)
stage.render_settings(int(os.environ.get('OWIW_W','360')),int(os.environ.get('OWIW_H','640')),int(os.environ.get('OWIW_SAMPLES','16')))
sc=bpy.context.scene;sc.render.image_settings.color_mode='RGB'
for frame in range(54,78):
    require_free_space(out);sc.frame_set(frame)
    sc.render.filepath=str(out/f'frame{frame-54:04d}.png')
    bpy.ops.render.render(write_still=True)
    print('KEY REVIEW',frame,flush=True)
