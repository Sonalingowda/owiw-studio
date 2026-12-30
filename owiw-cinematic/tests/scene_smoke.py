"""Run via Blender, no frames rendered: assert the wish actually leaves the hand."""
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
import bpy
import show
story = json.loads((root/'stories/erases_part2.json').read_text())
show.build(story['shots'][8], 12)
sc = bpy.context.scene
held = [o for o in bpy.data.objects if o.parent and o.parent.name.startswith('paper')]
assert held, 'no held paper'
sc.frame_set(1)
assert any(not o.hide_render for o in held), 'paper not visible at start'
sc.frame_set(12)
assert all(o.hide_render for o in held), 'paper did not leave hand'
print('PASS: wish leaves hand', flush=True)
