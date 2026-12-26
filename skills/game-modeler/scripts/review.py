"""Review sheet for a finished or half-finished model. Shows the shapes without the paint that hides them.

  Blender -b -P review.py -- model.glb|model.blend sheet.png [focus=x,y,z,r] [three=35] [compare=old_sheet.png]

Top row:    three-quarter, side, focus close-up, back
Bottom row: clay three-quarter, silhouette side, silhouette three-quarter, grey thumbnail (how it reads far away)
focus = centre and radius of the face or focal point; default is the front of the model. Front is -Y.
UV, material and size warnings are only given for a GLB. A .blend must hold only the model: no backdrop or floor. Prints CHECK lines; every WARN needs a fix or a reason.
"""
import bpy, bmesh, sys, os, math, tempfile
import numpy as np
from mathutils import Vector as V

A = sys.argv[sys.argv.index("--") + 1:]; src, out = os.path.abspath(A[0]), os.path.abspath(A[1]); opt = dict(a.split("=", 1) for a in A[2:])
if src.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=src)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src)
sc = bpy.context.scene
for o in list(sc.objects):
    if o.type in ("LIGHT", "CAMERA"): bpy.data.objects.remove(o)
obs = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and not o.name.startswith("_") and max(o.dimensions) < 60]
if not obs: sys.exit("no visible meshes")
bpy.context.view_layer.update()

# ---- checks
P = []; total = 0; final = not src.endswith(".blend")
for o in obs:
    M = o.matrix_world; bm = bmesh.new(); bm.from_mesh(o.data); n = sum(len(f.verts) - 2 for f in bm.faces); total += n; P += [M @ v.co for v in bm.verts]
    zero = sum(f.calc_area() < 1e-9 for f in bm.faces); flags = []
    if final and n > 20000: flags.append("over 20k tris in one mesh, split it")
    if zero: flags.append(f"{zero} zero-area faces")
    if final and not o.data.uv_layers: flags.append("no UVs")
    if final and not o.data.materials: flags.append("no material")
    if M.determinant() < 0: flags.append("negative scale")
    print("CHECK", o.name, "tris", n, "WARN " + "; ".join(flags) if flags else "ok"); bm.free()
P = np.array([p[:] for p in P]); lo, hi = P.min(0), P.max(0); C = V((lo + hi) / 2); R = float(np.linalg.norm(P - np.array(C), axis=1).max())
print("CHECK total tris", total, "size", (hi - lo).round(2).tolist(), "lowest z", round(float(lo[2]), 3))
dg = bpy.context.evaluated_depsgraph_get(); hits = back = 0
for ay in range(0, 360, 30):                    # faces seen from behind vanish in Roblox
    for h in (-.1, .5):
        d = V((math.sin(math.radians(ay)), -math.cos(math.radians(ay)), h)).normalized(); s = d.cross(V((0, 0, 1))).normalized(); u = s.cross(d)
        for i in np.linspace(-1, 1, 28):
            for j in np.linspace(-1, 1, 28):
                ok, _, nn, _, ob, _ = sc.ray_cast(dg, C + d * R * 3 + s * i * R + u * j * R, -d)
                if ok and ob.name in {x.name for x in obs}: hits += 1; back += nn.dot(d) < -.02
print("CHECK inside-out faces seen", f"{back}/{hits}", "WARN flip normals or add thickness" if back > hits * .004 else "ok")

