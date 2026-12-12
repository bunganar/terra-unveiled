"""Shared Blender helpers for THE LAST SHIFT 3D shots (series look per CLAUDE.md).

Collected from the EP001 build scripts (valve chamber, city cutaway, TBM, final shafts).
Tested on Blender 5.3.1, Cycles, GTX 1650 (CUDA).

Use in a shot's build script:

    import sys; sys.path.insert(0, r"D:/THE LAST SHIFT/tools/blender")
    import blender_lib as L

    opt = L.parse_args()
    s, world = L.setup_scene(frames=180, opt=opt)
    M = L.ui_materials()                          # text / text_dim / rule (sepia underline)
    rock = L.box((100, 40, 80), (0, 20, -40), L.ground_material("ground", soil_depth=10))
    cam = L.camera([(1, (0, -120, 20)), (180, (0, -110, 18))], [(1, (0, 0, -30))], lens=30)
    L.mist_comp(start=40, depth=200)
    checks = L.callout("Shaft 17B", "Long Island City", at=(-40, -2, -10), anchor=(-28, 0, -20),
                       start=(-34, -2, -11), size=5, frame_in=60, mats=M)
    L.check_in_frame([(o, (90, 180)) for o in checks if o.type == "FONT"])
    L.save_and_still(HERE / "shot.blend", opt, tag="shot")

Then render with render_shot.py + check_frames.py (see render_shot.py docstring).

Build-script flags handled by parse_args/setup_scene: --pct 25 --samples 16 --cpu --still FRAME.
Preview CPU stills while the GPU renders: blender -t 2 -b --python build.py -- --cpu --still 120
"""
import math
import sys
import time
from pathlib import Path

import bpy
import mathutils
from bpy_extras.object_utils import world_to_camera_view

# ---------- series palette ----------
SEPIA = (1.0, 0.68, 0.38, 1)          # historical elements, work lights, callout underline
TEAL = (0.25, 0.95, 1.0, 1)           # water / flow
MIST_COLOR = (0.030, 0.036, 0.048, 1)  # dark haze colour (MIX, not SCREEN: SCREEN lifts the blacks)
BG_COLOR = (0.004, 0.006, 0.010, 1)
FONT_BOLD = "C:/Windows/Fonts/segoeuib.ttf"
FONT_REG = "C:/Windows/Fonts/segoeui.ttf"


# ---------- arguments + scene ----------
def parse_args():
    """Flags after "--" into a dict: --pct 25 -> {"pct": "25"}, --cpu -> {"cpu": True}."""
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return {a.lstrip("-"): (args[i + 1] if i + 1 < len(args) and not args[i + 1].startswith("--") else True)
            for i, a in enumerate(args) if a.startswith("--")}


def setup_scene(frames, opt=None, exposure=0.3, bg=BG_COLOR):
    """Empty scene, Cycles, 4K frame at --pct (default 25), AgX Medium High Contrast, 30 fps.
    GPU (CUDA) unless --cpu. Returns (scene, world)."""
    opt = opt or {}
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.render.resolution_x, s.render.resolution_y = 3840, 2160
    s.render.resolution_percentage = int(opt.get("pct", 25))
    s.render.fps = 30
    s.frame_start, s.frame_end = 1, frames
    s.cycles.samples = int(opt.get("samples", 16))
    s.cycles.use_adaptive_sampling = True
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.sample_clamp_indirect = 4.0
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = exposure
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    cpu = bool(opt.get("cpu"))
    for d in prefs.devices:
        d.use = (d.type == "CPU") if cpu else (d.type == "CUDA")
    s.cycles.device = "CPU" if cpu else "GPU"
    world = bpy.data.worlds.new("World")
    s.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = bg
    if not hasattr(bpy.types.Object, "scale_base"):
        bpy.types.Object.scale_base = bpy.props.FloatVectorProperty(size=3)
    return s, world


