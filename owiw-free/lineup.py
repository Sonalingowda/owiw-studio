import bpy, sys, os
sys.path.insert(0, '.')
import cast, stage
stage.reset()
for i, n in enumerate(['ziggy', 'dex', 'mimi', 'niko', 'grandpa', 'null']):
    cast.Character(n, ((i - 2.5) * 1.12, 0, 0))
cast.cat((-3.4, -.35, 0))
stage.box_floor('8a888b'); stage.wall('8a888b', 3.0)
stage.lights()
stage.camera((0, -12.5, 2.0), (0, 0, 1.30), 62)
stage.render_settings(1440, 880, 48)
bpy.context.scene.render.filepath = os.path.abspath('lineup.png')
bpy.ops.render.render(write_still=True)
