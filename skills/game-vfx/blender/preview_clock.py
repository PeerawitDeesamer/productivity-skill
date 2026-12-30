"""Moving preview of the relic ultimate: Blender -b -P preview_clock.py -- art_dir out.mp4|out.png [width] [seconds]
.png = contact sheet (look at this first); .png with seconds = one full frame; .mp4 = video.
Beats: assemble -> whole -> strike, breaks and hangs -> everything is sucked in, near silence -> blast -> dust."""
import math, os, sys
import numpy as np
from mathutils import Vector as V, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy; from stage import Stage, ss, out
A = sys.argv[sys.argv.index("--") + 1:]; ART, OUT = map(os.path.abspath, A[:2]); W = int(A[2]) if len(A) > 2 else 1280
HIT, SUCK, STOP, END = 1.6, 3.5, 4.0, 6.0; BIG = 1.45; st = Stage(ART, "clock.blend", END, cam=(0, -15.5, .95), look=(0, 0, 5.1), lens=26); st.dark(bloom=.6); key, card = st.key, st.card; rng = np.random.default_rng(5); C = V((0, 0, 5.6)); BLUE, DEEP, GOLD = (.12, .32, 1), (.02, .05, .9), (1, .62, .2)
TILT = Quaternion((0, 0, 1), -.34) @ Quaternion((1, 0, 0), -.16); RING = Quaternion((0, 0, 1), .55) @ Quaternion((1, 0, 0), .30); UP = V((0, 0, 1))
names = sorted(o.name for o in bpy.data.objects if o.name.startswith(("Dial_", "Orbit_")) and "_arc" not in o.name); pieces = []
def piece(n, src, second=False):
    o = st.copy(n); rest = src.location * (1.75 if second else 1); d = V((rest.x, 0, rest.z)); d = d.normalized() if d.length > .05 else UP; big = min(1, src["volume"] / .12); orbit = n.startswith("Orbit")
    pieces.append(dict(o=o, rest=rest, d=(d + V((rng.normal() * .25, rng.uniform(-.9, .35), rng.normal() * .25 + .1))).normalized(), push=(.25 + .75 * rng.random() ** 2) * (1.5 - .8 * big) * (1.6 if orbit else 1), ax=V(rng.normal(size=3)).normalized(), sp=rng.uniform(.10, .5) * (1.3 - big), late=rng.uniform(0, .45), arcs=st.book([f"{n}_arc{i}" for i in range(3) if f"{n}_arc{i}" in bpy.data.objects], o), turn=(Quaternion((1, 0, 0), -.62) @ Quaternion((0, 0, 1), -.25)) if second else RING if orbit else TILT, spin=(-.5 if second else .8) if orbit else 0, k=1.75 if second else 1, ph=int(rng.integers(12))))
for n in names: piece(n, bpy.data.objects[n])
for n in names:                                                                                     # the same arcs again, larger and tilted: a second orbit that passes in front of the camera
    if n.startswith("Orbit"): piece(n, bpy.data.objects[n], True)
st.dummy((0, -6.6, 0), 1.0, (-1.2, 1.0))
halo, flash, floor = card("glow", BLUE), card("glow", GOLD), card("glow", DEEP); floor.location = (0, -5.5, .02); cracks = st.copy("Cracks"); cracks.location = (0, -6.2, .03)
pt = st.lamp("POINT", (0, -2.2, 5.2), 0, (.25, .45, 1), shadow_soft_size=.6)
cores = [dict(b=st.book([f"Core_{i}" for i in range(1, 9)]), p=V(p), s=V(s), ph=i * 3) for i, (p, s) in enumerate((((0, 1.2, -.2), (2.3, 2.3, 2.9)), ((-1.9, 2.4, -.2), (1.3, 1.3, 2.3)), ((2.1, 2.6, -.2), (1.4, 1.4, 2.5))))]
swirls = [dict(o=st.copy(f"Swirl{i % 3}"), v=(5.5, -4, 7, -6)[i], s=(1.9, 1.7, 2.1, 2.6)[i], t=STOP + i * .05) for i in range(4)]
dust = [dict(b=st.book([f"Dust_{i}" for i in range(1, 9)]), a=i / 22 * math.tau + rng.uniform(-.1, .1), v=rng.uniform(5.5, 9), s=rng.uniform(.9, 2.0), ph=i, rot=Quaternion(UP, rng.uniform(0, 6))) for i in range(22)]
bolts = [dict(b=st.book([f"Bolt{i}" for i in range(4)]), a=V((rng.normal() * 3.5, -.6, 14)), z=V((rng.normal() * 2.4, -.5, rng.uniform(2, 8))), t=t, life=l) for t, l in ((HIT - .3, .2), (HIT - .02, .3), (HIT, .3), (HIT + .55, .2), (HIT + 1.05, .2), (HIT + 1.5, .2), (SUCK + .05, .2), (SUCK + .2, .2), (STOP, .35), (STOP + .03, .35), (STOP + .08, .35), (STOP + .3, .25))]
bolts += [dict(b=st.book([f"Bolt{i}" for i in range(4)]), a=C + V((math.cos(a) * .6, 0, math.sin(a) * .6)), z=C + V((math.cos(a) * r, rng.uniform(-3, 1), math.sin(a) * r)), t=STOP + rng.uniform(0, .12), life=.32) for a, r in ((i * 1.05 + .3, rng.uniform(6, 11)) for i in range(6))]
streaks = []
for i in range(130):
    a = i * 2.39996; last = i >= 40; d = V((math.cos(a), rng.uniform(-1.1, .25), math.sin(a) * .8)).normalized(); streaks.append(dict(o=st.copy("StreakGold" if i % 3 == 0 else "Streak"), d=d, t=(STOP + rng.uniform(0, .22)) if last else HIT + rng.uniform(0, .10), v=rng.uniform(9, 24) if last else rng.uniform(7, 15), L=rng.uniform(2, 7) if last else rng.uniform(1.4, 4), w=rng.uniform(1, 3) if last else rng.uniform(.6, 1.6), life=rng.uniform(.5, 1.2), q=V((1, 0, 0)).rotation_difference(d)))
