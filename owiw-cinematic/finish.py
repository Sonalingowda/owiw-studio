"""Final material and atmosphere pass, run once after a scene is built.
Procedural PBR (colour/roughness/bump variation), wet-street reflections and volumetric haze.
Geometry reuse (cobbles, crowd, leaves, houses) is collection instancing in hero.py / bright.py."""
import bpy, os
import cast

SURFACES = {   # hex material name -> surface type (names come from cast.mat)
    'wet':     ['8a6a62', '7b5f5e', '96756a', '6e5658'],
    'stone':   ['b99a86', 'd9bfa0', 'b4b3b8', '8d8c96', '9a8078', '6f7266', '7d7a70', '5f6a58', 'a88a58'],
    'plaster': ['8a5a44', 'a07a5a', '6a5868', '94705c', '8a6a60', '6a5a6a'],
    'wood':    ['6a4024', '4a2a1a', '5a3320', '4a2e20', '6a472f'],
    'brass':   ['c8923a', 'e0ab45', '6a4a20', 'b07a2c', '8a6a3a'],
}
# type: (noise scale, colour variation, rough low, rough high, bump, metallic)
PARAMS = {'wet': (1.3, .35, .04, .45, .35, 0), 'stone': (5, .45, .55, .9, .6, 0), 'plaster': (9, .25, .7, .95, .4, 0),
          'wood': (3, .5, .3, .7, .45, 0), 'brass': (9, .10, .22, .36, .12, .9)}

def pbr(m, kind):
    scale, var, lo, hi, bump, metal = PARAMS[kind]
    nt = m.node_tree; p = nt.nodes.get('Principled BSDF')
    if not p or m.get('owiw_pbr'): return
    m['owiw_pbr'] = True
    base = tuple(p.inputs['Base Color'].default_value)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1, 1, 9) if kind == 'wood' else (1, 1, 1)
    nt.links.new(geo.outputs['Position'], mp.inputs[0])
    def noise(s, detail):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = detail
        nt.links.new(mp.outputs[0], n.inputs['Vector']); return n
    big, fine = noise(scale, 5), noise(scale * 7, 3)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .35; mr.inputs['From Max'].default_value = .65
    nt.links.new(big.outputs['Fac'], mr.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = tuple(c * (1 - var) for c in base[:3]) + (1,)
    mix.inputs['B'].default_value = tuple(min(1, c * (1 + var)) for c in base[:3]) + (1,)
    nt.links.new(mr.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
    rough = nt.nodes.new('ShaderNodeMapRange'); rough.inputs['From Min'].default_value = .4; rough.inputs['From Max'].default_value = .6
    rough.inputs['To Min'].default_value = lo; rough.inputs['To Max'].default_value = hi
    nt.links.new(big.outputs['Fac'], rough.inputs['Value']); nt.links.new(rough.outputs[0], p.inputs['Roughness'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .03
    nt.links.new(fine.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Metallic'].default_value = metal

def haze(density, color):
    m = bpy.data.materials.new('haze'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); v = nt.nodes.new('ShaderNodeVolumeScatter')
    v.inputs['Density'].default_value = density; v.inputs['Color'].default_value = cast.rgb(color); v.inputs['Anisotropy'].default_value = .55
    nt.links.new(v.outputs[0], out.inputs['Volume'])
    cast.box((0, 8, 7), (44, 52, 14.6), m, bevel=0).name = 'haze'

def apply(night=True, wet=True):
    lookup = {h: k for k, hexes in SURFACES.items() for h in hexes}
    for m in list(bpy.data.materials):
        kind = lookup.get(m.name.split('.')[0])
        if kind and m.use_nodes and (wet or kind != 'wet'): pbr(m, kind)
    if os.environ.get('OWIW_HAZE', '1') == '1':
        haze(.0075 if night else .0035, 'ffd9b0' if night else 'e8f2ff')
        c = bpy.context.scene.cycles; c.volume_bounces = 0; c.volume_step_rate = 4; c.volume_max_steps = 128
