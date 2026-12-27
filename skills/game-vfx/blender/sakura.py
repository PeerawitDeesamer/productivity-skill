"""Sakura shapes for game-vfx: Blender -b -P sakura.py -- out_dir
Blossom = petals, centre and stamens fused into ONE skin (voxel union, smoothed). Petal = one closed curved sheet.
Writes sakura.blend and sakura_sheet.png. 1 unit = petal length; Z up."""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector as V, Matrix
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(OUT, exist_ok=True)
VOXEL, TRIS = .007, 19500
DEEP, MID, PALE, GOLD = [np.array(c) / 255 for c in ((226, 58, 118), (255, 132, 176), (255, 208, 224), (255, 190, 82))]
rng = np.random.default_rng(4)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mesh(name, v, f):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(p) for p in v], [], f); o = bpy.data.objects.new(name, m); sc.collection.objects.link(o)
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(m); b.free(); return o
def pts(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def paint(o, rgb):
    c = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c.data.foreach_set("color", np.c_[lin(np.clip(rgb, 0, 1)), np.ones(len(rgb))].astype(np.float32).ravel()); o.data.shade_smooth()
def apply(o, kind, **k):
    m = o.modifiers.new(kind, kind); [setattr(m, a, b) for a, b in k.items()]
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)

# ---------- blossom: height field in polar form, so five petals are one surface from the start
tilt = rng.uniform(-.05, .05, 5); K = math.tau / 5
def petal_coord(th): i = np.floor(th / K).astype(int) % 5; f = (th % K) / K * 2 - 1; return i, f          # f: -1..1 across a petal
def outline(f):
    s = np.abs(f); return (.17 + .83 * np.clip(1 - s ** 4.2, 0, 1) ** .5) * (1 - .13 * np.exp(-(s / .15) ** 1.8))
def height(th, r):
    i, f = petal_coord(th); w = ss(.12, .5, r)
    return .58 * r ** 1.25 - .20 * r ** 3 + w * (tilt[i] * r + .075 * f + .10 * f * f * r) + .012 * np.sin(f * 9 + i) * ss(.6, 1, r) + .0035 * np.cos(f * 34) * ss(.15, .4, r) * (1 - ss(.75, .98, r))
nt, nu = 720, 90; th = np.arange(nt) / nt * math.tau; u = np.linspace(0, 1, nu + 1)[1:]
T, U = np.meshgrid(th, u); _, F = petal_coord(T); R = outline(F) * U; Z = height(T, R); thick = .019 * np.sqrt(np.clip(1 - U ** 24, .12, 1)) + .012 * (1 - ss(0, .3, R))
top = np.stack([R * np.cos(T), R * np.sin(T), Z + thick], -1).reshape(-1, 3); bot = np.stack([R * np.cos(T), R * np.sin(T), Z - thick], -1).reshape(-1, 3)
n = len(top); v = np.r_[top, bot, [[0, 0, .03]], [[0, 0, -.03]]]; f = []
for a in range(nu - 1):
    for b in range(nt): p, q, r_, s_ = a * nt + b, a * nt + (b + 1) % nt, (a + 1) * nt + (b + 1) % nt, (a + 1) * nt + b; f += [(p, s_, r_, q), (n + p, n + q, n + r_, n + s_)]
f += [(2 * n, b, (b + 1) % nt) for b in range(nt)] + [(2 * n + 1, n + (b + 1) % nt, n + b) for b in range(nt)]
e = (nu - 1) * nt; f += [(e + b, n + e + b, n + e + (b + 1) % nt, e + (b + 1) % nt) for b in range(nt)]
flower = mesh("Blossom", v, f)
# stamens grow out of the centre: wide foot, thin neck, round tip
def tube(path, rad, k=14):
    v, f = [], []
    for i, p in enumerate(path):
        d = (V(path[min(i + 1, len(path) - 1)]) - V(path[max(i - 1, 0)])).normalized(); x = d.orthogonal().normalized(); y = d.cross(x)
        v += [V(p) + (x * math.cos(j / k * math.tau) + y * math.sin(j / k * math.tau)) * rad[i] for j in range(k)]
    for i in range(len(path) - 1): f += [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for j in range(k)]
    return v, f + [tuple(range(k))[::-1], tuple(range((len(path) - 1) * k, len(path) * k))]