pull = [dict(o=st.copy("Streak"), d=V((math.cos(i * 2.4), rng.uniform(-.9, .4), math.sin(i * 2.4))).normalized(), r=rng.uniform(5, 10), t=SUCK + rng.uniform(-.1, .2), L=rng.uniform(1, 3)) for i in range(44)]
shards = [dict(o=st.copy(f"Shard{i % 5}"), d=V((rng.normal(), rng.uniform(-1.6, .3), rng.normal() * .7 + .1)).normalized(), v=rng.uniform(2.6, 9), s=rng.uniform(.08, .55) ** 1.3 * 1.9, ax=V(rng.normal(size=3)).normalized(), sp=rng.uniform(.4, 2)) for i in range(84)]
rocks = [dict(o=st.copy(f"Shard{i % 5}"), p=V((rng.uniform(-7, 7), rng.uniform(-8.5, 2), -.2)), h=rng.uniform(.4, 2.6), s=rng.uniform(.10, .42), ax=V(rng.normal(size=3)).normalized(), sp=rng.uniform(-.6, .6), t=HIT + rng.uniform(.1, .8)) for i in range(40)]
for f in range(1, st.n + 1):
    t = (f - 1) / st.fps; u = t - HIT; e = t - STOP; tick = f // 2; suck = ss(SUCK, STOP, t) ** 1.6 if e < 0 else 0      # everything electric changes 12 times a second
    for x in pieces:
        g = ss(x["late"], x["late"] + .8, t); r = 1 - g; w = x["turn"]
        if u < 0: p = x["rest"] + x["d"] * r * r * 9 + V((0, r * 3, 0)); q = Quaternion(x["ax"], r * 3); s = max(.001, ss(0, .4, g))
        else:
            k = x["push"] * (1.35 * out(u / .30) + .30 * min(u, SUCK - HIT)); p = x["rest"] + x["d"] * k; q = Quaternion(x["ax"], x["sp"] * (1.1 * out(u / .3) + .55 * u)); s = 1
            if suck: p = p * (1 - .72 * suck) + V((0, 0, 0)); q = Quaternion((0, 1, 0), 1.5 * suck) @ q; s = 1 - .3 * suck
            if e >= 0: p = p * (.28 + .72 * out(e / .16)) + x["d"] * (e * 9 + e * e * 22) * (.6 + .5 * x["push"]); q = Quaternion(x["ax"], x["sp"] * e * 12) @ q; s = max(.001, 1 - ss(.55, 1.15, e))
        if x["spin"]: z = Quaternion((0, 1, 0), (HIT - t) * x["spin"] if u < 0 else -.10 * u); p = z @ p; q = z @ q
        key(x["o"], f, loc=C + w @ p * BIG, rot=w @ q, scale=s * BIG * x["k"]); b = tick + x["ph"]; on = (b % 6 < 1) if u < -.4 else (b % 3 < 2) if u < 0 or suck else b % 7 < 5; st.turn(x["arcs"], f, (tick * 2 + x["ph"]) % 3 if on else None)
    grow = ss(0, HIT, t); pulse = 1 + .15 * math.sin(t * 9); live = 1 - ss(.7, 1.6, e); boom = math.exp(-max(0, e) * 4) * (e >= 0); quiet = 1 - .75 * suck
    key(halo, f, loc=C + V((0, 1.6, 0)), rot=st.face, scale=3.2 + 2.2 * out(u / .3) * (u > 0) - 2.6 * suck + 5 * boom, a=((.10 * grow if u < 0 else .20 * pulse + .55 * math.exp(-u * 5)) + .8 * suck) * live + 1.0 * boom); key(flash, f, loc=C + V((0, -1.2, 0)), rot=st.face, scale=max(.01, 3.6 * out(u / .1) if 0 < u < 1 else 1.1 * suck + 7 * out(e / .08) * (e >= 0)), a=.9 * math.exp(-u * 13) * (u > 0) + .5 * suck + 1.0 * math.exp(-max(0, e) * 11) * (e >= 0))
    key(floor, f, scale=(5, 1.6, 1), a=(.25 * grow + .30 * pulse * (u > 0)) * quiet * live + .5 * boom); key(cracks, f, scale=max(.001, .75 * out(u / .22) * (u > 0) + .75 * out(e / .2) * (e > 0)) * (1 - ss(1.3, 1.95, e)))
    pt.data.energy = (90 * grow if u < 0 else 260 * pulse + 1400 * math.exp(-u * 7)) * quiet * live + 5200 * boom; pt.data.keyframe_insert("energy", frame=f)
    for i, x in enumerate(cores): g = out((e - i * .05) / .16); thin = 1 - ss(.75, 1.7, e - i * .06); st.turn(x["b"], f, tick + x["ph"] if e > i * .05 and thin > .02 else None); [key(o, f, loc=x["p"], scale=V((x["s"].x * thin * (1.35 - .35 * min(1, e * 4)), x["s"].y * thin, max(.01, x["s"].z * g)))) for o in x["b"]]
    for x in swirls: z = t - x["t"]; g = out(z / .35); key(x["o"], f, loc=(0, 1.0, .1) if z > 0 else (0, 0, -30), rot=Quaternion(UP, x["v"] * z), scale=V((x["s"] * (.5 + .7 * g + .5 * z), x["s"] * (.5 + .7 * g + .5 * z), x["s"] * g)) * max(.001, 1 - ss(.6, 1.35, z)) if z > 0 else .001)
    for x in dust: z = e - .04; g = out(z / 1.3); st.turn(x["b"], f, tick + x["ph"] if 0 < z < 1.9 else None); [key(o, f, loc=V((math.cos(x["a"]) * (1 + x["v"] * g), 2.6 + math.sin(x["a"]) * (.8 + x["v"] * .55 * g), -.25)), rot=x["rot"], scale=max(.001, x["s"] * (.35 + 1.1 * g) * (1 - ss(.8, 1.85, z)))) for o in x["b"]]
    for b in bolts:
        z = t - b["t"]; d = b["z"] - b["a"]; on = 0 <= z < b["life"]; st.turn(b["b"], f, tick if on else None)
        if on: [key(o, f, loc=b["a"], rot=UP.rotation_difference(d), scale=(d.length * 1.5, d.length * 1.5, d.length)) for o in b["b"]]
    for x in streaks: z = (t - x["t"]) / x["life"]; on = 0 < z < 1; key(x["o"], f, loc=C + x["d"] * (1.6 + x["v"] * out(z) * .8) if on else (0, 0, -30), rot=x["q"], scale=(x["L"] * (1 - z) ** .6 + .01, x["w"] * (1 - z), x["w"] * (1 - z)) if on else .001)
    for x in pull: z = (t - x["t"]) / .42; on = 0 < z < 1; key(x["o"], f, loc=C + x["d"] * x["r"] * (1 - z * z) if on else (0, 0, -30), rot=V((1, 0, 0)).rotation_difference(x["d"]), scale=(x["L"] * z + .01, .8, .8) if on else .001)
    for x in shards: k = (x["v"] * (out(u / .35) + .10 * u)) * (1 - .7 * suck) if e < 0 else x["v"] * (.35 + out(e / .2) + e * 2.6); key(x["o"], f, loc=C + x["d"] * k if u > 0 else (0, 0, -30), rot=Quaternion(x["ax"], x["sp"] * (u + 3 * max(0, e))), scale=x["s"] * (1 - ss(.7, 1.3, e)))
    for x in rocks: z = t - x["t"]; k = x["h"] * out(z / 1.6) + .08 * math.sin(t * 2 + x["h"] * 9); key(x["o"], f, loc=x["p"] + UP * k + (x["p"] - V((0, 0, -.2))).normalized() * (e * 11 if e > 0 else 0) if z > 0 else (0, 0, -30), rot=Quaternion(x["ax"], x["sp"] * z * (1 + 4 * (e > 0))), scale=x["s"] * (1 - ss(.7, 1.2, e)))      # ground pieces float while it hangs
    k = .20 * math.exp(-max(0, u) * 7) * (u >= 0) + .05 * suck + .48 * math.exp(-max(0, e) * 4) * (e >= 0); key(st.cam, f, loc=st.eye + V((rng.uniform(-k, k), .55 * ss(0, HIT, t) + 1.5 * ss(HIT, STOP, t) - 2.6 * out(e / .5) * (e > 0), rng.uniform(-k, k) * .8 + (k > .3) * .15)))
if len(A) > 3: st.still(OUT, int(float(A[3]) * st.fps) + 1, W)
elif OUT.endswith(".png"): st.sheet(OUT, (.6, 1.4, 1.62, 1.8, 2.8, 3.75, 3.95, 4.05, 4.2, 4.45, 4.9, 5.6))
else: st.film(OUT, W, 24)
