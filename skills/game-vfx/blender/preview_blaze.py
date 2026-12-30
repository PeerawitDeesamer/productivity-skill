"""Moving preview of the solid-fire ultimate: Blender -b -P preview_blaze.py -- art_dir out.mp4|out.png [width] [seconds]
Beats: fists light -> fire pulled in -> first pillar, ground cracks -> vortex climbs -> second, larger eruption runs outward -> leaves thin and rising."""
import math, os, sys
import numpy as np
from mathutils import Vector as V, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy; from stage import Stage, ss, out
A = sys.argv[sys.argv.index("--") + 1:]; ART, OUT = map(os.path.abspath, A[:2]); W = int(A[2]) if len(A) > 2 else 1280
HIT, TWO, STOP, END = 1.3, 2.7, 4.3, 5.4; st = Stage(ART, "blaze.blend", END, cam=(0, -12.5, .9), look=(0, 0, 3.9), lens=26); st.dark(bloom=.35, key=(1, .8, .62), rim=(1, .35, .12), threshold=.95, size=.5); key, card = st.key, st.card; rng = np.random.default_rng(4); FIRE, RED = (1, .30, .03), (1, .06, .01); UP = V((0, 0, 1)); Y = -3.6
st.dummy((0, Y, 0), 1.0, (-.95, .95))
def fire(kind, **k): return dict(b=st.book([f"{kind}_{i}" for i in range(1, 9)]), **k)
fists = [fire("Fist", p=V((x, Y - .12, .98)), rot=Quaternion((0, 1, 0), x * .25), s=.62, ph=i * 3) for i, x in enumerate((-.98, .98))]
main = [fire("Column", p=V((x, y, -.25)), rot=Quaternion(UP, a), s=V((w, w, h)), ph=i * 3, t=HIT + d) for i, (x, y, a, w, h, d) in enumerate(((0, 2.6, 4, 1.7, 1.75, 0), (-1.6, 2.0, 0, 1.15, 1.25, .05), (1.65, 2.1, 2, 1.2, 1.35, .08)))]
wall = [fire("Column", p=V((math.cos(a) * r, 1.4 + math.sin(a) * r * .55, -.25)), rot=Quaternion(UP, a * 3), s=V((w, w, w * rng.uniform(.8, 1.15))), ph=i * 2, t=TWO + .02 + abs(math.cos(a)) * r * .035) for i, (a, r, w) in enumerate(((.25, 4.6, 1.0), (2.9, 4.8, 1.05), (.7, 6.2, 1.35), (2.45, 6.4, 1.3), (-.12, 7.0, 1.2), (3.3, 7.2, 1.15), (1.57, 5.5, 2.0)))]
ring = [fire("Fist", a=i / 16 * math.tau + rng.uniform(-.12, .12), v=rng.uniform(.9, 1.15), rot=Quaternion(UP, i), s=rng.uniform(.7, 1.25), ph=i * 2) for i in range(16)]
bits = [fire("Fist", d=V((rng.normal(), rng.normal() * .6 - .3, rng.uniform(.4, 2.2))).normalized(), v=rng.uniform(4, 11), s=rng.uniform(.10, .36), ph=i, t=(HIT if i < 14 else TWO) + rng.uniform(0, .15) + (rng.uniform(.3, 1.3) if i % 3 == 0 else 0), ax=V(rng.normal(size=3)).normalized()) for i in range(40)]
swirls = [dict(o=st.copy(f"Swirl{i % 3}"), v=(4.6, -3.4, 5.6, -4.8)[i], s=(1.35, 1.45, 1.4, 1.75)[i], t=(HIT + .25, HIT + .45, HIT + .6, TWO)[i]) for i in range(4)]
streaks = [dict(o=st.copy("Streak"), d=(d := V((math.cos(i * 2.4), rng.uniform(-.7, .2), abs(math.sin(i * 2.4)) + .1)).normalized()), q=V((1, 0, 0)).rotation_difference(d), t=(HIT if i < 30 else TWO) + rng.uniform(0, .10), v=rng.uniform(6, 14) * (1 if i < 30 else 1.5), L=rng.uniform(1.2, 3.4) * (1 if i < 30 else 1.8), w=1 if i < 30 else 2, life=rng.uniform(.4, .8)) for i in range(84)]
pull = [dict(o=st.copy("Streak"), d=V((math.cos(i * 2.4), rng.uniform(-.5, .4), abs(math.sin(i * 2.4)) * .9 + .05)).normalized(), r=rng.uniform(4, 8), t=T + rng.uniform(-.38, -.18), L=rng.uniform(.8, 2)) for T in (HIT, TWO) for i in range(26)]
rocks = [dict(o=st.copy(f"Shard{i % 4}"), v=V((rng.normal() * 3.4, rng.normal() * 2 - .8, rng.uniform(5, 11))), ax=V(rng.normal(size=3)).normalized(), s=rng.uniform(.10, .5), t=HIT if i < 22 else TWO) for i in range(56)]
halo, floor, cracks = card("glow", FIRE), card("glow", RED), st.copy("Cracks"); floor.location = (0, -1.2, .02); cracks.location = (0, Y + .5, .03); pt = st.lamp("POINT", (0, Y - 1.9, 1.3), 0, (1, .42, .10), shadow_soft_size=.8)
def pop(z): return 0 if z <= 0 else 1 + 1.6 * (min(1, z) - 1) ** 3 + .6 * (min(1, z) - 1) ** 2
def show(x, f, on, **k): st.turn(x["b"], f, f // 2 + x["ph"] if on else None); [key(o, f, **k) for o in x["b"] if on]
for f in range(1, st.n + 1):
    t = (f - 1) / st.fps; u, e, w2 = t - HIT, t - STOP, t - TWO; live = 1 - ss(0, .9, e); hush = ss(TWO - .38, TWO - .05, t) * (w2 < 0)                                     # the fire ducks before the second eruption
    for x in fists: g = ss(.10, .5, t) * (1 - ss(.5, .9, e)) * (1 + .7 * ss(.7, HIT, t)); show(x, f, g > .01, loc=x["p"] - UP * .28 * g, rot=x["rot"], scale=max(.001, x["s"] * g))
    for i, x in enumerate(main): g = pop((t - x["t"]) / .20) * (1 - .55 * hush) * (1 + .75 * out(w2 / .18) * (w2 > 0)); w = (1 - ss(0, .85, e - i * .08)) * (1 + .12 * hush); show(x, f, g > 0 and w > .02, loc=x["p"] + UP * 3 * ss(0, .9, e), rot=x["rot"], scale=V((x["s"].x * w * (1 + .3 * out(w2 / .18) * (w2 > 0)), x["s"].y * w, max(.01, x["s"].z * g * (1 + .25 * ss(0, .7, e))))))
    for i, x in enumerate(wall): g = pop((t - x["t"]) / .24); w = 1 - ss(0, .8, e - i * .04); show(x, f, g > 0 and w > .02, loc=x["p"] + UP * 2.5 * ss(0, .9, e), rot=x["rot"], scale=V((x["s"].x * w, x["s"].y * w, max(.01, x["s"].z * g))))
    for x in ring:                                                                                                                                                   # a ring of fire that runs outward at each eruption
        z = u if w2 < 0 else w2; far = (3.4 if w2 < 0 else 7.5) * out(z / .9) * x["v"] + 1.2; g = pop(z / .15) * (1 - ss(.45, 1.1, z)) if z > 0 else 0; p = V((math.cos(x["a"]) * far, .4 + math.sin(x["a"]) * far * .6, -.12)); g *= not (p.y < Y + 1.2 and abs(p.x) < 1.5); show(x, f, g > .02, loc=p, rot=x["rot"], scale=max(.001, x["s"] * g * (1 if w2 < 0 else 1.35)))
    for x in bits: z = t - x["t"]; g = (1 - ss(.4, 1.3, z)) * (z > 0); show(x, f, g > .02, loc=V((0, 0, 2.2)) + x["d"] * x["v"] * out(z / 1.3) * .8, rot=Quaternion(x["ax"], z * 2), scale=max(.001, x["s"] * g))
    for x in swirls: z = t - x["t"]; g = out(z / .5) if z > 0 else 0; k = x["s"] * (1 - .25 * hush); tall = 1 + .75 * out(w2 / .25) * (w2 > 0); w = 1 - ss(-.1, .7, e); key(x["o"], f, loc=(0, 2.4, .05 + 2 * ss(0, .8, e)) if g and w > .01 else (0, 0, -30), rot=Quaternion(UP, x["v"] * z), scale=V((k * (.6 + .4 * g) * w, k * (.6 + .4 * g) * w, k * .8 * g * tall)) if g and w > .01 else .001)
    for x in streaks: z = (t - x["t"]) / x["life"]; on = 0 < z < 1; key(x["o"], f, loc=V((0, 0, 2)) + x["d"] * (1 + x["v"] * out(z)) if on else (0, 0, -30), rot=x["q"], scale=(x["L"] * (1 - z) + .01, x["w"] * (1.2 - z), x["w"] * (1.2 - z)) if on else .001)
    for x in pull: z = (t - x["t"]) / .32; on = 0 < z < 1; key(x["o"], f, loc=V((0, Y + .4, 1.1)) + x["d"] * x["r"] * (1 - z * z) if on else (0, 0, -30), rot=V((1, 0, 0)).rotation_difference(x["d"]), scale=(x["L"] * z + .01, .8, .8) if on else .001)
    for x in rocks: z = t - x["t"]; key(x["o"], f, loc=V((0, 0, .1)) + x["v"] * z + V((0, 0, -5.5)) * z * z if 0 < z < 2.1 else (0, 0, -30), rot=Quaternion(x["ax"], z * 6), scale=x["s"])
    b = 1 + .1 * math.sin(t * 13); kick = math.exp(-u * 6) * (u > 0) + 1.5 * math.exp(-max(0, w2) * 5) * (w2 > 0); key(halo, f, loc=(0, 3.5, 4), rot=st.face, scale=(8, 8, 1), a=(.08 * ss(.2, HIT, t) if u < 0 else (.20 + .08 * (w2 > 0)) * b * (1 - .6 * hush) + .4 * kick) * live); key(floor, f, scale=(8, 3.6, 1), a=(.18 * ss(.2, HIT, t) if u < 0 else .5 * b) * live); key(cracks, f, scale=max(.001, (.62 * out(u / .2) * (u > 0) + .75 * out(w2 / .22) * (w2 > 0)) * (1 - ss(.3, 1.0, e))))
    pt.data.energy = (60 * ss(.2, HIT, t) if u < 0 else 150 * b * (1 - .5 * hush) + 140 * kick) * live; pt.data.keyframe_insert("energy", frame=f); k = .16 * math.exp(-max(0, u) * 6) * (u >= 0) + .34 * math.exp(-max(0, w2) * 4.5) * (w2 >= 0) + .02 * (0 < u < STOP - HIT); key(st.cam, f, loc=st.eye + V((rng.uniform(-k, k), .8 * ss(0, HIT, t) + .7 * ss(HIT, TWO, t) - 2.2 * out(w2 / .5) * (w2 > 0), rng.uniform(-k, k) * .8 + (k > .3) * .1)))
if len(A) > 3: st.still(OUT, int(float(A[3]) * st.fps) + 1, W)
elif OUT.endswith(".png"): st.sheet(OUT, (.5, 1.2, 1.34, 1.45, 1.8, 2.3, 2.65, 2.75, 2.9, 3.3, 4.2, 4.8))
else: st.film(OUT, W, 24)
