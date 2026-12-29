import bpy, os
from pathlib import Path
s=bpy.context.scene
p=Path(os.environ.get('OWIW_OUT',str(Path(__file__).resolve().parent)))
s.render.engine='CYCLES';s.cycles.use_denoising=False;s.cycles.samples=int(os.environ.get('SAMPLES','8'));s.cycles.max_bounces=1;s.cycles.diffuse_bounces=0;s.cycles.glossy_bounces=0;s.cycles.transmission_bounces=0;s.cycles.transparent_max_bounces=6
s.cycles.use_light_tree=False;s.camera.data.dof.use_dof=False
for m in bpy.data.materials:
 if not m.use_nodes:continue
 n=m.node_tree.nodes; pr=n.get('Principled BSDF')
 if not pr:continue
 if pr.inputs['Emission Strength'].default_value==0 and m.name!='old glass':
  pr.inputs['Emission Color'].default_value=pr.inputs['Base Color'].default_value
  pr.inputs['Emission Strength'].default_value=.18
  pr.inputs['Specular IOR Level'].default_value=.12
# inexpensive transparent outer jars with visible luminous interiors
g=bpy.data.materials['old glass'];n=g.node_tree.nodes;n.clear()
out=n.new('ShaderNodeOutputMaterial');mix=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent');tr.inputs[0].default_value=(.88,.98,.97,1);gl=n.new('ShaderNodeBsdfDiffuse');gl.inputs[0].default_value=(.20,.44,.42,1);mix.inputs[0].default_value=.12
g.node_tree.links.new(tr.outputs[0],mix.inputs[1]);g.node_tree.links.new(gl.outputs[0],mix.inputs[2]);g.node_tree.links.new(mix.outputs[0],out.inputs[0])
for ob in s.objects:
 if ob.type=='LIGHT' and ob.data.type=='AREA':
  energy=ob.data.energy;ob.data.type='POINT';ob.data.energy=energy*.7;ob.data.shadow_soft_size=.08
s.render.resolution_x=int(os.environ.get('W','360'));s.render.resolution_y=int(os.environ.get('H','640'));s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.threads_mode='FIXED';s.render.threads=8
if os.environ.get('ANIMATE'):
 (p/'clean_frames').mkdir(exist_ok=True);s.render.filepath=str(p/'clean_frames'/'frame_');s.frame_start=1;s.frame_end=144;s.render.fps=24
 bpy.ops.render.render(animation=True)
else:
 s.frame_set(118);s.render.filepath=str(p/'clean-test.png');bpy.ops.render.render(write_still=True)
