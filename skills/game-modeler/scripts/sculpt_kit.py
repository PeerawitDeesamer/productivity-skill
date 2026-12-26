"""Organic modelling kit for headless Blender 5.x. 1 unit = 1 stud, front faces -Y, up is +Z.

    import sys; sys.path.insert(0, "<skill>/scripts"); import sculpt_kit as sk
    sk.reset()
    b = sk.Body()                              # mirrored in X; Body(mirror=False) for poses
    b.ball((0,.9,1.1), (1,1.1,.7))             # centre, radii
    b.limb((.6,-.7,.8), .36, (.8,-.9,.3), .22) # tapered capsule
    b.ball((0,-2.2,.7), (.3,.5,.08), k=.03, cut=True)      # carve
    high = b.mesh(.012)                        # one skin, no seams
    P, N = sk.points(high)                     # numpy arrays (n,3), to displace and colour
    f = sk.fur(high, size=lambda p: (length, width, height), flow=lambda P, N: dirs, skip=mask)
    rgb = base_rgb(f.root) * f.shade[:, None]  # colour by clump root gives clean jagged borders
    sk.paint(high, rgb, .85)                   # sRGB 0..1, one value per vertex
    low = sk.lowpoly(b.mesh(.03), 9000, high)
    sk.bake(low, high, parts=[teeth, claws], out="dir", name="Badger", size=2048)
    sk.export([low, teeth, claws], "dir/Badger.glb")

k = blend width. Large k (.2-.35) melts muscle masses together; small k (.03-.06) keeps creases.
fur needs high.mesh voxel <= clump width / 5. Head: small tight clumps; neck, flank, tail: long wide ones.
Part() collects tubes (horn, claw, tooth, vine), balls, leaves and tufts, then .obj(name). Real tufts on the
neck, elbows, belly and tail break the outline; baked fur alone never does.
b.join(head, at, rot, scale) adds another Body turned as one group (turned head, bent paw).
parts = separate hard pieces with their own Principled materials; they bake into the same texture.
"""
import bpy, bmesh, math, os
import numpy as np


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def lin(c):
    c = np.asarray(c, np.float32)
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Body:
    def __init__(self, mirror=True, floor=None):
        self.ops, self.mirror, self.floor = [], mirror, floor

    def ball(self, c, r, k=.15, rot=(0, 0, 0), cut=False):
        from mathutils import Euler
        c = np.array(c, np.float32); r = np.array(r, np.float32)
        M = np.array(Euler([math.radians(a) for a in rot]).to_matrix(), np.float32)

        def f(P):
            q = (P - c) @ M
            k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
            return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
        m = float(r.max()); self.ops.append((f, k, cut, c - m, c + m)); return self

    def limb(self, a, ra, b, rb, k=.15, cut=False):
        a = np.array(a, np.float32); b = np.array(b, np.float32); d = b - a

        def f(P):
            t = np.clip(((P - a) @ d) / (d @ d), 0, 1)
            return np.linalg.norm(P - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)
        self.ops.append((f, k, cut, np.minimum(a - ra, b - rb), np.maximum(a + ra, b + rb))); return self

    def chain(self, pts, radii, k=.15):
        for i in range(len(pts) - 1):
            self.limb(pts[i], radii[i], pts[i + 1], radii[i + 1], k)
        return self

    def join(self, other, at=(0, 0, 0), rot=(0, 0, 0), scale=1., k=None):
        """Add all shapes of another Body, turned about its own origin and moved to `at`. A mirrored one is unfolded only by self.mirror."""
        from mathutils import Euler
        M = np.array(Euler([math.radians(a) for a in rot]).to_matrix(), np.float32); T = np.array(at, np.float32)
        for i, (f, k0, cut, lo, hi) in enumerate(other.ops):
            c = np.array([[(lo, hi)[x][0], (lo, hi)[y][1], (lo, hi)[z][2]] for x in (0, 1) for y in (0, 1) for z in (0, 1)]) * scale @ M.T + T
            self.ops.append((lambda P, f=f: f(((P - T) @ M) / scale) * scale, k if k and not i else k0 * scale, cut, c.min(0), c.max(0)))
        return self

    @staticmethod
    def _mix(d, e, k, cut):
        if cut:
            h = np.maximum(k - np.abs(d + e), 0) / k; return np.maximum(d, -e) + h * h * k * .25
        h = np.maximum(k - np.abs(d - e), 0) / k; return np.minimum(d, e) - h * h * k * .25

    def distance(self, P):
        """Signed distance at points (n,3): use it to seat eyes, teeth and spikes on the skin."""
        P = np.array(P, np.float32)
        if self.mirror: P[..., 0] = np.abs(P[..., 0])
        d = np.full(P.shape[:-1], 9., np.float32)
        for f, k, cut, _, _ in self.ops: d = self._mix(d, f(P), k, cut)
        return d

    def surface(self, p, d, far=6., n=1200):
        """Last skin point met from inside point p along direction d."""
        p = np.array(p, float); d = np.array(d, float); d /= np.linalg.norm(d)
        t = np.linspace(0, far, n); s = self.distance(p + t[:, None] * d); inside = np.where(s < 0)[0]
        if not len(inside): raise ValueError(f"{p} is outside the body")
        return p + d * t[inside[-1]]

    def mesh(self, voxel=.02, name="Body"):
        import openvdb
        add = [o for o in self.ops if not o[2]]; pad = voxel * 4 + .1
        lo = np.min([o[3] for o in add], 0) - pad; hi = np.max([o[4] for o in add], 0) + pad
        if self.mirror: hi[0] = max(hi[0], -lo[0]); lo[0] = 0
        n = np.ceil((hi - lo) / voxel).astype(int) + 1
        if n.prod() > 9e7: raise MemoryError(f"grid {n} is too fine; raise voxel")
        ax = [lo[i] + np.arange(n[i]) * voxel for i in range(3)]; G = np.full(n, 1., np.float32)
        for f, k, cut, a, b in self.ops:
            i0 = np.clip(((a - k - .1 - lo) / voxel).astype(int), 0, n); i1 = np.clip(((b + k + .1 - lo) / voxel).astype(int) + 2, 0, n)
            if (i1 <= i0).any(): continue
            sl = tuple(slice(p, q) for p, q in zip(i0, i1))
            P = np.stack(np.meshgrid(*[ax[i][sl[i]] for i in range(3)], indexing="ij"), -1).astype(np.float32)
            G[sl] = self._mix(G[sl], f(P), k, cut)
        if self.floor is not None: G = np.maximum(G, (self.floor - ax[2])[None, None, :]).astype(np.float32)
        org = lo.copy()
        if self.mirror: G = np.concatenate([G[:0:-1], G], 0); org[0] = -(n[0] - 1) * voxel
        g = openvdb.FloatGrid(1.); g.copyFromArray(G); p, t, q = g.convertToPolygons(0., 0.)
        me = bpy.data.meshes.new(name); me.from_pydata((p * voxel + org).tolist(), [], [list(map(int, f)) for f in q] + [list(map(int, f)) for f in t]); me.validate()
        bm = bmesh.new(); bm.from_mesh(me); seen = set(); best = []
        for v in bm.verts:                      # keep the largest shell, drop crumbs
            if v in seen: continue
            st = [v]; seen.add(v); isl = []
            while st:
                w = st.pop(); isl.append(w)
                for e in w.link_edges:
                    u = e.other_vert(w)
                    if u not in seen: seen.add(u); st.append(u)
            if len(isl) > len(best): best = isl
        keep = set(best); lost = [v for v in bm.verts if v not in keep]; seen = best = None
        if lost: q = sum((v.co for v in lost), lost[0].co * 0) / len(lost); print(f"WARN {len(lost)} verts near {[round(x, 2) for x in q]} were not connected to the body and were dropped")
        bmesh.ops.delete(bm, geom=lost, context="VERTS"); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); keep = lost = None; bm.free(); me.validate(); me.update()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o