# ---------- materials ----------
def principled(name, base, rough=0.7, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = base
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def emissive(name, color, strength):
    m = principled(name, (0, 0, 0, 1))
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = color
    b.inputs["Emission Strength"].default_value = strength
    return m


def ui_materials():
    """Callout materials: bold white text, dimmer sub-line, sepia underline rule."""
    return {"text": emissive("text", (1, 1, 1, 1), 3.0),
            "text_dim": emissive("text_dim", (1, 1, 1, 1), 2.2),
            "rule": emissive("rule", SEPIA, 5.0)}


def stock_materials():
    """Surfaces used in most shots."""
    return {"asphalt": principled("asphalt", (0.015, 0.016, 0.018, 1), rough=0.6),
            "concrete": principled("concrete", (0.06, 0.06, 0.058, 1), rough=0.9),
            "steel": principled("steel", (0.05, 0.055, 0.06, 1), rough=0.45, metal=0.9),
            "steel_light": principled("steel_light", (0.30, 0.31, 0.32, 1), rough=0.35, metal=1.0),
            "worklight": emissive("worklight", SEPIA, 8.0)}


def node(nt, kind, **inputs):
    n = nt.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k].default_value = v
    return n


def math_node(nt, op, a=None, b=None):
    """Math node; a/b are numbers or sockets. Returns the output socket."""
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def mix_rgb(nt, a, b, fac):
    """Colour mix; a/b are RGBA tuples or sockets, fac a socket. Returns the result socket."""
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    sk = {i.identifier: i for i in mx.inputs}
    nt.links.new(fac, sk["Factor_Float"])
    for key, v in (("A_Color", a), ("B_Color", b)):
        if isinstance(v, tuple):
            sk[key].default_value = v
        else:
            nt.links.new(v, sk[key])
    return [o for o in mx.outputs if o.identifier == "Result_Color"][0]


def keyed(socket, keys, linear=False):
    """Keyframe a node socket's default_value: keys = [(frame, value), ...]."""
    for f, v in keys:
        socket.default_value = v
        socket.keyframe_insert("default_value", frame=f)
    if linear:
        ad = socket.id_data.animation_data
        for fc in getattr(ad.action, "fcurves", []) if ad and ad.action else []:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"


def depth_fade(nt, axis, front, length=14.0):
    """1 at the cut face (world axis == front) to 0 at front+length, so a bore reads as a hole.
    14 m works: the camera sees only ~20 m into a bore. Returns a socket."""
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    fade = node(nt, "ShaderNodeMapRange", **{"From Min": front, "From Max": front + length, "To Min": 1.0, "To Max": 0.0})
    nt.links.new(sep.outputs[axis], fade.inputs["Value"])
    return fade.outputs["Result"]


def glow_bore(name, color, strength, front, axis="Y", length=14.0):
    """Emissive bore lining with the depth fade (sepia for historic tunnels)."""
    m = emissive(name, color, 0.0)
    nt = m.node_tree
    nt.links.new(math_node(nt, "MULTIPLY", depth_fade(nt, axis, front, length), strength),
                 nt.nodes["Principled BSDF"].inputs["Emission Strength"])
    return m


