"""Blender-only validation of every approved ticket episode shot."""
import os,sys,json
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import show
for n in (1,2):
    story=json.loads((Path(show.here)/'stories'/f'town_chooses_2027_part{n}.json').read_text())
    for i,shot in enumerate(story['shots']):
        built=show.build(shot,3)
        bpy.context.scene.frame_set(2)
        assert bpy.context.scene.camera
        for c,a in built['people']:
            assert c.rigid_legs and not c.knees
        print(f'PASS part {n} shot {i+1}: {shot.get("ticket_set","town")} ({len(built["people"])} actors)',flush=True)