parts, tips, paths = [flower], [], []
for i in range(21):
    a = i * 2.39996 + rng.uniform(-.12, .12); reach = .17 + .23 * math.sqrt(i / 21) + rng.uniform(-.02, .02); hi = .50 - .5 * reach + rng.uniform(-.02, .03); t = np.linspace(0, 1, 16)
    out = .03 + (reach - .03) * t ** 1.4; path = np.c_[np.cos(a) * out, np.sin(a) * out, .02 + hi * t ** .8]
    ball = np.exp(-((t - .95) / .055) ** 2); rad = .040 * np.exp(-t * 7) + .0175 + .020 * ball; rad[-1] = .014
    parts.append(mesh("s", *tube(path, rad))); tips.append(path[-2]); paths.append(path)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.105, segments=48, ring_count=24, location=(0, 0, .045)); dome = bpy.context.object; dome.scale.z = .75; bpy.ops.object.transform_apply(location=False, rotation=False); parts.append(dome)
bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in parts]; bpy.context.view_layer.objects.active = flower; bpy.ops.object.join()
apply(flower, "REMESH", mode="VOXEL", voxel_size=VOXEL, adaptivity=0)
apply(flower, "SMOOTH", factor=.5, iterations=4)
q = pts(flower); g = flower.vertex_groups.new(name="petals"); rr = np.hypot(q[:, 0], q[:, 1]); far = q[:, 2] - height(np.arctan2(q[:, 1], q[:, 0]) % math.tau, rr)
g.add(np.nonzero((far < .035) & (rr > .16))[0].tolist(), 1, "REPLACE"); apply(flower, "SMOOTH", factor=.5, iterations=26, vertex_group="petals")   # petals only: thin stamens would melt
b = bmesh.new(); b.from_mesh(flower.data); left = set(b.verts); groups = []                              # drop hidden air pockets left by the union
while left:
    st_ = [left.pop()]; g = list(st_)
    while st_:
        for e in st_.pop().link_edges:
            for w_ in e.verts:
                if w_ in left: left.discard(w_); st_.append(w_); g.append(w_)
    groups.append(g)
groups.sort(key=len); print("CHECK pockets removed:", [len(g) for g in groups[:-1]]); [bmesh.ops.delete(b, geom=g, context="VERTS") for g in groups[:-1]]; assert all(len(g) < 60 for g in groups[:-1]), "a stamen broke off: make it thicker"; b.to_mesh(flower.data); b.free()
apply(flower, "TRIANGULATE"); apply(flower, "DECIMATE", ratio=min(1, TRIS / len(flower.data.polygons)))
p = pts(flower); r = np.hypot(p[:, 0], p[:, 1]); a = np.arctan2(p[:, 1], p[:, 0]) % math.tau; i, ff = petal_coord(a); rel = r / outline(ff)
def mix(a, b, t): return a + (b - a) * t[:, None]
c = mix(mix(np.tile(DEEP, (len(p), 1)), MID, ss(.10, .45, r)), PALE, ss(.35, 1.02, rel) * .95)
c = mix(c, DEEP, (.5 + .5 * np.cos(ff * 34)) ** 3 * ss(.16, .3, r) * (1 - ss(.35, .85, r)) * .38)     # veins that fade out
lift = p[:, 2] - height(a, r); st = ss(.03, .10, lift)                                                 # how far above the petals = stamen
near = np.min(np.linalg.norm(p[:, None] - np.array(tips)[None], axis=2), 1)
c = mix(c, mix(np.tile(MID, (len(p), 1)), PALE, ss(.06, .25, lift)), st); c = mix(c, GOLD, 1 - ss(.028, .062, near)); paint(flower, c)