def select(*obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def points(o):
    n = len(o.data.vertices); p = np.empty(n * 3, np.float32); q = np.empty(n * 3, np.float32)
    o.data.vertices.foreach_get("co", p); o.data.vertex_normals.foreach_get("vector", q); return p.reshape(-1, 3), q.reshape(-1, 3)


def set_points(o, P):
    o.data.vertices.foreach_set("co", np.asarray(P, np.float32).ravel()); o.data.update()


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def paint(o, rgb, rough=.8):
    """rgb: (n,3) sRGB 0..1 per vertex. Creates the material the bake reads."""
    n = len(o.data.vertices); c = np.ones((n, 4), np.float32); c[:, :3] = lin(rgb); r = np.ones((n, 4), np.float32); r[:, :3] = np.broadcast_to(np.asarray(rough, np.float32), (n,))[:, None]
    for nm, v in (("Col", c), ("Rough", r)):
        a = o.data.color_attributes.get(nm) or o.data.color_attributes.new(nm, "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", v.ravel())
    m = bpy.data.materials.new(o.name + "_paint"); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    for nm, s in (("Col", "Base Color"), ("Rough", "Roughness")):
        x = t.nodes.new("ShaderNodeVertexColor"); x.layer_name = nm; t.links.new(x.outputs[0], b.inputs[s])
    o.data.materials.clear(); o.data.materials.append(m)


def noise(P, seed=0):
    """Smooth value noise -1..1 at points (n,3). Scale P to change the size; stretch one axis for streaks."""
    i = np.floor(P).astype(np.int64); f = P - i; f = f * f * (3 - 2 * f); r = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                h = ((i[:, 0] + x) * 73856093) ^ ((i[:, 1] + y) * 19349663) ^ ((i[:, 2] + z) * 83492791) ^ (seed * 7919 + 13)
                h = (h ^ (h >> 13)) * 1274126177 & 0x7fffffff; h = (h ^ (h >> 16)) & 0xffff
                r = r + h / 65535. * (f[:, 0] if x else 1 - f[:, 0]) * (f[:, 1] if y else 1 - f[:, 1]) * (f[:, 2] if z else 1 - f[:, 2])
    return r * 2 - 1


def fur(o, size, flow, skip=None, spacing=.95, clump=.45, seed=1):
    """Sculpt overlapping pointed locks into a detailed mesh.
    size(p) -> (length, width, height) at one point; flow(P, N) -> directions (n,3); skip = mask with no fur.
    clump 0..1 pulls neighbouring locks toward shared tips, so they form groups instead of scales.
    Returns root (n,3) lock root per vertex, shade (n,), tip (n,) 0 root..1 tip, rnd (n,) per lock."""
    from mathutils.kdtree import KDTree
    from types import SimpleNamespace
    rng = np.random.default_rng(seed); P, N = points(o); n = len(P); skip = np.zeros(n, bool) if skip is None else np.asarray(skip, bool)
    kd = KDTree(n); [kd.insert(p, i) for i, p in enumerate(P)]; kd.balance()
    cell = min(size(P[i])[1] for i in rng.choice(np.where(~skip)[0], 300)) * spacing; grid = {}; seeds = []
    for i in rng.permutation(np.where(~skip)[0])[:120000]:
        p = P[i]; w = size(p)[1] * spacing; q = tuple((p / cell).astype(int)); m = int(math.ceil(w / cell)); ok = True
        for a in range(-m, m + 1):
            for b in range(-m, m + 1):
                for c in range(-m, m + 1):
                    j = grid.get((q[0] + a, q[1] + b, q[2] + c))
                    if j is not None and ((P[j] - p) ** 2).sum() < w * w: ok = False
        if ok and q not in grid: grid[q] = i; seeds.append(i)
    seeds = np.array(seeds); S, SN = P[seeds], N[seeds]; D = np.asarray(flow(S, SN), np.float32); unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-9)
    D = unit(D - SN * (D * SN).sum(1, keepdims=True)); Z = np.array([size(p) for p in S])
    if clump:                                   # lean each lock toward the tip of a chosen neighbour
        lead = rng.permutation(len(S))[:max(1, len(S) // 6)]; tk = KDTree(len(lead)); [tk.insert(S[i] + D[i] * Z[i, 0], k) for k, i in enumerate(lead)]; tk.balance()
        aim = np.array([tk.find(S[i] + D[i] * Z[i, 0])[0][:] for i in range(len(S))]) - S; aim = unit(aim - SN * (aim * SN).sum(1, keepdims=True)); good = (aim * D).sum(1) > .5; D[good] = unit(D[good] * (1 - clump) + aim[good] * clump)
    H = np.zeros(n, np.float32); who = np.full(n, -1); U = np.zeros(n, np.float32); E = np.zeros(n, np.float32); R = rng.random(len(S))
    for j, i in enumerate(seeds):
        L, w, h = Z[j]; a = R[j]; L *= .6 + .9 * rng.random(); w *= .7 + .7 * rng.random(); h *= .6 + .8 * rng.random(); d = D[j]; s = np.cross(SN[j], d); org = S[j] - d * L * .3
        ids = np.fromiter((t[1] for t in kd.find_range(S[j] + d * L * .2, L * .62)), int)
        if not len(ids): continue
        q = P[ids] - org; u = q @ d / L; v = q @ s + .22 * w * np.sin(u * 4 + a * 6); strand = np.abs(np.sin(v / w * 4.2 + a * 3)); u = u + .22 * strand * smooth(.3, .9, u); W = w * np.clip(1 - u, 0, 1) ** .75 * smooth(-.02, .25, u) + 1e-6; e = v / W
        g = np.where((u > 0) & (u < 1) & (np.abs(e) < 1) & (N[ids] @ SN[j] > .25) & ~skip[ids], h * np.clip(u, 0, 1) ** .8 * np.sqrt(np.clip(1 - e * e, 0, 1)) * (1 - .3 * strand), 0)
        b = g > H[ids]; k = ids[b]; H[k] = g[b]; who[k] = j; U[k] = u[b]; E[k] = e[b]
    set_points(o, P + N * H[:, None]); w0 = np.maximum(who, 0); on = who >= 0; rnd = np.where(on, R[w0], .5)
    shade = np.where(on, .60 + .50 * U ** 1.3, .70) * (.88 + .24 * rnd) * (1 - .10 * np.abs(np.sin(E * 4.5 + U * 2))); print("FUR locks", len(S))
    shade = np.where(skip, 1., shade)           # bare skin keeps its own colour
    return SimpleNamespace(root=np.where(on[:, None], P * .4 + S[w0] * .6, P), shade=shade, tip=U, rnd=rnd)


def curve(pts, n=12):
    """Smooth path through control points."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for t in np.linspace(0, len(p) - 3 - 1e-6, n):
        i = int(t); t -= i; a, b, c, d = p[i:i + 4]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)


class Part:
    """Hard pieces with a colour per vertex. col is an sRGB triple or f(t) with t = 0 root .. 1 tip."""
    def __init__(self): self.v, self.f, self.c, self.r = [], [], [], []

    def add(self, v, f, c, rough):
        k = len(self.v); self.v += [tuple(map(float, x)) for x in v]; self.f += [tuple(int(i) + k for i in q) for q in f]; self.c += [tuple(x) for x in np.broadcast_to(c, (len(v), 3))]; self.r += [rough] * len(v); return self

    def tube(self, path, rad, col, rough=.6, sides=8, flat=1., up=(0, 0, 1)):
        """Horn, claw, tooth, vine. Closes to a point; sink its root into the skin."""
        path = np.array(path, float); n = len(path); rad = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(rad)), rad); fn = col if callable(col) else (lambda t: col); T = np.gradient(path, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.array(up, float); a = a if abs(a @ T[0]) < .95 else np.array((1., 0, 0)); v, f, c = [], [], []
        for i in range(n - 1):
            a = a - T[i] * (a @ T[i]); a /= np.linalg.norm(a); b = np.cross(T[i], a)
            for j in range(sides): w = math.tau * j / sides; v.append(path[i] + a * math.cos(w) * rad[i] * flat + b * math.sin(w) * rad[i]); c.append(fn(i / (n - 1)))
        for i in range(n - 2): f += [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for j in range(sides)]
        v.append(path[-1]); c.append(fn(1.)); m = (n - 2) * sides; f += [(m + j, m + (j + 1) % sides, len(v) - 1) for j in range(sides)] + [tuple(range(sides))[::-1]]; return self.add(v, f, np.array(c), rough)

    def tuft(self, p, n, d, L, w, col, lift=.15, rough=.9):
        """One pointed lock leaving the skin at p (normal n) along d; about 24 triangles.
        Groups of 3-5 with mixed lengths; col = f(t), root the exact skin colour there, tip a little lighter.
        Point d along the body, not down: hanging tufts read as spikes."""
        p, n, d = (np.array(x, float) for x in (p, n, d)); n /= np.linalg.norm(n); d = d - n * (d @ n); d /= np.linalg.norm(d)
        return self.tube(curve([p - n * w * .5 - d * L * .1, p + d * L * .35 + n * L * lift * .5, p + d * L * .8 + n * L * lift * .6, p + d * L + n * L * lift * .4], 4), [w * .5, w * .42, w * .2, 0], col, rough, 4, .22, n)

    def ball(self, c0, r, col, rough=.4, seg=16, rings=10):
        """Eye or berry. r = radius or 3 radii; col = rgb or f(unit points (n,3)) -> (n,3), e.g. iris and pupil by angle."""
        v = np.array([(0, 0, 1)] + [(math.sin(math.pi * i / rings) * math.cos(math.tau * j / seg), math.sin(math.pi * i / rings) * math.sin(math.tau * j / seg), math.cos(math.pi * i / rings)) for i in range(1, rings) for j in range(seg)] + [(0, 0, -1)]); f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
        for i in range(rings - 2): a = 1 + i * seg; f += [(a + j, a + seg + j, a + seg + (j + 1) % seg, a + (j + 1) % seg) for j in range(seg)]
        m = 1 + (rings - 2) * seg; f += [(m + (j + 1) % seg, m + j, len(v) - 1) for j in range(seg)]; return self.add(np.array(c0) + v * r, f, col(v) if callable(col) else col, rough)

    def leaf(self, p, d, up, L, col, rough=.8):
        """Folded leaf with thickness, so it shows from both sides."""
        d = np.array(d, float); d /= np.linalg.norm(d); x = np.cross(d, up); x /= np.linalg.norm(x); u = np.cross(x, d); v, f = [], []
        for g in (1, -1):
            for i, w in enumerate((.05, .30, .36, .20, .02)): t = i / 4; c = np.array(p) + d * L * t - u * L * .35 * t * t + u * g * L * .02; v += [c - x * w * L + u * L * .10 * (w > .1), c, c + x * w * L + u * L * .10 * (w > .1)]
        for i in range(4):
            for j in (0, 1): a = i * 3 + j; f += [(a, a + 1, a + 4, a + 3), (a + 15, a + 18, a + 19, a + 16)]
        rim = [0, 3, 6, 9, 12, 13, 14, 11, 8, 5, 2, 1]; f += [(rim[i], rim[(i + 1) % 12], rim[(i + 1) % 12] + 15, rim[i] + 15) for i in range(12)]; return self.add(v, f, np.array([np.array(col) * (.72 if i % 3 == 1 else 1) for i in range(30)]), rough)

    def obj(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); paint(o, np.array(self.c), np.array(self.r)); return o


def lowpoly(o, target, high=None):
    """Decimate to a triangle target and pull it back onto the detailed mesh."""
    def mod(kind, **k):
        m = o.modifiers.new("m", kind); [setattr(m, a, b) for a, b in k.items()]; select(o); bpy.ops.object.modifier_apply(modifier=m.name)
    mod("SMOOTH", factor=.5, iterations=2); mod("DECIMATE", ratio=min(1, target / tris(o)))
    if high:
        P0 = points(o)[0].copy(); n0 = [p.normal.copy() for p in o.data.polygons]; mod("SHRINKWRAP", target=high, wrap_method="NEAREST_SURFACEPOINT")
        for _ in range(4):                      # creases can fold a face over; put those corners back
            P1 = points(o)[0]; bad = {v for p, n in zip(o.data.polygons, n0) if p.normal.dot(n) < .3 for v in p.vertices}
            if not bad: break
            i = list(bad); P1[i] = P0[i]; set_points(o, P1)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o


def bake(low, high, parts=(), out=".", name="Model", size=2048, focus=None, focus_scale=2., ao=.5, cage=.05):
    """One texture set for low + parts. focus = f(face centres (n,3)) -> bool mask that gets more texture (the face)."""
    os.makedirs(out, exist_ok=True); sc = bpy.context.scene; parts = list(parts); all_ = [low] + parts
    for o in all_:
        o.data.validate(); o.data.update()
        if not o.data.uv_layers: o.data.uv_layers.new(name="UVMap")
    select(*all_); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0015, area_weight=.3); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    if focus:
        C = np.array([p.center[:] for p in low.data.polygons]); hit = focus(C)
        select(low); bpy.ops.object.mode_set(mode="EDIT"); bm = bmesh.from_edit_mesh(low.data)
        for f in bm.faces: f.select_set(bool(hit[f.index]))
        bmesh.update_edit_mesh(low.data); f = None; del bm; bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.0015); bpy.ops.object.mode_set(mode="OBJECT")
        u = low.data.uv_layers.active.data      # fetch after edit mode: the old pointer is freed
        area = lambda ids: (sum(abs(sum(a.cross(b) for a, b in zip(q, q[1:] + q[:1]))) / 2 for q in ([u[l].uv.copy() for l in low.data.polygons[i].loop_indices] for i in ids)), sum(low.data.polygons[i].area for i in ids))
        (ua, aa), (ub, ab) = area(np.where(hit)[0]), area(np.where(~hit)[0]); k = math.sqrt((ub / max(ab, 1e-9)) / max(ua / max(aa, 1e-9), 1e-9)) * focus_scale
        for i in np.where(hit)[0]:
            for l in low.data.polygons[i].loop_indices: u[l].uv = u[l].uv * k
    select(*all_); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=True, margin=max(.0025, 6 / size), shape_method="CONCAVE"); bpy.ops.object.mode_set(mode="OBJECT")
    im = {k: bpy.data.images.new(f"{name}_{k}", size, size, is_data=k != "Color") for k in ("Color", "Normal", "Rough", "AO")}
    low.data.materials.clear(); low.data.materials.append(bpy.data.materials.new("_t")); low.data.materials[0].use_nodes = True
    mats = {s.material for o in all_ for s in o.material_slots if s.material}

    def aim(img):
        for m in mats:
            t = m.node_tree; x = t.nodes.get("BK") or t.nodes.new("ShaderNodeTexImage"); x.name = "BK"; x.image = img; t.nodes.active = x
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; hidden = {o: o.hide_render for o in sc.objects}
    metal = [m for m in mats for b in m.node_tree.nodes if b.type == "BSDF_PRINCIPLED" and b.inputs["Metallic"].default_value > 0]
    if metal: print("NOTE metallic parts bake black in DIFFUSE; metalness set to 0 for the bake:", [m.name for m in metal])
    for m in metal: next(b for b in m.node_tree.nodes if b.type == "BSDF_PRINCIPLED").inputs["Metallic"].default_value = 0
    for key, kind, kw in (("Color", "DIFFUSE", {"pass_filter": {"COLOR"}}), ("Normal", "NORMAL", {}), ("Rough", "ROUGHNESS", {})):
        sc.cycles.samples = 8; aim(im[key])
        for o in sc.objects: o.hide_render = o not in (low, high)
        select(low, high); bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=cage * 2.4, use_clear=True, margin=8, **kw)
        for o in parts: o.hide_render = False; select(o); bpy.ops.object.bake(type=kind, use_clear=False, margin=8, **kw)
        g = np.empty(size * size * 4, np.float32); im[key].pixels.foreach_get(g); g = g.reshape(size, size, 4)
        for _ in range(16):                     # texels no ray reached stay black: fill them from their neighbours
            gap = g[..., :3].max(2) < 1e-4
            if not gap.any(): break
            tot = np.zeros((size, size, 3), np.float32); cnt = np.zeros((size, size, 1), np.float32)
            for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)): ok = ~np.roll(gap, sh, ax)[..., None]; tot += np.roll(g[..., :3], sh, ax) * ok; cnt += ok
            f_ = gap & (cnt[..., 0] > 0); g[f_, :3] = tot[f_] / cnt[f_]
        im[key].pixels.foreach_set(g.ravel()); im[key].update()
    for o in sc.objects: o.hide_render = o not in all_
    im["AO"].generated_color = (1, 1, 1, 1); aim(im["AO"]); sc.cycles.samples = 48; sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.light_settings.distance = .55
    for o in all_: select(o); bpy.ops.object.bake(type="AO", use_clear=False, margin=8)
    a = np.empty(size * size * 4, np.float32); c = a.copy(); im["AO"].pixels.foreach_get(a); im["Color"].pixels.foreach_get(c); a = a.reshape(-1, 4); c = c.reshape(-1, 4)
    c[:, :3] *= 1 - ao + ao * np.clip(a[:, :1] * 1.15, 0, 1); c[:, 3] = 1; im["Color"].pixels.foreach_set(c.ravel()); im["Color"].update()
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
    for k in ("Color", "Normal", "Rough"):
        im[k].filepath_raw = os.path.join(out, im[k].name + ".png"); im[k].file_format = "PNG"; im[k].save(); im[k].pack(); x = t.nodes.new("ShaderNodeTexImage"); x.image = im[k]
        if k == "Normal": q = t.nodes.new("ShaderNodeNormalMap"); t.links.new(x.outputs[0], q.inputs["Color"]); t.links.new(q.outputs[0], b.inputs["Normal"])
        else: t.links.new(x.outputs[0], b.inputs["Base Color" if k == "Color" else "Roughness"])
    for o in all_:
        o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
        for x in list(o.data.color_attributes): o.data.color_attributes.remove(x)
    for o, h in hidden.items(): o.hide_render = h
    high.hide_render = True; return m


def export(obs, path):
    select(*obs); bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format="GLB", export_yup=True, export_animations=False)
    print("EXPORTED", path, "tris", {o.name: tris(o) for o in obs})
