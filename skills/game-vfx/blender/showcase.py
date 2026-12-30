"""Showcase look for game-vfx: ornate relics that break, solid boiling flames with outlines, lightning that crawls on surfaces.
    import showcase as sc; sc.reset(); sc.ramp(OUT, "Name", {"trim": [...], "body": [...], "cut": [...], "arc": [...]})
Colour = one small gradient picture per theme. Every vertex stores (heat 0..1, row) as its UV, so nothing is baked and a new
theme is a new picture on the same meshes. Relics stand in the XZ plane and face -Y. 1 unit = about 1/10 of the damage radius.
  hoop, relief, word         closed, bevelled building pieces      star, gear, oval, arch    outlines for relief
  paint(o, row, lo, hi)      heat between lo and hi, mottled        join(list, name)          one object
  shatter(o, n)              pieces with glowing cut faces          crawl(o, n)               lightning lying on a surface
  boil(name, frames)         looping solid flames, outline inside   swirl(name)                solid ribbon to spin as a vortex        fissure(name)             glowing ground cracks
  blade(name)               long tapered streak
  export(path)               one .glb for the whole kit            dome()                    black shell that hides the sky
  check(o)                   prints tris and open edges"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector as V, Matrix, noise
from mathutils.bvhtree import BVHTree
TAU = math.tau; ROWS, MAT = {}, {}
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True); ROWS.clear(); MAT.clear()
def mesh(name, verts, faces):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
# ---------------------------------------------------------------- colour
def ramp(out, name, rows):
    """rows = {row: [(position 0..1, (r, g, b) 0..255), ...]}. Saves <name>_Ramp.png and makes the two materials: 'lit' (metal, stone) and 'glow' (unlit)."""
    W, H = 256, 16 * len(rows); a = np.ones((H, W, 4), np.float32); x = np.linspace(0, 1, W)
    for i, (k, stops) in enumerate(rows.items()):
        ROWS[k] = (i + .5) / len(rows); p = [s[0] for s in stops]
        for c in range(3): a[i * 16:(i + 1) * 16, :, c] = np.interp(x, p, [s[1][c] / 255 for s in stops])
    im = bpy.data.images.new(name + "_Ramp", W, H); im.pixels.foreach_set(a.ravel()); im.filepath_raw = os.path.join(out, name + "_Ramp.png"); im.file_format = "PNG"; im.save(); im.pack()
    for kind in ("lit", "glow"):
        m = bpy.data.materials.new(f"{name}_{kind}"); m.use_nodes = True; m.use_backface_culling = True; t = m.node_tree; b = t.nodes["Principled BSDF"]; q = t.nodes.new("ShaderNodeTexImage"); q.image = im; q.extension = "EXTEND"
        t.links.new(q.outputs[0], b.inputs["Emission Color"])
        if kind == "lit": t.links.new(q.outputs[0], b.inputs["Base Color"]); b.inputs["Metallic"].default_value = .5; b.inputs["Roughness"].default_value = .38; b.inputs["Emission Strength"].default_value = .20
        else: b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0; b.inputs["Emission Strength"].default_value = 1
        MAT[kind] = m
def uv(o, heat, row):
    """heat: one number or one per vertex"""
    me = o.data; l = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap"); i = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", i)
    h = np.clip(np.broadcast_to(heat, len(me.vertices)), .01, .99)[i]; l.data.foreach_set("uv", np.stack([h, np.full(len(i), ROWS[row])], 1).astype(np.float32).ravel()); return o
def fbm(P, f, seed=0): return np.array([noise.fractal(V(p) * f + V((seed * 7.3, seed * 3.1, seed)), 1., 2., 3) for p in P])
def pts(o): p = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", p); return p.reshape(-1, 3)
def paint(o, row, lo=.2, hi=.8, f=2.5, seed=0): return uv(o, lo + (hi - lo) * np.clip(.5 + .75 * fbm(pts(o), f, seed), 0, 1), row)
# ---------------------------------------------------------------- building pieces (closed, bevelled, facing -Y)
def hoop(r, w, d, bevel=.03, a0=0., a1=TAU, seg=None, y=0.):
    """ring or arc: middle radius r, width w, depth d. Angles are clockwise from the top, like a clock."""
    full = a1 - a0 > TAU - 1e-4; seg = seg or max(6, int((a1 - a0) * r * 9)); b = min(bevel, w * .45, d * .45); w, d = w / 2, d / 2
    prof = [(-w + b, -d), (w - b, -d), (w, -d + b), (w, d - b), (w - b, d), (-w + b, d), (-w, d - b), (-w, -d + b)]; n = seg if full else seg + 1; v, f = [], []
    for i in range(n): a = a0 + (a1 - a0) * i / seg; v += [(math.sin(a) * (r + p), y + q, math.cos(a) * (r + p)) for p, q in prof]
    for i in range(seg):
        for j in range(8): k = (j + 1) % 8; m = (i + 1) % n; f.append((i * 8 + j, m * 8 + j, m * 8 + k, i * 8 + k))
    if not full: f += [tuple(range(8)), tuple(range((n - 1) * 8 + 7, (n - 1) * 8 - 1, -1))]
    return tidy(mesh("hoop", v, f))
def tidy(o, weld=1e-4):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=weld); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-5); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def leaks(o): b = bmesh.new(); b.from_mesh(o.data); n = sum(not e.is_manifold for e in b.edges); b.free(); return n
def _solid(o, y, last=True):
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = bpy.data.objects.new("relief", me); bpy.context.scene.collection.objects.link(q); bpy.data.objects.remove(o)
    me.transform(Matrix.Translation((0, y, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")); raw = me.copy(); tidy(q)
    for k in (5e-4, 1.5e-3, 3e-3, 5e-3):                                                             # letters come with near-double points: weld harder only when needed
        if leaks(q): q.data = raw.copy(); tidy(q, k)
    if last and leaks(q): q.data = raw.copy(); m = q.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .012; bpy.context.view_layer.update(); q.data = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); tidy(q); print("REMESHED one part, open edges now", leaks(q))
    return q
def relief(loops, d=.1, bevel=.02, y=0.):
    """flat outline(s) [(x, z), ...] pulled into a bevelled solid; a loop inside another is a hole"""
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = max(.001, d / 2 - bevel); c.bevel_depth = bevel; c.bevel_resolution = 0; c.offset = -bevel
    for L in loops: s = c.splines.new("POLY"); s.points.add(len(L) - 1); s.use_cyclic_u = True; [setattr(p, "co", (*q, 0, 1)) for p, q in zip(s.points, L)]
    o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o); return _solid(o, y)
def word(text, size, d=.08, bevel=.012, y=0., font="/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf"):
    c = bpy.data.curves.new("w", "FONT"); c.body = text; c.size = size; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = d / 2 - bevel; c.bevel_depth = bevel; c.bevel_resolution = 0; c.resolution_u = 3
    if os.path.exists(font): c.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new("w", c); bpy.context.scene.collection.objects.link(o); q = _solid(o, y, bevel == 0)
    if leaks(q): bpy.data.objects.remove(q); return word(text, size, d, 0, y, font)                    # some letters only close without a bevel
    return q
def star(n, r, inner=.35, turn=0.): return [(math.sin(turn + i * math.pi / n) * r * (inner if i % 2 else 1), math.cos(turn + i * math.pi / n) * r * (inner if i % 2 else 1)) for i in range(2 * n)]
def oval(rx, rz, n=28): return [(math.sin(i / n * TAU) * rx, math.cos(i / n * TAU) * rz) for i in range(n)]
def gear(n, r, tooth=.14): return [(math.sin((i + k) / n * TAU) * r * q, math.cos((i + k) / n * TAU) * r * q) for i in range(n) for k, q in ((-.30, 1 - tooth), (-.18, 1), (.18, 1), (.30, 1 - tooth))]
def arch(w, h, n=9):
    """pointed gothic arch standing on z = 0"""
    side = [(w / 2 * math.cos(i / n * math.pi / 2) ** .8, h * (.45 + .55 * math.sin(i / n * math.pi / 2))) for i in range(n)]; return [(-w / 2, 0), (w / 2, 0)] + side + [(0, h)] + [(-x, z) for x, z in side[::-1]]
def place(o, x=0., z=0., turn=0., scale=1., y=0.): o.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Scale(scale, 4)); return o
def around(o, r, a, **k): return place(o, math.sin(a) * r, math.cos(a) * r, a, **k)
def join(obs, name, kind="lit"):
    b = bmesh.new()
    for o in obs: b.from_mesh(o.data)
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); [bpy.data.objects.remove(o) for o in obs]; return finish(me, name, kind)
def finish(me, name, kind, sharp=35):
    me.materials.clear(); me.materials.append(MAT[kind]); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
# ---------------------------------------------------------------- breaking
def hull(b, c, r):
    for k in range(8):                                                                                 # flat corners can confuse the hull: nudge the points and try again
        b.clear(); [b.verts.new(x + V(r.normal(0, 1e-3 * k, 3))) for x in c]; bmesh.ops.remove_doubles(b, verts=b.verts, dist=2e-3); bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        if all(e.is_manifold for e in b.edges): return
def split(v, f, longest):
    """halve long edges of a closed triangle mesh; neighbours share the new points, so it stays closed"""
    for _ in range(8):
        mid, g = {}, []
        def m(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid and (v[a] - v[b]).length > longest: mid[k] = len(v); v.append((v[a] + v[b]) / 2)
            return mid.get(k)
        for a, b, c in f:
            for _ in range(3):                                                                         # turn it until the split edges come first
                x, y, z = m(a, b), m(b, c), m(c, a)
                if (x is not None or (y is None and z is None)) and not (x is not None and y is None and z is not None): break
                a, b, c = b, c, a
            if x is None: g.append((a, b, c))
            elif y is None: g += [(a, x, c), (x, b, c)]
            elif z is None: g += [(x, b, y), (a, x, y), (a, y, c)]
            else: g += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
        f = g
        if not mid: break
    return v, f
def shatter(o, n, seed=1, jag=.10, row="cut", least=.0006, sites=None, impact=None):
    """cut one finished model into about n pieces along jagged walls. Each piece: origin at its own middle, cut faces painted with `row`.
    impact = (x, y, z) where the blow lands: small chips there, big slabs far away. Returns pieces, biggest first."""
    if leaks(o): raise ValueError(f"{o.name} has {leaks(o)} open edges: every part must be closed before breaking")
    r = np.random.default_rng(seed); P = pts(o); lo, hi = P.min(0) - .4, P.max(0) + .4
    if sites is None:                                                                                  # spread evenly over the surface: farthest of a few random points each time
        sites = [P[r.integers(len(P))]]
        while len(sites) < n: c = P[r.integers(len(P), size=24)]; d = np.min(np.linalg.norm(c[:, None] - np.array(sites)[None], axis=2), 1) / (1 if impact is None else .5 + np.linalg.norm(c - np.array(impact), axis=1)); sites.append(c[np.argsort(d)[r.integers(12, 24)]])
    S = np.array(sites, float); out = []
    for i, s in enumerate(S):
        b = bmesh.new(); bmesh.ops.create_cube(b, size=1, matrix=Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*(hi - lo), 1)))
        for j in np.argsort(np.linalg.norm(S - s, axis=1))[1:28]:
            bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(s + S[j]) / 2, plane_no=S[j] - s, clear_outer=True); c = [v.co.copy() for v in b.verts]
            b.free(); b = bmesh.new(); hull(b, c, r)
        bmesh.ops.triangulate(b, faces=b.faces); b.verts.index_update(); v, f = split([x.co.copy() for x in b.verts], [[x.index for x in q.verts] for q in b.faces], jag * 3.2)
        v = [x + noise.noise_vector(x * (.45 / jag)) * jag for x in v]                                 # same wobble for both neighbours: the walls still fit
        me = bpy.data.meshes.new("cell"); me.from_pydata([tuple(x) for x in v], [], f); b.clear(); b.from_mesh(me)
        bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); cell = bpy.data.objects.new("cell", me); bpy.context.scene.collection.objects.link(cell); uv(cell, .5 + .45 * fbm(pts(cell), 3, 5), row)
        p = o.copy(); p.data = o.data.copy(); bpy.context.scene.collection.objects.link(p); m = p.modifiers.new("b", "BOOLEAN"); m.operation = "INTERSECT"; m.object = cell; m.solver = "MANIFOLD"
        bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(p.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(p); bpy.data.objects.remove(cell)
        b = bmesh.new(); b.from_mesh(me); vol = abs(b.calc_volume()) if b.faces else 0; b.free()
        if vol < least: continue
        c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); mid = (c.min(0) + c.max(0)) / 2; me.transform(Matrix.Translation(-V(mid))); k = o.data.materials[0]
        q = finish(me, f"{o.name}_{i:02d}", "lit"); q.data.materials[0] = k; q.location = mid; q["volume"] = vol; out.append(q)
    out.sort(key=lambda q: -q["volume"]); return out
# ---------------------------------------------------------------- lightning
def strip(paths, name, row="arc", kind="glow"):
    """paths = [(points, half width)] -> thin three-sided needles in one mesh, hot in the middle, cool at the tips"""
    v, f, h = [], [], []
    for P, w in paths:
        P = [V(p) for p in P]; n = len(P)
        if n < 3: continue
        s = len(v)
        for i, p in enumerate(P):
            t = (P[min(n - 1, i + 1)] - P[max(0, i - 1)]).normalized(); a = t.orthogonal().normalized(); b = t.cross(a); k = w * max(.06, math.sin(math.pi * min(1, .12 + i / (n - 1) * .88)) ** .7)
            v += [p + (a * math.cos(q) + b * math.sin(q)) * k for q in (0, TAU / 3, 2 * TAU / 3)]; h += [min(1, k / w)] * 3
        for i in range(n - 1): f += [(s + i * 3 + j, s + i * 3 + (j + 1) % 3, s + i * 3 + 3 + (j + 1) % 3, s + i * 3 + 3 + j) for j in range(3)]
        f += [(s + 2, s + 1, s), (s + n * 3 - 3, s + n * 3 - 2, s + n * 3 - 1)]
    o = tidy(mesh(name, v, f), 1e-6); me = o.data; hh = np.array(h) if len(me.vertices) == len(h) else np.full(len(me.vertices), .8); uv(o, hh, row); me.materials.append(MAT[kind]); return o
def crawl(o, n, length=14, step=.07, width=.008, lift=.012, seed=0, name=None):
    """lightning lying on the surface of o, in o's own space. Make 3 with different seeds and swap them."""
    r = np.random.default_rng(seed); b = bmesh.new(); b.from_mesh(o.data); tree = BVHTree.FromBMesh(b); b.free(); P = pts(o); paths = []
    def walk(p, d, m, w, deep):
        L = [p]
        for i in range(m):
            q, N, _, _ = tree.find_nearest(p + d * step); d = (d + V(r.normal(0, .75, 3))); d = (d - N * d.dot(N)).normalized(); p = q + N * lift; L.append(p)
            if deep and r.random() < .16: walk(p, (d + V(r.normal(0, 1, 3))).normalized(), m // 2, w * .6, deep - 1)
        paths.append((L, w))
    for _ in range(n): walk(V(P[r.integers(len(P))]), V(r.normal(size=3)).normalized(), int(length * r.uniform(.6, 1.3)), width * r.uniform(.7, 1.3), 2)
    return strip(paths, name or f"{o.name}_arc{seed}")
def bolt(name, a, b, width=.03, bend=.10, seed=0, forks=3):
    """free lightning from a to b with forks"""
    r = np.random.default_rng(seed); paths = []
    def go(a, b, w, deep):
        L = [V(a), V(b)]; amp = (V(b) - V(a)).length * bend
        for _ in range(4):
            q = [L[0]]
            for x, y in zip(L, L[1:]): q += [(x + y) / 2 + V(r.normal(0, amp, 3)) * .6, y]
            L = q; amp *= .52
        paths.append((L, w)); 
        if deep: [go(p, p + (L[-1] - p) * r.uniform(.3, .6) + V(r.normal(0, amp * 14, 3)), w * .45, deep - 1) for p in (L[r.integers(3, 12)] for _ in range(forks))]
    go(a, b, width, 1); return strip(paths, name)
# ---------------------------------------------------------------- solid flames
def boil(name, frames=8, h=2.4, r=.62, lumps=15, tris=2200, seed=3, row="fire", line="line", outline=.035, lean=(0, 0), voxel=.045, tongues=5, lump=.5, heat=0.):
    """looping flames as meshes: show frame 1, 2, 3 ... at 12 per second. The outline is a flipped shell inside the same mesh, so it costs no extra object
    (it needs back faces hidden: MeshPart.DoubleSided = false). lump = size of the lumps (.3 for smoke), heat = -.4 darker .. .2 brighter."""
    import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game-modeler/scripts")); import sculpt_kit as sk
    g = np.random.default_rng(seed); L = [(i / lumps, i * 2.39996 + g.uniform(-.4, .4), g.uniform(.55, 1.05), g.uniform(.8, 1.25)) for i in range(lumps)]; T = [((i + g.uniform(-.2, .2)) / tongues, i * 2.39996 + 1, g.uniform(.8, 1.3)) for i in range(tongues)]; out = []
    wide = lambda z: r * (.55 + .75 * math.sin(math.pi * min(1, z * .8 + .12))) * (1 - z ** 3 * .75)
    for f in range(frames):
        ph = f / frames; b = sk.Body(mirror=False); b.limb((0, 0, .1), r * .7, (lean[0] * .7, lean[1] * .7, h * .72), r * .42, k=.05)
        for z0, a, q, s in L:
            z = (z0 + ph) % 1; e = min(1, z * 6 + .25) * min(1, (1 - z) * 3.2 + .05); a += z * 1.6; d = wide(z) * .62 * q; R = r * lump * s * e * (1 - .35 * z)
            if R > voxel * 1.6: b.ball((math.cos(a) * d + lean[0] * z, math.sin(a) * d + lean[1] * z, .18 + z * h * .92), (R, R, R * 1.45), k=.045)
        for z0, a, s in T:                                                                             # licks: thick root, sharp tip, curling outward
            z = (z0 + ph) % 1; e = math.sin(math.pi * z) ** .8; a += z; d = wide(z * .8) * .7; p = V((math.cos(a) * d + lean[0] * z, math.sin(a) * d + lean[1] * z, .2 + z * h * .8)); u = V((math.cos(a) * .55, math.sin(a) * .55, 1)).normalized(); q = h * .30 * s * e
            if q > .12: b.chain([p, p + u * q * .55, p + u * q * .8 + V((math.cos(a + 1.2), math.sin(a + 1.2), 1.6)) * q * .28], [r * .30 * e, r * .17 * e, voxel * .8], k=.06)
        o = b.mesh(voxel, f"{name}_{f + 1}"); m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1, tris / 2 / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons))); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o)
        P, N = sk.points(o); z = P[:, 2] / h; n = fbm(P + np.array([0, 0, -ph * h]), 1.5 / r * .6, seed); rad = np.hypot(P[:, 0] - lean[0] * z, P[:, 1] - lean[1] * z) / (r * 1.25)
        uv(o, heat + .84 - .30 * np.clip(z, 0, 1.2) ** 1.5 - .30 * np.clip(rad - .45, 0, 1) + .42 * n - .10 * np.clip(-N[:, 2], 0, 1), row); s = o.copy(); s.data = me.copy(); bpy.context.scene.collection.objects.link(s); sk.set_points(s, P + N * outline); s.data.flip_normals(); uv(s, .5, line)
        out.append(join([o, s], f"{name}_{f + 1}", "glow")); out[-1].data.set_sharp_from_angle(angle=math.pi)
    return out