# ---- stage
w = sc.world = bpy.data.worlds.new("_w"); w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
def mat(name, rgb, emit=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree
    if emit: t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*rgb, 1); t.links.new(e.outputs[0], t.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    else: b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = .85
    return m
clay, black = mat("_clay", (.42, .40, .38)), mat("_black", (0, 0, 0), True)
bpy.ops.mesh.primitive_plane_add(size=R * 60, location=(C.x, C.y, lo[2] - .002)); floor = bpy.context.object; floor.name = "_floor"; floor.data.materials.append(mat("_floor", (.16, .17, .19)))
for loc, e, s, c in (((-1.6, -2.0, 2.2), 95, .9, (1, .94, .84)), ((2.2, -1.4, .9), 22, 1.6, (.72, .82, 1)), ((1.0, 2.2, 1.8), 75, .9, (.82, .92, 1))):
    l = bpy.data.lights.new("_l", "AREA"); l.energy = e * R * R; l.size = s * R; l.color = c; o = bpy.data.objects.new("_l", l); o.location = C + V(loc) * R; o.rotation_euler = (C - o.location).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
cam = bpy.data.objects.new("_c", bpy.data.cameras.new("_c")); cam.data.lens = 60; cam.data.clip_end = 5000; sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 32; W, H = 640, 520; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, 100; sc.render.image_settings.file_format = "PNG"; sc.render.film_transparent = False
if "focus" in opt: x, y, z, r = map(float, opt["focus"].split(",")); F, FR = V((x, y, z)), r
else: q = P[P[:, 1] < lo[1] + (hi[1] - lo[1]) * .28]; F = V((q.min(0) + q.max(0)) / 2); FR = float(np.linalg.norm((q.max(0) - q.min(0))) / 2)
T = float(opt.get("three", 35)); tmp = tempfile.mkdtemp()
def shot(name, az, el, tgt, r, mode="full"):
    a, e = math.radians(az), math.radians(el); d = V((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); side = (-d).cross(V((0, 0, 1))).normalized(); up = side.cross(-d); hw, hh = 18 / 60 * .92, 18 / 60 * H / W * .92
    if r is None:                               # fit every point of the model exactly
        q = P - np.array(tgt); x, y, z = q @ np.array(side), q @ np.array(up), q @ np.array(d); tgt = tgt + side * float((x.max() + x.min()) / 2) + up * float((y.max() + y.min()) / 2); x = x - (x.max() + x.min()) / 2; y = y - (y.max() + y.min()) / 2; dist = float(np.maximum(z + np.abs(x) / hw, z + np.abs(y) / hh).max())
    else: dist = r / hh
    cam.location = tgt + d * dist
    flat = mode == "sil"; floor.hide_render = flat; bg.inputs[0].default_value = (1, 1, 1, 1) if flat else (.42, .48, .58, 1); bg.inputs[1].default_value = 1 if flat else .5
    sc.view_settings.view_transform = "Standard" if flat else "AgX"; bpy.context.view_layer.material_override = {"full": None, "clay": clay, "sil": black}[mode]
    sc.render.filepath = os.path.join(tmp, name + ".png"); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath); a_ = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a_); return a_.reshape(H, W, 4)
top = [shot("a", T, 18, C, None), shot("b", 90, 6, C, None), shot("c", T * .8, 8, F, FR), shot("d", 215, 22, C, None)]
grey = top[0].copy(); g = grey[..., :3] @ np.array([.2126, .7152, .0722], np.float32); k = 8; g = g[:H // k * k, :W // k * k].reshape(H // k, k, W // k, k).mean((1, 3)); grey[..., :3] = g.repeat(k, 0).repeat(k, 1)[..., None]
e_ = []
for m in {q.material for o in obs for q in o.material_slots if q.material and q.material.node_tree}:      # clay keeps the baked normal map, loses the paint
    for b in m.node_tree.nodes:
        if b.type == "BSDF_PRINCIPLED":
            for k, v in (("Base Color", (.42, .40, .38, 1)), ("Roughness", .8), ("Metallic", 0)):
                for l in list(b.inputs[k].links): e_.append((m.node_tree, l.from_socket, b.inputs[k])); m.node_tree.links.remove(l)
                b.inputs[k].default_value = v
for o in obs:
    if not o.material_slots: o.data.materials.append(clay)
bot = [shot("e", T, 18, C, None), shot("f", 90, 0, C, None, "sil"), shot("g", T, 18, C, None, "sil"), grey]
S = np.concatenate([np.concatenate(bot, 1), np.concatenate(top, 1)], 0)
if "compare" in opt:
    im = bpy.data.images.load(os.path.abspath(opt["compare"])); q = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(im.size[1], im.size[0], 4)[:, :S.shape[1]]
    if q.shape[1] == S.shape[1]: S = np.concatenate([q[-2 * H:], np.ones((12, S.shape[1], 4), np.float32), S], 0)   # new on top, old below
S[..., 3] = 1; im = bpy.data.images.new("_sheet", S.shape[1], S.shape[0]); im.pixels.foreach_set(S.astype(np.float32).ravel()); im.filepath_raw = out; im.file_format = "PNG"; im.save(); print("SHEET", out)
