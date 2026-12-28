"""Renders the scene from the command line.

blender -b SCENE.blend --python scripts/render.py -- OUT.png [PERCENT] [SAMPLES]

PERCENT is the size, 100 = 1920 x 1080 px. 50 percent and 48 samples make a quick preview.
"""
import bpy, os, sys

a = sys.argv[sys.argv.index("--") + 1:]
s = bpy.context.scene
prefs = bpy.context.preferences.addons["cycles"].preferences
for kind in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        prefs.compute_device_type = kind
    except TypeError:
        continue
    prefs.get_devices()
    if any(d.type == kind for d in prefs.devices):
        for d in prefs.devices:
            d.use = d.type == kind
        s.cycles.device = "GPU"
        break
else:
    s.cycles.device = "CPU"
s.render.resolution_percentage = int(a[1]) if len(a) > 1 else 50
s.cycles.samples = int(a[2]) if len(a) > 2 else 48
s.cycles.adaptive_threshold = .012 if s.cycles.samples > 150 else .04
s.render.image_settings.file_format = "PNG"
s.render.filepath = os.path.abspath(a[0])
bpy.ops.render.render(write_still=True)
