"""Inferno shapes for game-vfx (fierce): Blender -b -P inferno.py -- out_dir [Meteor|Fang,Rock|sheet]
Run the first two at the same time, then "sheet" (joins them into inferno.blend and renders). No third argument does everything.
Meteor = hero, thorns swept back by the fall. Fang = rock that bursts out of the ground. Rock = debris.
Each is one distance-field skin: thorns grow out of the body, cracks are carved in it. Glow is a separate mask picture."""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../../game-modeler/scripts")); import sculpt_kit as sk
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(OUT, exist_ok=True); sk.reset(); JOB = (sys.argv[sys.argv.index("--") + 2:] or ["Meteor,Fang,Rock,sheet"])[0].split(",")
ROCK, EDGE, WARM = [np.array(c) / 255 for c in ((34, 26, 30), (92, 74, 76), (84, 28, 20))]
RED, ORANGE, YELLOW = [np.array(c) / 255 for c in ((168, 22, 6), (255, 92, 12), (255, 214, 104))]
def mix(a, b, t): return a + (b - a) * np.asarray(t)[:, None]
def thorn(b, at, d, L, r, sweep, k=.10, sharp=1.45, flat=.82):
    """One curved blade as a single distance shape: even taper, ridged cross-section, needle tip. No beads, no joints."""
    d = V(d).normalized(); t = np.linspace(0, 1, 15); C = np.array([V(at) + d * L * x + V(sweep) * L * x * x for x in t], np.float32); R = (r * (1 - t) ** .92 + .004).astype(np.float32)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; side = np.array(V(T[0]).cross(V((0, 0, 1)) if abs(T[0][2]) < .95 else V((0, 1, 0))).normalized()); S = side - (T @ side)[:, None] * T; S /= np.linalg.norm(S, axis=1)[:, None]; U = np.cross(T, S)
    def f(P):
        sh = P.shape[:-1]; Q = P.reshape(-1, 3); best = np.full(len(Q), 1e9, np.float32); out = best.copy()
        for i in range(len(C) - 1):
            e = C[i + 1] - C[i]; h = np.clip((Q - C[i]) @ e / (e @ e), 0, 1); q = Q - C[i] - h[:, None] * e; n = (q * q).sum(1); m = n < best
            if not m.any(): continue
            best[m] = n[m]; q = q[m]; x = np.abs(q @ S[i]) / flat; y = np.abs(q @ U[i]); z = np.abs(q @ T[i]); rr = R[i] + (R[i + 1] - R[i]) * h[m]
            out[m] = (((x ** sharp + y ** sharp) ** (1 / sharp)) ** 2 + z * z) ** .5 * .8 - rr * .8
        return out.reshape(sh)
    b.ops.append((f, k, False, C.min(0) - r * 1.7, C.max(0) + r * 1.7))
def crack(o, cells, width, depth, hot, seed, plate=.03, calm=lambda P: 1.):
    """plates with carved, glowing gaps. hot(P) 0..1 says where the lava shows; elsewhere the cracks are cold."""
    P, N = sk.points(o); r = np.random.default_rng(seed); S = P[r.choice(len(P), cells, replace=False)] + r.normal(0, .02, (cells, 3)); up = r.uniform(-1, 1, cells)
    w = np.stack([sk.noise(P * 3.1 + q, seed + i) for i, q in enumerate((0, 7, 13))], 1); Q = P + (w - w.mean(0)) * .10; d1 = np.empty(len(P)); d2 = d1.copy(); who = np.empty(len(P), int); lean = r.normal(0, 1, (cells, 3))
    for a in range(0, len(P), 40000): d = np.linalg.norm(Q[a:a + 40000, None] - S[None], axis=2); i = np.argsort(d, 1)[:, :2]; k = np.arange(len(i)); who[a:a + 40000] = i[:, 0]; d1[a:a + 40000] = d[k, i[:, 0]]; d2[a:a + 40000] = d[k, i[:, 1]]
    gap = d2 - d1; body = calm(P); h = hot(P) * (.1 + .9 * body); face = np.clip(((Q - S[who]) * lean[who]).sum(1), -.25, .25)          # each plate is tilted: broken faces, not pillows
    wide = width * (.35 + 1.0 * h); cut = 1 - sk.smooth(0, 1, gap / wide); inner = sk.smooth(wide * .6, wide * 2.4, gap); n = sk.noise(P * 9, seed + 5); n = (n - n.mean()) / (n.std() + 1e-6)
    sk.set_points(o, P + N * (body * (plate * up[who] + plate * 4.5 * face) * inner - (.12 + .88 * body) * depth * cut * (.4 + .6 * h) + .004 * n * inner)[:, None])
    glow = cut * sk.smooth(.12, .5, h); rim = np.exp(-((gap - wide * 1.25) / (wide * .5)) ** 2)
    c = mix(np.tile(ROCK, (len(P), 1)), EDGE, np.clip(.22 + .13 * n + .25 * up[who], 0, 1) * inner * .8); c = mix(c, EDGE, rim * .55 * (1 - glow)); c = mix(c, WARM, np.exp(-gap / (wide * 1.6)) * h * .9)
    c = mix(c, RED, sk.smooth(.03, .35, glow)); c = mix(c, ORANGE, sk.smooth(.3, .65, glow)); c = mix(c, YELLOW, sk.smooth(.7, 1, glow)); 
    e = np.empty(len(o.data.edges) * 2, np.int64); o.data.edges.foreach_get("vertices", e); a, b_ = e.reshape(-1, 2).T; deg = np.bincount(e, minlength=len(P))[:, None]; c = np.c_[c, .85 - .80 * sk.smooth(.05, .6, glow)]
    for _ in range(4): t = np.stack([np.bincount(a, c[b_, i], len(P)) + np.bincount(b_, c[a, i], len(P)) for i in range(4)], 1); c = .4 * c + .6 * t / deg       # melts the stair steps out of the crack edges
    sk.paint(o, c[:, :3], c[:, 3])   # roughness carries the glow through the bake
