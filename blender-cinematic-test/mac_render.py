"""Run from Blender's background Python. This is a standalone sample, not a prompt-to-video engine."""
import bpy, os
from pathlib import Path
s=bpy.context.scene
output=Path(os.environ.get("OWIW_MAC_OUTPUT",str(Path.home()/"Documents"/"OWIW"/"Memory-Shop-Test.mp4"))).expanduser()
output.parent.mkdir(parents=True,exist_ok=True)
s.render.engine="CYCLES"
s.cycles.device="CPU"
# Opt in to Metal if Blender exposes a compatible Apple GPU. CPU otherwise.
try:
    preferences=bpy.context.preferences.addons["cycles"].preferences
    preferences.compute_device_type="METAL"
    preferences.get_devices()
    metal=[d for d in preferences.devices if d.type=="METAL"]
    if metal:
        for device in preferences.devices:device.use=device in metal
        s.cycles.device="GPU"
except (RuntimeError, TypeError, AttributeError):
    pass
s.cycles.samples=32
s.cycles.use_denoising=True
s.cycles.max_bounces=5
s.cycles.transmission_bounces=3
s.render.resolution_x=540;s.render.resolution_y=960;s.render.resolution_percentage=100
s.render.fps=24;s.frame_start=1;s.frame_end=144
s.render.image_settings.file_format="FFMPEG"
s.render.ffmpeg.format="MPEG4";s.render.ffmpeg.codec="H264";s.render.ffmpeg.constant_rate_factor="HIGH"
s.render.filepath=str(output.with_suffix(""))
s.render.use_file_extension=True
print("Rendering the six-second reference-guided animation test:",output,flush=True)
bpy.ops.render.render(animation=True)
print("Done. Look in:",output.parent,flush=True)
