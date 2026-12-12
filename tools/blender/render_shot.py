"""Final render settings for any Blender shot of the series (applied on top of the saved .blend).

Run:  blender -b SHOT.blend --python-exit-code 1 --python render_shot.py -a --python check_frames.py -- --out frames_dir/prefix_ [--pct 50] [--samples 32] [--cpu]
(-a must come before "--": Blender stops reading its own arguments at "--".)
Defaults: 1080p (3840x2160 at 50%), 32 samples, CUDA GPU only, Persistent Data on.
Existing frames are kept, so a rerun after a crash resumes where it stopped.
Preview: --pct 25 --samples 16.
"""
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
opt = {a.lstrip("-"): (args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith("--") else True)
       for i, a in enumerate(args) if a.startswith("--")}

s = bpy.context.scene
s.render.resolution_x, s.render.resolution_y = 3840, 2160
s.render.resolution_percentage = int(opt.get("pct", 50))
s.cycles.samples = int(opt.get("samples", 32))
s.render.use_persistent_data = True
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "CUDA" or bool(opt.get("cpu"))
s.cycles.device = "GPU"
print("DEVICES", [(d.name, d.type) for d in prefs.devices if d.use])
out = Path(bpy.data.filepath).parent / opt.get("out", "frames/f_")
out.parent.mkdir(parents=True, exist_ok=True)
s.render.filepath = str(out)
s.render.image_settings.file_format = "PNG"
s.render.use_overwrite = False      # resume: skip frames already on disk
s.render.use_placeholder = False