def finish(b, name, voxel, low_voxel, tris, size, crackargs):
    hi = b.mesh(voxel, name + "_hi"); crack(hi, **crackargs); lo = sk.lowpoly(b.mesh(low_voxel, name), tris, hi); sk.bake(lo, hi, out=OUT, name="Inferno_" + name, size=size, ao=.45)
    im = bpy.data.images[f"Inferno_{name}_Rough"]; a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4); g = np.clip((.78 - a[:, 0]) / .66, 0, 1); e = np.ones_like(a); e[:, :3] = g[:, None]
    gl = bpy.data.images.new(f"Inferno_{name}_Glow", size, size, is_data=True); gl.pixels.foreach_set(e.ravel()); gl.filepath_raw = os.path.join(OUT, gl.name + ".png"); gl.file_format = "PNG"; gl.save(); gl.pack()
    a[:, :3] = .82 - .2 * g[:, None]; im.pixels.foreach_set(a.ravel()); im.save(); im.pack()
    t = lo.data.materials[0].node_tree; bs = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); col = next(x for x in t.nodes if x.type == "TEX_IMAGE" and x.image.name.endswith("Color")); x = t.nodes.new("ShaderNodeTexImage"); x.image = gl; m = t.nodes.new("ShaderNodeMath"); m.name = "HEAT"; m.operation = "MULTIPLY"; m.inputs[1].default_value = 2.2
    t.links.new(x.outputs[0], m.inputs[0]); t.links.new(m.outputs[0], bs.inputs["Emission Strength"]); t.links.new(col.outputs[0], bs.inputs["Emission Color"]); bpy.data.objects.remove(hi); lo.name = name; return lo
core = sk.Body(mirror=False)
for q in (core, b := sk.Body(mirror=False)): q.ball((0, 0, 0), (.62, .60, .70)); q.ball((.20, -.12, -.24), (.46, .44, .46), k=.2); q.ball((-.24, .1, .2), (.42, .44, .44), k=.2)
# b.ball((.20, -.12, -.24), (.46, .44, .46), k=.2); b.ball((-.24, .1, .2), (.42, .44, .44), k=.2)
# one giant, three large, the rest small; all swept up and back by the fall
for x, y, z, L, r in ((.30, .10, .72, 1.75, .34), (-.62, -.10, .52, 1.25, .27), (.80, -.18, .30, 1.05, .24), (-.12, -.66, .48, .95, .23), (-.20, .66, .50, 1.15, .24), (.62, .55, .30, .80, .18), (.50, -.70, .12, .62, .16), (-.62, -.62, .05, .60, .15), (-.90, .25, .02, .62, .16), (-.25, -.25, .85, .80, .18), (.95, .20, -.12, .42, .12), (-.55, .70, -.05, .45, .12), (.12, -.92, -.18, .36, .11), (.55, -.50, -.45, .26, .09), (-.72, -.30, -.40, .30, .10), (.05, .85, -.25, .34, .11)):
    d = V((x, y, z)).normalized(); thorn(b, d * .36, d, L, r, (-.10, .04, .75))