def swirl(name, turns=1.3, r0=1., r1=.45, h=3., w=.42, row="fire", line="line", outline=.035, seed=0, n=200, thick=.06, licks=15):
    """solid ribbon that winds upward, pointed at both ends, with its outline inside: spin it to make a vortex. Pivot on the axis, foot at z = 0"""
    g = np.random.default_rng(seed); q = g.uniform(0, 6, 3); parts = []; at = np.sort(g.uniform(0, 1, licks)); tall = g.uniform(.5, 1.9, licks)
    def lick(t): d = (t - at) * turns * 7; return float(np.max(np.where(d <= 0, np.clip(1 + d / .9, 0, 1) ** 1.7, np.clip(1 - d / .16, 0, 1)) * tall))          # torn flame tips that lean along the turn
    for grow in (0, outline):
        v, f, heat = [], [], []
        for i in range(n):
            t = i / (n - 1); a = turns * TAU * t; r = r0 + (r1 - r0) * t ** .8; k = math.sin(math.pi * min(1, .02 + t * .97)) ** .55 * (1 + .22 * math.sin(t * 21 + q[0]) + .13 * math.sin(t * 47 + q[1])); c = V((math.cos(a) * r, math.sin(a) * r, h * t)); R = V((math.cos(a), math.sin(a), 0)); up = (V((0, 0, 1)) + R * .35).normalized(); W = w * k * .5 + grow; T = thick * k + grow
            v += [c - up * W, c + R * T, c + up * (W * .7 + w * k * lick(t)), c - R * T]; m = .20 * noise.noise(c * 1.3 + V((seed, 0, 0))); heat += [.98 - .2 * t, .80 - .25 * t + m, .12, .68 - .25 * t + m]
        for i in range(n - 1): f += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
        f += [(3, 2, 1, 0), (n * 4 - 4, n * 4 - 3, n * 4 - 2, n * 4 - 1)]; o = mesh("s", v, f); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
        uv(o, np.array(heat) if not grow else .5, row if not grow else line)
        if grow: o.data.flip_normals()
        parts.append(o)
    o = join(parts, name, "glow"); o.data.set_sharp_from_angle(angle=math.pi); return o
