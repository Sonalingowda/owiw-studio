"""Scene basics: reset, lights, camera, renderer."""
import bpy, os
from mathutils import Vector
import cast

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); cast._MATS.clear()

def box_floor(h): cast.box((0, 0, -.1), (40, 40, .2), cast.mat(h, .9), bevel=0)
def wall(h, y): cast.box((0, y, 4), (40, .2, 8), cast.mat(h, .9), bevel=0)

def area(loc, power, size, color=(1, 1, 1), target=(0, 0, 1.2)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = power; l.size = size; l.color = color
    o = cast.link(bpy.data.objects.new('a', l)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def lights(key=(1, .93, .85), fill=(.75, .82, 1), power=1.0, world=(.22, .22, .25)):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*world, 1)
    area((-4, -5, 6), 450 * power, 3, key); area((5, -3, 3), 160 * power, 4, fill); area((1, 2, 4.5), 220 * power, 1.5, fill)

def camera(loc, target, lens=55):
    cam = bpy.data.cameras.new('c'); cam.lens = lens
    o = cast.link(bpy.data.objects.new('c', cam)); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o; return o

def render_settings(w, h, samples):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format = 'PNG'
    sc.render.use_persistent_data = True
    requested = os.environ.get('OWIW_ENGINE', 'CYCLES')
    # Blender 4.2+ renamed the EEVEE enum. Keep the old pipeline spelling as
    # a compatibility alias, but always render with the identifier accepted by
    # the installed Blender rather than silently falling back to another engine.
    aliases = {'BLENDER_EEVEE': 'BLENDER_EEVEE_NEXT'}
    engine = aliases.get(requested, requested)
    try:
        sc.render.engine = engine
    except (TypeError, ValueError) as exc:
        raise RuntimeError(
            f"Unsupported OWIW_ENGINE={requested!r} for Blender {bpy.app.version_string}; "
            "use CYCLES or BLENDER_EEVEE_NEXT (BLENDER_EEVEE is accepted as an alias)"
        ) from exc
    print(f"OWIW_RENDER_ENGINE requested={requested} active={sc.render.engine}", flush=True)
    if engine == 'CYCLES':
        sc.cycles.samples = samples; sc.cycles.use_denoising = os.environ.get("OWIW_DENOISE", "1") != "0"
        sc.cycles.max_bounces = 4; sc.cycles.use_adaptive_sampling = True
        if os.environ.get('OWIW_GPU'):
            p = bpy.context.preferences.addons['cycles'].preferences
            try:
                p.compute_device_type = 'METAL'
                p.get_devices()
                metal = [d for d in p.devices if getattr(d, 'type', '') == 'METAL']
                if not metal:
                    raise RuntimeError('no Metal device reported by Cycles')
                for d in p.devices: d.use = d in metal
                sc.cycles.device = 'GPU'
                print('OWIW_GPU Metal enabled: ' + ', '.join(d.name for d in metal), flush=True)
            except Exception as exc:
                sc.cycles.device = 'CPU'
                print(f'OWIW_GPU Metal unavailable; falling back to CPU: {exc}', flush=True)
    if engine == 'CYCLES' and os.environ.get('OWIW_FAST_CPU'):
        sc.cycles.use_denoising = False
        sc.cycles.max_bounces = 1
        sc.cycles.diffuse_bounces = 0
        sc.cycles.glossy_bounces = 0
        sc.cycles.transmission_bounces = 0
        sc.cycles.use_adaptive_sampling = False
        sc.cycles.use_light_tree = False
        sc.render.threads_mode = 'FIXED'
        sc.render.threads = int(os.environ.get('OWIW_THREADS', '8'))
        for ob in bpy.data.objects:
            if ob.type == 'LIGHT':
                if ob.name == 'a':
                    ob.data.type = 'POINT'
                    ob.data.energy *= 1.8
                    ob.data.shadow_soft_size = 0
                else:
                    ob.hide_render = True
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    if n.inputs['Emission Strength'].default_value == 0:
                        n.inputs['Emission Color'].default_value = n.inputs['Base Color'].default_value
                        n.inputs['Emission Strength'].default_value = .35
                    n.inputs['Specular IOR Level'].default_value = 0
                    for link in list(n.inputs['Normal'].links):
                        m.node_tree.links.remove(link)
            if hasattr(m.cycles, 'emission_sampling'): m.cycles.emission_sampling = 'NONE'
    if sc.view_settings.view_transform == 'AgX': sc.view_settings.look = 'AgX - Medium High Contrast'