meteor = 'Meteor' in JOB and finish(b, "Meteor", .0105, .022, 17000, 2048, dict(cells=95, width=.030, depth=.045, seed=3, plate=.028, hot=lambda P: np.clip(1.15 - .95 * sk.smooth(-.35, .95, P[:, 2] + .28 * np.sin(P[:, 0] * 4 + P[:, 1] * 3)), 0, 1), calm=lambda P: 1 - sk.smooth(.03, .12, core.distance(P))))
b = sk.Body(mirror=False)
for at, d, L, r, sw in (((0, 0, -.14), (.02, 0, 1), 1.16, .23, (.20, 0, 0)), ((-.09, -.04, -.12), (-.42, -.2, 1), .66, .15, (.10, 0, .1)), ((.13, .05, -.12), (.55, .2, 1), .50, .13, (.12, 0, .1)), ((.02, -.12, -.12), (.12, -.6, 1), .42, .11, (0, 0, .2)), ((-.03, .13, -.12), (-.1, .6, 1), .46, .11, (0, 0, .2))): thorn(b, at, d, L, r, sw, .05)
fang = 'Fang' in JOB and finish(b, "Fang", .007, .016, 2600, 1024, dict(cells=46, width=.018, depth=.022, seed=8, plate=.014, hot=lambda P: np.clip(1.1 - sk.smooth(.02, .55, P[:, 2]) * 1.15, 0, 1), calm=lambda P: .5 * (1 - sk.smooth(.1, .4, P[:, 2]))))
b = sk.Body(mirror=False); b.ball((0, 0, 0), (.42, .34, .36)); b.ball((.2, .1, .12), (.26, .24, .22), k=.08); b.ball((-.2, -.08, -.1), (.24, .26, .2), k=.08); thorn(b, (.1, 0, .1), (.6, .1, .7), .55, .17, (0, 0, .2), .07)
rock = 'Rock' in JOB and finish(b, "Rock", .012, .035, 500, 512, dict(cells=16, width=.035, depth=.035, seed=5, plate=.03, hot=lambda P: np.clip(.8 - .8 * sk.smooth(-.1, .4, P[:, 2]), 0, 1)))
import bmesh
shapes = [o for o in (meteor, fang, rock) if o]
for o in shapes:
    q = bmesh.new(); q.from_mesh(o.data); op = sum(not e.is_manifold for e in q.edges); left = set(q.verts); isl = 0
    while left:
        isl += 1; st = [left.pop()]
        while st:
            for e in st.pop().link_edges:
                for v in e.verts:
                    if v in left: left.discard(v); st.append(v)
    print(f"CHECK {o.name}: {sk.tris(o)} tris, {isl} piece(s), {op} open edges"); q.free()
if shapes and "sheet" not in JOB: bpy.data.libraries.write(os.path.join(OUT, "_" + "".join(JOB) + ".blend"), set(shapes)); sys.exit()
if not shapes:
    for f in ("_Meteor", "_FangRock"):
        with bpy.data.libraries.load(os.path.join(OUT, f + ".blend")) as (a, b_): b_.objects = list(a.objects)
        for o in b_.objects: bpy.context.scene.collection.objects.link(o)
        os.remove(os.path.join(OUT, f + ".blend"))
    meteor, fang, rock = (bpy.data.objects[n] for n in ("Meteor", "Fang", "Rock"))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "inferno.blend"))
# ---------- sheet
sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.10, .11, .15, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.3
def sun(rot, e, c): l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = .2; o = bpy.data.objects.new("l", l); o.rotation_euler = rot; sc.collection.objects.link(o)
sun((.7, .35, .4), 2.2, (1, .96, .92)); sun((-1.1, .3, 2.6), 2.2, (.6, .75, 1))
sc.render.engine = "CYCLES"; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
try: pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "METAL"; pr.get_devices(); [setattr(d, "use", True) for d in pr.devices]; sc.cycles.device = "GPU"
except Exception as ex: print("cpu", ex)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; W, H = 800, 560; sc.render.resolution_x, sc.render.resolution_y = W, H; clay = bpy.data.materials.new("clay"); clay.use_nodes = True; clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.3, .3, .3, 1)
def shot(show, pos, at, lens, c=False):
    for o in (meteor, fang, rock): o.hide_render = o not in show
    keep = [o.data.materials[0] for o in show]; [o.data.materials.__setitem__(0, clay) for o in show if c]
    cam.location = pos; cam.rotation_euler = (V(at) - V(pos)).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens; f = os.path.join(OUT, "_t.png"); sc.render.filepath = f; bpy.ops.render.render(write_still=True); [o.data.materials.__setitem__(0, m) for o, m in zip(show, keep)]
    im = bpy.data.images.load(f, check_existing=False); a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); os.remove(f); return a.reshape(H, W, 4)
s1 = shot([meteor], (0, -7.4, .8), (0, 0, .75), 60); s2 = shot([meteor], (0, -7.4, .8), (0, 0, .75), 60, True); s3 = shot([meteor], (1.6, -2.6, -.3), (.05, 0, -.05), 60); rock.location = (1.0, -.1, .3); fang.location = (-.25, 0, 0); s4 = shot([fang, rock], (0, -3.6, 1.1), (.3, 0, .45), 62)
S = np.concatenate([np.concatenate([s3, s4], 1), np.concatenate([s1, s2], 1)], 0); im = bpy.data.images.new("sheet", W * 2, H * 2); im.pixels.foreach_set(S.ravel()); im.filepath_raw = os.path.join(OUT, "inferno_sheet.png"); im.file_format = "PNG"; im.save(); print("SHEET done")