def fissure(name, arms=9, r=4., width=.10, row="cut", seed=0):
    """glowing cracks in the ground, flat, thick at the middle and forking outward: scale from 0 to 1 at the hit"""
    g = np.random.default_rng(seed); v, f, heat = [], [], []
    def go(p, a, L, w, deep):
        m = max(4, int(L / .22)); P = [p]
        for i in range(m): a += g.normal(0, .34); p = p + V((math.cos(a), math.sin(a), 0)) * L / m; P.append(p)
        s = len(v)
        for i, c in enumerate(P): t = i / m; d = (P[min(m, i + 1)] - P[max(0, i - 1)]).normalized(); k = V((-d.y, d.x, 0)) * w * (1 - t) ** .8 * g.uniform(.55, 1.4); v.extend([c - k, c + V((0, 0, .004)), c + k]); heat.extend([.12, 1 - .45 * t, .12])
        for i in range(m): f.extend([(s + i * 3 + j, s + i * 3 + 3 + j, s + i * 3 + 4 + j, s + i * 3 + 1 + j) for j in (0, 1)])
        if deep: [go(P[int(g.integers(1, m))], a + g.choice((-1, 1)) * g.uniform(.4, 1.0), L * g.uniform(.3, .55), w * .5, deep - 1) for _ in range(3)]
    for i in range(arms): a = (i + g.uniform(-.3, .3)) / arms * TAU; go(V((math.cos(a), math.sin(a), 0)) * .15, a, r * g.uniform(.65, 1.1), width, 2)
    o = mesh(name, v, f); b = bmesh.new(); b.from_mesh(o.data); [q.normal_flip() for q in b.faces if q.normal.z < 0]; b.to_mesh(o.data); b.free(); uv(o, np.array(heat), row); o.data.materials.append(MAT["glow"]); return o
