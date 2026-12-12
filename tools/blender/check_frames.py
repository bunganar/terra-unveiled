"""Run after -a: exit with an error unless every frame of the scene range is on disk and not empty.
Needs --python-exit-code 1 on the Blender command line so the failure reaches the queue."""
import os
import sys

import bpy

s = bpy.context.scene
missing = [f for f in range(s.frame_start, s.frame_end + 1)
           if not (os.path.exists(p := bpy.path.abspath(s.render.frame_path(frame=f))) and os.path.getsize(p) > 0)]
if missing:
    print(f"CHECK FAILED: {len(missing)} frame(s) missing, first {missing[:5]}")
    sys.exit(1)
print(f"CHECK OK: frames {s.frame_start}-{s.frame_end} on disk")
