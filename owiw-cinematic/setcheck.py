import bpy, sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import cast, stage, sets
for name in sys.argv[1:]:
    stage.reset(); up = sets.SETS[name]()
    if name == 'street':
        cast.Character('niko', (0, 0, 0), 0).expression('neutral'); stage.camera((1.1, -7.0, 2.3), (0, 1, 1.75), 40)
    elif name == 'shop':
        sets.counter(); cast.Character('niko', (-.65, 0, 0), .45).expression('surprised'); cast.Character('null', (.66, .95, 0), -.35)
        stage.camera((-.3, -7.6, 2.5), (0, .5, 1.85), 45)
    else:
        cast.Character('niko', (-.6, 0, 0), .45).expression('happy'); cast.Character('grandpa', (.65, .35, 0), -.45)
        stage.camera((0, -8.0, 2.5), (0, .3, 1.65), 48)
    up(1, 1.0); stage.render_settings(540, 960, 16)
    bpy.context.scene.render.filepath = f'{here}/reports/set_{name}.png'; bpy.ops.render.render(write_still=True)