def blade(name, L=1., w=.03, bend=.12, row="arc", n=14):
    """unit streak along +X, thick near the front, needle tail: stretch it in game"""
    P = [V((L * i / (n - 1), 0, bend * L * (i / (n - 1)) ** 2)) for i in range(n)]; return strip([(P, w)], name, row)
def shard(name, seed, row="body", lo=.7, hi=.95, flat=.16):
    r = np.random.default_rng(seed); b = bmesh.new(); [b.verts.new(p * (1, .55, flat)) for p in r.normal(size=(9, 3)) / 2]; bmesh.ops.convex_hull(b, input=b.verts); me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); paint(tidy(o), row, lo, hi, 1, seed); return join([o], name)
def check(*obs):
    for o in obs:
        b = bmesh.new(); b.from_mesh(o.data); print(f"CHECK {o.name}: {sum(len(f.verts) - 2 for f in b.faces)} tris, {sum(not e.is_manifold for e in b.edges)} open edges"); b.free()
def dome(name="Dome"): bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1); o = bpy.context.object; o.name = name; o.data.flip_normals(); return o
def export(path):
    """every object keeps its place, so Studio's importer gives one Model whose parts sit where the finished shape needs them"""
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True); o = [x for x in bpy.data.objects if x.type == "MESH"]; big = max(o, key=lambda x: len(x.data.polygons)); print(f"EXPORT {path}: {len(o)} meshes, {sum(len(x.data.polygons) for x in o)} tris in all, {os.path.getsize(path) / 1e6:.1f} MB, biggest {big.name} {len(big.data.polygons)} tris (Roblox limit 20000)")
