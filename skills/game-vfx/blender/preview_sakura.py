"""Moving preview of the Sakura effect, before any upload: Blender -b -P preview_sakura.py -- art_dir out.mp4"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector as V, Matrix, Quaternion
ART, OUT = [os.path.abspath(a) for a in sys.argv[sys.argv.index("--") + 1:][:2]]
bpy.ops.wm.open_mainfile(filepath=os.path.join(ART, "sakura.blend")); sc = bpy.context.scene; rng = np.random.default_rng(3)
FPS, LEN, HIT, STOP, R = 24, 5.0, .9, 3.5, 2.3; N = int(FPS * LEN); sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
flower, petal = bpy.data.objects["Blossom"], bpy.data.objects["Petal"]
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
m = bpy.data.materials.new("skin"); m.use_nodes = True; T = m.node_tree; b = T.nodes["Principled BSDF"]; a = T.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; T.links.new(a.outputs[0], b.inputs["Base Color"]); T.links.new(a.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .22; b.inputs["Roughness"].default_value = .5
for o in (flower, petal): o.data.materials.clear(); o.data.materials.append(m)
def glowmat(name):                                             # additive picture; strength and tint come from the object colour
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); n = T.nodes.new; L = T.links.new
    tex = n("ShaderNodeTexImage"); tex.image = bpy.data.images.load(os.path.join(ART, f"vfx_soft_{name}.png")); tex.image.colorspace_settings.name = "Non-Color"; tex.extension = "CLIP"; info = n("ShaderNodeObjectInfo"); mul = n("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L(tex.outputs["Alpha"], mul.inputs[0]); L(info.outputs["Alpha"], mul.inputs[1]); e = n("ShaderNodeEmission"); L(info.outputs["Color"], e.inputs[0]); L(mul.outputs[0], e.inputs[1]); t = n("ShaderNodeBsdfTransparent"); add = n("ShaderNodeAddShader"); L(e.outputs[0], add.inputs[0]); L(t.outputs[0], add.inputs[1]); o = n("ShaderNodeOutputMaterial"); L(add.outputs[0], o.inputs[0]); m.surface_render_method = "BLENDED"; return m
MAT = {k: glowmat(k) for k in ("glow", "star", "ring")}
pm = bpy.data.meshes.new("card"); pm.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)]); uv = pm.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
def card(kind, rgb): o = bpy.data.objects.new(kind, pm.copy()); o.data.materials.append(MAT[kind]); o.color = (*rgb, 0); o.visible_shadow = False; sc.collection.objects.link(o); return o
HOT, MAIN, SOFT = (1, .62, .76), (1, .13, .36), (1, .30, .52)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 34; cam.location = (0, -7.6, 2.9); face = (V((0, 0, 1.25)) - cam.location).to_track_quat("-Z", "Y"); cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = face
bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; gm = bpy.data.materials.new("ground"); gm.use_nodes = True; gb = gm.node_tree.nodes["Principled BSDF"]; gb.inputs["Base Color"].default_value = (.035, .05, .045, 1); gb.inputs["Roughness"].default_value = .9; g.data.materials.append(gm)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.055, .06, .13, 1); bg.inputs[1].default_value = 1
def lamp(kind, loc, e, c, **k): l = bpy.data.lights.new("l", kind); l.energy = e; l.color = c; [setattr(l, a, b) for a, b in k.items()]; o = bpy.data.objects.new("l", l); o.location = loc; sc.collection.objects.link(o); return o
s = lamp("SUN", (0, 0, 5), 1.7, (.85, .9, 1), angle=.2); s.rotation_euler = (.7, .3, .4); pt = lamp("POINT", (0, -.6, 2.6), 0, (1, .4, .62), shadow_soft_size=.8)
def key(o, f, loc=None, rot=None, scale=None, a=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = rot; o.keyframe_insert("rotation_quaternion", frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, "__len__") else (scale,) * 3; o.keyframe_insert("scale", frame=f)
    if a is not None: o.color[3] = a; o.keyframe_insert("color", index=3, frame=f)
edge, wave1, wave2, last = card("ring", MAIN), card("ring", HOT), card("ring", MAIN), card("ring", SOFT); floor, core, beam = card("glow", MAIN), card("glow", SOFT), card("glow", SOFT)
for i, o in enumerate((floor, edge, wave1, wave2, last)): o.location.z = .02 + i * .006
def out(x): return 1 - (1 - min(1, max(0, x))) ** 3
burst = [dict(o=petal.copy(), d=V((math.cos(i * 2.4) * rng.uniform(.5, 1), math.sin(i * 2.4) * rng.uniform(.5, 1), rng.uniform(.1, 1))), v=rng.uniform(1.6, 4.4), ax=V(rng.normal(size=3)).normalized(), sp=rng.uniform(2, 5), s=rng.uniform(.13, .27), ph=rng.uniform(0, 6)) for i in range(84)]
spiral = [dict(o=petal.copy(), k=i / 40, ax=V(rng.normal(size=3)).normalized(), s=rng.uniform(.10, .18), arm=i % 3) for i in range(42)]
stars = [dict(o=card("star", HOT if i % 2 else SOFT), p=V((math.cos(i * 2.4) * rng.uniform(.4, 2.4), math.sin(i * 2.4) * rng.uniform(.4, 1.6), rng.uniform(.3, 2.8))), t=rng.uniform(HIT, STOP + .5), s=rng.uniform(.12, .3)) for i in range(34)]
for x in burst + spiral: sc.collection.objects.link(x["o"])
for f in range(1, N + 1):
    t = (f - 1) / FPS; u = t - HIT; e = t - STOP
    hold = ss(0, .25, t) * (1 - ss(STOP, STOP + .8, t)); key(edge, f, scale=R / .84, a=.9 * hold * (1 if u < 0 else .45)); key(floor, f, scale=R * 1.5, a=(.22 + .5 * math.exp(-max(0, u) * 1.6) * (u >= 0)) * hold)
    key(wave1, f, scale=max(.01, R * 2 * out(u / .8)) / .84, a=1.5 * (1 - ss(0, .8, u)) * (u >= 0)); key(wave2, f, scale=max(.01, R * 1.6 * out((u - .15) / 1.1)) / .84, a=1.1 * (1 - ss(.15, 1.25, u)) * (u >= .15)); key(last, f, scale=max(.01, R * 1.7 * out(e / 1)) / .84, a=.9 * (1 - ss(0, 1, e)) * (e >= 0))
    key(core, f, loc=(0, .5, 1.45), rot=face, scale=1.2 + 1.4 * out(u / .4), a=(.25 * ss(0, HIT, t) if u < 0 else .25 + .75 * math.exp(-u * 3)) * hold); key(beam, f, loc=(0, .6, 2.6), rot=face, scale=(.75 * (1 - .5 * ss(0, 1, u)), 6, 1), a=1.1 * ss(0, .06, u) * (1 - ss(.1, 1.1, u)))
    pt.data.energy = 25 * hold + 420 * (u >= 0) * math.exp(-max(0, u) * 2.6); pt.data.keyframe_insert("energy", frame=f)
    x = min(1, max(0, (u + .08) / .55)); back = 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2; leave = ss(0, 1.1, e)                        # opens with a small overshoot, leaves by drifting up
    q = Quaternion((1, 0, 0), .42) @ Quaternion((0, 0, 1), (1 - out(x)) * -1.6 + max(0, u) * .16); key(flower, f, loc=(leave * .7, 0, 1.15 + .05 * math.sin(t * 1.8) + leave * 1.0), rot=q, scale=max(.001, back * 1.12 * (1 - leave)) if x > 0 else .001)
    for p in burst:
        if u < 0: key(p["o"], f, loc=(0, 0, -5), scale=.001); continue
        go = p["v"] * (1 - math.exp(-1.7 * u)) / 1.7; wind = V((.42, .1, -.16)) * u ** 1.4; sway = V((math.sin(u * 2 + p["ph"]), 0, math.cos(u * 1.6 + p["ph"]))) * .10 * min(1, u); loc = V((0, 0, 1.15)) + p["d"] * go * 1.25 + wind + sway; loc.z = max(.06, loc.z)
        key(p["o"], f, loc=loc, rot=Quaternion(p["ax"], p["ph"] + p["sp"] * u * .7), scale=p["s"] * ss(0, .15, u) * (1 - ss(2.9, 4, u)) + .0005)
    for p in spiral:                                                       # petals climb in three arms round the flower
        z = u * .62 - p["k"] * 1.25; a = z * 5.2 + p["arm"] * math.tau / 3; rr = 1.75 - .35 * z; vis = ss(0, .25, z) * (1 - ss(1.0, 1.5, z)) if u > 0 else 0
        key(p["o"], f, loc=(math.cos(a) * rr, math.sin(a) * rr, .15 + max(0, z) * 2.1), rot=Quaternion(p["ax"], t * 2.6 + p["k"] * 9), scale=p["s"] * vis + .0005)
    for p in stars: z = t - p["t"]; key(p["o"], f, loc=p["p"] + V((.1 * z, 0, .12 * z)), rot=face @ Quaternion((0, 0, 1), z * .5), scale=p["s"] * (.6 + .4 * ss(0, .3, z)), a=1.4 * ss(0, .25, z) * (1 - ss(.3, .8, z)))
petal.hide_render = True
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 24; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .35; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1280, 720
im = sc.render.image_settings; im.media_type = "VIDEO"; im.file_format = "FFMPEG"; sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"; sc.render.ffmpeg.constant_rate_factor = "HIGH"; sc.render.filepath = OUT; sc.render.use_file_extension = False
bpy.ops.render.render(animation=True); print("CHECK video", os.path.getsize(OUT))