# ---------- loose petal: one closed sheet, foot at the origin, tip up, notch at the tip
nx, ny = 18, 30; y = np.linspace(0, 1, ny); x = np.linspace(-1, 1, nx); X, Y = np.meshgrid(x, y)
half = .40 * np.clip(Y, .004, 1) ** .62 * np.sqrt(np.clip(1 - Y ** 7, .02, 1)); tipcut = .11 * np.exp(-(np.abs(X) / .3) ** 1.8) * ss(.5, 1, Y); PX = X * half; PZ = Y * (1 - .05 * X ** 2) - tipcut
bend = .30 * (Y - .5) ** 2 + .24 * PX ** 2 / .15 * .35 + .035 * X * Y + .004 * np.cos(X * 14) * ss(.1, .3, Y) * (1 - ss(.7, .95, Y)); th_ = .020 * np.sqrt(np.clip(1 - np.abs(X) ** 6, 0, 1)) * np.sqrt(np.clip(1 - np.abs(Y * 2 - 1) ** 8, 0, 1))
A = np.stack([PX, bend + th_, PZ], -1).reshape(-1, 3); B = np.stack([PX, bend - th_, PZ], -1).reshape(-1, 3); m = len(A); f = []
for j in range(ny - 1):
    for k in range(nx - 1): q = j * nx + k; f += [(q, q + 1, q + nx + 1, q + nx), (m + q, m + q + nx, m + q + nx + 1, m + q + 1)]
petal = mesh("Petal", np.r_[A, B], f); p = pts(petal); c = mix(mix(np.tile(DEEP, (len(p), 1)), MID, ss(0, .35, p[:, 2])), PALE, ss(.25, 1, p[:, 2])); paint(petal, c)

for o in (flower, petal):
    b = bmesh.new(); b.from_mesh(o.data); open_ = sum(not e.is_manifold for e in b.edges); seen, isl = set(), 0
    for v0 in b.verts:
        if v0 in seen: continue
        isl += 1; st_ = [v0]
        while st_: w = st_.pop(); (w in seen) or (seen.add(w), st_.extend(e.other_vert(w) for e in w.link_edges))
    print(f"CHECK {o.name}: {sum(len(x.verts) - 2 for x in b.faces)} tris, {isl} piece(s), {open_} open edges"); b.free()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "sakura.blend"))

# ---------- sheet: beauty, side, top, clay close-up
def mat(name, clay=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree; b = N.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .55
    if clay: b.inputs["Base Color"].default_value = (.5, .5, .5, 1)
    else: a = N.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; N.links.new(a.outputs[0], b.inputs["Base Color"]); b.inputs["Subsurface Weight"].default_value = .15; b.inputs["Subsurface Radius"].default_value = (.1, .04, .05)
    return m
col, clay = mat("c"), mat("clay", True)
for o in (flower, petal): o.data.materials.clear(); o.data.materials.append(col)
petal.hide_render = True; extra = []
for i in range(30):
    a = i * 2.39996; q = petal.copy(); q.hide_render = False; sc.collection.objects.link(q); extra.append(q); rr = 1.45 + .5 * ((i * 7) % 10) / 10; s = rng.uniform(.2, .36)
    q.matrix_world = Matrix.Translation((math.cos(a) * rr, math.sin(a) * rr, rng.uniform(-.7, .9))) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, V(rng.normal(size=3)).normalized()) @ Matrix.Scale(s, 4)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .11, .15, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.6
def sun(rot, e, c): l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = .3; o = bpy.data.objects.new("l", l); o.rotation_euler = rot; sc.collection.objects.link(o)
sun((.6, .35, .4), 2.6, (1, .96, .92)); sun((-1.1, .3, 2.6), 1.1, (.75, .8, 1))
sc.render.engine = "CYCLES"; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
try: pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = "GPU"
except Exception as ex: print("cpu", ex)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; W, H = 800, 560; sc.render.resolution_x, sc.render.resolution_y = W, H
def shot(pos, at, lens, name):
    cam.location = pos; cam.rotation_euler = (V(at) - V(pos)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; sc.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath + ".png"); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); os.remove(sc.render.filepath + ".png"); return a.reshape(H, W, 4)
s1 = shot((0, -5.2, 3.6), (0, 0, .1), 42, "a"); [setattr(q, "hide_render", True) for q in extra]
s2 = shot((0, -.01, 5.6), (0, 0, 0), 60, "b"); s3 = shot((0, -5, .9), (0, 0, .2), 60, "c"); flower.data.materials[0] = clay; s4 = shot((.5, -1.7, 1.35), (0, 0, .2), 60, "d")
S = np.concatenate([np.concatenate([s3, s4], 1), np.concatenate([s1, s2], 1)], 0); im = bpy.data.images.new("sheet", W * 2, H * 2); im.pixels.foreach_set(S.ravel()); im.filepath_raw = os.path.join(OUT, "sakura_sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET done")