def flow_material(name, frames, color=TEAL, axis="Y", front=None, gate=(45, 75), lo=0.5, hi=2.2, phase=14.0):
    """Water flow: bright bands travelling along `axis`, fading in over `gate` frames.
    front: cut-face coordinate for the depth fade (None = no fade)."""
    m = emissive(name, color, 0.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    wave = node(nt, "ShaderNodeTexWave", Scale=0.02)
    wave.bands_direction = axis
    nt.links.new(geo.outputs["Position"], wave.inputs["Vector"])
    keyed(wave.inputs["Phase Offset"], [(1, 0.0), (frames, phase)], linear=True)
    rng = node(nt, "ShaderNodeMapRange", **{"To Min": lo, "To Max": hi})
    nt.links.new(wave.outputs["Fac"], rng.inputs["Value"])
    g = nt.nodes.new("ShaderNodeMath")
    g.operation = "MULTIPLY"
    nt.links.new(rng.outputs["Result"], g.inputs[0])
    if gate:
        keyed(g.inputs[1], [(gate[0], 0.0), (gate[1], 1.0)])
    else:
        g.inputs[1].default_value = 1.0
    out = g.outputs[0]
    if front is not None:
        out = math_node(nt, "MULTIPLY", out, depth_fade(nt, axis, front))
    nt.links.new(out, b.inputs["Emission Strength"])
    return m


def strata(name="strata", scale=0.012, reveal=None):
    """Bedrock cut face, soft horizontal bands. reveal=(f0, f1): fades up from black over those frames."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    wave = node(nt, "ShaderNodeTexWave", Scale=scale, Distortion=6.0, Detail=6.0)
    wave.bands_direction = "Z"
    nt.links.new(geo.outputs["Position"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.020, 0.024, 0.028, 1)
    ramp.color_ramp.elements[1].color = (0.075, 0.062, 0.050, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    bump = node(nt, "ShaderNodeBump", Strength=0.4)
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    if reveal:
        black = node(nt, "ShaderNodeBsdfDiffuse", Color=(0, 0, 0, 1))
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(black.outputs[0], mix.inputs[1])
        nt.links.new(b.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
        keyed(mix.inputs["Fac"], [(reveal[0], 0.0), (reveal[1], 1.0)])
    return m


def ground_material(name, soil_depth, frames=180, frost=None, blast_below=None, dots=False, blast_radius=1e9):
    """World-space ground: soft brown soil above -soil_depth, banded rock below.
    frost=(x_centre, half_width): frozen ring around a shaft in the soil band (ragged, mottled, sparkling).
    blast_below=z: soot smudges below that depth, within |x| < blast_radius.
    dots: drill holes below blast_below (for shaft walls)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    wave = node(nt, "ShaderNodeTexWave", Scale=0.03, Distortion=6.0, Detail=6.0)
    wave.bands_direction = "Z"
    nt.links.new(geo.outputs["Position"], wave.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.020, 0.024, 0.028, 1)
    ramp.color_ramp.elements[1].color = (0.085, 0.070, 0.056, 1)
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    color = ramp.outputs["Color"]
    noise = node(nt, "ShaderNodeTexNoise", Scale=0.6)
    nt.links.new(geo.outputs["Position"], noise.inputs["Vector"])
    rough_h = noise.outputs["Fac"]

    soil = math_node(nt, "GREATER_THAN", sep.outputs["Z"], -soil_depth)
    color = mix_rgb(nt, color, (0.060, 0.045, 0.032, 1), soil)
    if blast_below is not None:
        soot = node(nt, "ShaderNodeTexNoise", Scale=0.9, Detail=8.0)
        nt.links.new(geo.outputs["Position"], soot.inputs["Vector"])
        soft = node(nt, "ShaderNodeMapRange", **{"From Min": 0.5, "From Max": 0.68})
        nt.links.new(soot.outputs["Fac"], soft.inputs["Value"])
        deep = math_node(nt, "LESS_THAN", sep.outputs["Z"], blast_below)
        close = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", sep.outputs["X"]), blast_radius)
        smudge = math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", soft.outputs["Result"], deep), close)
        color = mix_rgb(nt, color, (0.006, 0.006, 0.007, 1), math_node(nt, "MULTIPLY", smudge, 0.7))
    if dots:
        vor = node(nt, "ShaderNodeTexVoronoi", Scale=0.5, Randomness=0.4)
        nt.links.new(geo.outputs["Position"], vor.inputs["Vector"])
        hole = math_node(nt, "LESS_THAN", vor.outputs["Distance"], 0.11)
        deep = math_node(nt, "LESS_THAN", sep.outputs["Z"], blast_below if blast_below is not None else -1e9)
        color = mix_rgb(nt, color, (0.0, 0.0, 0.0, 1), math_node(nt, "MULTIPLY", hole, deep))
    if frost is not None:
        xc, half = frost
        edge = node(nt, "ShaderNodeTexNoise", Scale=0.35, Detail=6.0)
        nt.links.new(geo.outputs["Position"], edge.inputs["Vector"])
        dist = math_node(nt, "ADD", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", sep.outputs["X"], xc)),
                         math_node(nt, "MULTIPLY", edge.outputs["Fac"], 5.0))
        icy = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", dist, half + 2.5), soil)
        grain = node(nt, "ShaderNodeTexNoise", Scale=2.5, Detail=10.0)
        nt.links.new(geo.outputs["Position"], grain.inputs["Vector"])
        frost_col = mix_rgb(nt, (0.22, 0.26, 0.30, 1), (0.52, 0.58, 0.63, 1), grain.outputs["Fac"])
        color = mix_rgb(nt, color, frost_col, icy)
        rough_h = math_node(nt, "ADD", rough_h, math_node(nt, "MULTIPLY", grain.outputs["Fac"], icy))
        vor = node(nt, "ShaderNodeTexVoronoi", Scale=4.0)
        vor.voronoi_dimensions = "4D"
        keyed(vor.inputs["W"], [(1, 0.0), (frames, 3.0)])
        nt.links.new(geo.outputs["Position"], vor.inputs["Vector"])
        spark = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", vor.outputs["Distance"], 0.06), icy)
        nt.links.new(math_node(nt, "MULTIPLY", spark, 3.0), b.inputs["Emission Strength"])
        b.inputs["Emission Color"].default_value = (0.85, 0.95, 1.0, 1)
        nt.links.new(math_node(nt, "SUBTRACT", 0.85, math_node(nt, "MULTIPLY", icy, 0.5)), b.inputs["Roughness"])
    nt.links.new(color, b.inputs["Base Color"])
    bump = node(nt, "ShaderNodeBump", Strength=0.35)
    nt.links.new(rough_h, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def facade(name="facade", lit_share=0.62):
    """Night building walls: world-space brick cells, a share of them lit warm. No UVs needed."""
    m = principled(name, (0.02, 0.022, 0.026, 1), rough=0.6)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    uv = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(math_node(nt, "ADD", sep.outputs["X"], sep.outputs["Y"]), uv.inputs["X"])
    nt.links.new(sep.outputs["Z"], uv.inputs["Y"])
    brick = node(nt, "ShaderNodeTexBrick", Scale=1 / 3.0, **{"Brick Width": 1.0, "Row Height": 1.15,
                                                             "Mortar Size": 0.35, "Color1": (1, 1, 1, 1),
                                                             "Color2": (0, 0, 0, 1), "Mortar": (0, 0, 0, 1)})
    brick.offset = 0.0
    nt.links.new(uv.outputs["Vector"], brick.inputs["Vector"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(brick.outputs["Color"], bw.inputs["Color"])
    nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "GREATER_THAN", bw.outputs["Val"], lit_share), 4.0),
                 b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (1.0, 0.78, 0.5, 1)
    return m


# ---------- geometry ----------
X_AXIS = (0, math.radians(90), 0)      # rotation that lays a cylinder along X
Y_AXIS = (math.radians(90), 0, 0)      # along Y


def link(ob, m):
    ob.data.materials.append(m)
    return ob


def box(size, loc, m=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    ob = bpy.context.object
    ob.scale = size
    return link(ob, m) if m else ob


def cyl(r, depth, loc, rot=(0, 0, 0), m=None, verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    ob = bpy.context.object
    return link(ob, m) if m else ob


def bore(target, cutter, hide=True):
    """Boolean difference; the bore wall takes the cutter's material (TRANSFER).
    Animate the cutter's location to 'draw' a shaft or tunnel."""
    mod = target.modifiers.new("bore", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutter
    mod.material_mode = "TRANSFER"
    if hide:
        cutter.hide_render = True
        cutter.display_type = "WIRE"
    return mod


def move(ob, keys, path="location"):
    """Keyframe an object property: keys = [(frame, value), ...]."""
    for f, v in keys:
        setattr(ob, path, v)
        ob.keyframe_insert(path, frame=f)


def pop_in(objs, frame_in):
    """Scale 0 -> 1.08 -> 1 over 15 frames (series callout entrance)."""
    for ob in objs:
        ob.scale_base = tuple(ob.scale)
        for f, k in ((frame_in - 1, 0.0), (frame_in + 8, 1.08), (frame_in + 14, 1.0)):
            ob.scale = tuple(v * k for v in ob.scale_base)
            ob.keyframe_insert("scale", frame=f)
        ob.scale = ob.scale_base


def leader(a, b, radius, m):
    """Thin cylinder from point a to point b."""
    a, b = mathutils.Vector(a), mathutils.Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=radius, depth=d.length, location=(a + b) / 2)
    ln = bpy.context.object
    ln.rotation_mode = "QUATERNION"
    ln.rotation_quaternion = d.to_track_quat("Z", "Y")
    ln.data.materials.append(m)
    return ln


# ---------- camera, lights, finish ----------
def camera(keys, target_keys, lens, clip_end=2000):
    """Camera tracking a keyed empty. keys/target_keys = [(frame, (x, y, z)), ...]."""
    s = bpy.context.scene
    bpy.ops.object.empty_add(location=target_keys[0][1])
    tgt = bpy.context.object
    move(tgt, target_keys)
    bpy.ops.object.camera_add(location=keys[0][1])
    cam = bpy.context.object
    s.camera = cam
    cam.data.lens = lens
    cam.data.clip_end = clip_end
    tr = cam.constraints.new("TRACK_TO")
    tr.target = tgt
    tr.track_axis = "TRACK_NEGATIVE_Z"
    tr.up_axis = "UP_Y"
    move(cam, keys)
    return cam


def light(kind, loc, energy, color=(1, 1, 1), size=None, target=None):
    """kind: POINT, AREA, SPOT, SUN. target: object to aim at (track-to)."""
    bpy.ops.object.light_add(type=kind, location=loc)
    lt = bpy.context.object
    lt.data.energy = energy
    lt.data.color = color[:3]
    if size is not None:
        if kind == "AREA":
            lt.data.size = size
        else:
            lt.data.shadow_soft_size = size
    if target is not None:
        tr = lt.constraints.new("TRACK_TO")
        tr.target = target
        tr.track_axis = "TRACK_NEGATIVE_Z"
        tr.up_axis = "UP_Y"
    return lt


def mist_comp(start, depth, strength=0.6, color=MIST_COLOR):
    """Light haze from the mist pass, mixed toward a dark blue-grey (cheap: ~18 s/frame vs ~32 for volumes)."""
    s = bpy.context.scene
    s.view_layers[0].use_pass_mist = True
    s.world.mist_settings.start = start
    s.world.mist_settings.depth = depth
    s.world.mist_settings.falloff = "QUADRATIC"
    s.render.use_compositing = True
    g = bpy.data.node_groups.new("mist_comp", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    rl = g.nodes.new("CompositorNodeRLayers")
    k = g.nodes.new("ShaderNodeMath")
    k.operation = "MULTIPLY"
    k.inputs[1].default_value = strength
    g.links.new(rl.outputs["Mist"], k.inputs[0])
    mx = g.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MIX"
    sk = {i.identifier: i for i in mx.inputs}
    sk["B_Color"].default_value = color
    g.links.new(k.outputs[0], sk["Factor_Float"])
    g.links.new(rl.outputs["Image"], sk["A_Color"])
    o = g.nodes.new("NodeGroupOutput")
    g.links.new([x for x in mx.outputs if x.identifier == "Result_Color"][0], o.inputs[0])
    s.compositing_node_group = g


# ---------- callouts ----------
def text(body, size, m, loc, bold=True, face_camera=None):
    """Text object. Default: standing up, facing -Y (for a camera looking along +Y).
    face_camera=cam: copies the camera rotation instead (stays square during orbits)."""
    rot = (0, 0, 0) if face_camera else (math.radians(90), 0, 0)
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.object
    t.data.body = body
    t.data.size = size
    t.data.font = bpy.data.fonts.load(FONT_BOLD if bold else FONT_REG, check_existing=True)
    t.data.materials.append(m)
    if face_camera:
        t.constraints.new("COPY_ROTATION").target = face_camera
    return t


def callout(title, sub, at, anchor, start, size, frame_in, mats):
    """World-space callout on a plane facing -Y: bold title, lighter sub-line, sepia rule,
    thin white leader from `start` to `anchor` on the subject. Use when the camera pans.
    Returns the objects (pass the FONT ones to check_in_frame)."""
    x, y, z = at
    grp = [text(title, size, mats["text"], (x, y, z)),
           text(sub, size * 0.65, mats["text_dim"], (x, y, z - size * 1.3), bold=False),
           box((size * 2.8, size * 0.02, size * 0.06), (x + size * 1.4, y, z - size * 0.3), mats["rule"]),
           leader(start, anchor, size * 0.025, mats["text"])]
    pop_in(grp, frame_in)
    return grp


def callout_cam(cam, frame, title, sub, anchor, x, y, frame_in, start, mats, dist=20.0):
    """Camera-relative callout for a near-still camera: (x, y) in 'Shot A units'
    (5 m from the lens, about +-2.6 wide at 30 mm), placed `dist` m out using the camera
    matrix at `frame`. Text copies the camera rotation."""
    s = bpy.context.scene
    s.frame_set(frame)
    bpy.context.view_layer.update()
    cm = cam.matrix_world.copy()
    k = dist / 5.0

    def pt(px, py):
        return cm @ mathutils.Vector((px * k, py * k, -dist))

    grp = [text(title, 0.26 * k, mats["text"], pt(x, y), face_camera=cam),
           text(sub, 0.17 * k, mats["text_dim"], pt(x, y - 0.34), bold=False, face_camera=cam)]
    rule = box((0.72 * k, 0.006 * k, 0.016 * k), pt(x + 0.36, y - 0.08), mats["rule"])
    rule.constraints.new("COPY_ROTATION").target = cam
    grp += [rule, leader(pt(*start), anchor, 0.006 * k, mats["text"])]
    pop_in(grp, frame_in)
    return grp


# ---------- checks + output ----------
def check_in_frame(checks, margin=0.03):
    """checks = [(text object, (frame, ...)), ...]. Prints FRAMECHECK and returns the problems:
    every bounding-box corner must sit inside the frame minus `margin`, in front of the camera."""
    s = bpy.context.scene
    problems = []
    for ob, frames in checks:
        for f in frames:
            s.frame_set(f)
            bpy.context.view_layer.update()
            for corner in ob.bound_box:
                x, y, z = world_to_camera_view(s, s.camera, ob.matrix_world @ mathutils.Vector(corner))
                if not (margin < x < 1 - margin and margin < y < 1 - margin and z > 0):
                    problems.append((ob.data.body[:20], f, round(x, 2), round(y, 2)))
    print("FRAMECHECK", problems or "all labels inside the frame")
    return problems


def save_and_still(blend_path, opt, tag):
    """Save the .blend; with --still FRAME also render that frame to stills/ and print RENDERTIME."""
    s = bpy.context.scene
    blend_path = Path(blend_path)
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
    print("saved", blend_path)
    if "still" in opt:
        f = int(opt["still"])
        s.frame_set(f)
        d = blend_path.parent / "stills"
        d.mkdir(exist_ok=True)
        s.render.filepath = str(d / f"{tag}_f{f:03d}_{s.render.resolution_percentage}pct_{s.cycles.samples}s.png")
        t0 = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"RENDERTIME {time.time() - t0:.1f}s")
        print("still", s.render.filepath)
