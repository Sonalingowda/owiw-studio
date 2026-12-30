"""2x2 look board: python board.py 1,2,3,4"""
import bpy, sys, os
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import cast, stage, world

def scene(n):
    stage.reset()
    T = world.Town(night=n in (3, 4), fireworks=n == 3)
    def who(name, loc, face=0, e='smirk'):
        c = cast.Character(name, loc, face); c.expression(e); return c
    if n == 1:
        for i, (name, x, y) in enumerate((('ziggy', -1.15, -2.8), ('niko', 0, -3.0), ('mimi', 1.15, -2.8), ('dex', -1.2, .2), ('grandpa', 0, .2), ('null', 1.2, .2))):
            who(name, (x, y, 0), -x * .08, 'happy' if name in ('niko', 'mimi') else 'smirk')
        cast.cat((.6, -3.9, 0))
        cam = ((0, -13.5, 6.6), (0, -1.4, 1.25), 62)
    elif n == 2:
        cam = ((7, -48, 27), (0, 16, 2), 30)
    elif n == 3:
        who('niko', (.2, .6, 0), 0, 'worried')
        for k, (x, y) in enumerate(((-2.6, 3), (2.4, 2.6), (-3.6, 5.5), (3.3, 7), (-1.9, 7.5))):
            c = world.resident(k, (x, y, 0), -x * .1); c.expression('happy')
        cam = ((.8, -8.5, 1.5), (0, 9, 5.0), 30)
    else:
        T.disaster(); T.water(17, 17, 12, 12, curl=True)
        who('niko', (0, .4, 0), 0, 'scared')
        cam = ((1.2, -6.5, 1.0), (0, 8, 5.0), 28)
    bpy.context.scene.frame_end = 12
    for f in (1, 6): T.update(f, f / 4)
    c = stage.camera(*cam); c.data.clip_end = 400
    bpy.context.scene.view_settings.view_transform = 'Standard'
    stage.render_settings(540, 760, 12); bpy.context.scene.frame_set(6)
    bpy.context.scene.render.filepath = f'{here}/reports/panel{n}.png'; bpy.ops.render.render(write_still=True)
    print('PANEL', n, flush=True)

for n in map(int, sys.argv[1].split(',')): scene(n)
