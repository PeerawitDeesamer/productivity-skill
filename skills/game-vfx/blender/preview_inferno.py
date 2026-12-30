"""Moving preview of Inferno (fierce): Blender -b -P preview_inferno.py -- art_dir out.mp4 [width=1280]"""
import math, os, sys
import numpy as np
from mathutils import Vector as V, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from stage import Stage, ss, out
A = sys.argv[sys.argv.index("--") + 1:]; ART, OUT = map(os.path.abspath, A[:2]); W = int(A[2]) if len(A) > 2 else 1280
HIT, STOP, R = .9, 3.5, 2.5; st = Stage(ART, "inferno.blend", 5.2, look=(0, 0, 1.45), cam=(0, -8.4, 2.7)); key, card = st.key, st.card; rng = np.random.default_rng(9); Z = Quaternion((0, 0, 1), 1).axis
HOT, MAIN, DEEP, ASH = (1, .56, .16), (1, .17, .02), (.75, .05, .008), (.035, .022, .024)
hero = st.copy("Meteor"); heat = [n for n in hero.data.materials[0].node_tree.nodes if n.name == "HEAT"][0].inputs[1]; pt = st.lamp("POINT", (0, -1.3, 1.6), 0, (1, .34, .08), shadow_soft_size=.6)
edge, w1, w2, last, floor, core, beam = card("ring", MAIN), card("ring", HOT), card("ring", MAIN), card("ring", DEEP), card("glow", MAIN), card("glow", MAIN), card("glow", HOT)
for i, o in enumerate((floor, edge, w1, w2, last)): o.location.z = .02 + i * .006
fangs = []
for i in range(17):
    q = ((i + .5) / 17) ** .6; a = i * 2.39996 + .5; r = R * (.34 + .56 * q); fangs.append(dict(o=st.copy("Fang"), p=V((math.cos(a) * r, math.sin(a) * r, 0)), s=(1.35 - .75 * q) * rng.uniform(.75, 1.2), t=HIT + .03 + q * .16, rot=Quaternion((0, 0, 1), a) @ Quaternion((0, 1, 0), rng.uniform(.30, .62))))
debris = [dict(o=st.copy("Rock"), v=V((rng.normal() * 1.9, rng.normal() * 1.5, rng.uniform(3.2, 7))), ax=V(rng.normal(size=3)).normalized(), sp=rng.uniform(4, 11), s=rng.uniform(.10, .34)) for i in range(26)]
smoke = [dict(o=card("smoke", ASH, False), a=i * 2.4, r=rng.uniform(1.2, 3.0), t=HIT + rng.uniform(0, .25), life=rng.uniform(1.3, 2.2), s=rng.uniform(.9, 1.7), h=rng.uniform(.3, 1.2)) for i in range(22)]
flame = []
for i in range(46):                                                             # tail while falling, burst at the hit, then fires that keep burning at the roots
    k = "tail" if i < 12 else "burst" if i < 26 else "burn"; a = i * 2.39996; r = rng.uniform(.5, 1.1) if k != "burn" else rng.uniform(.8, 2.1)
    flame.append(dict(o=card("flame", HOT if i % 3 == 0 else MAIN), k=k, p=V((math.cos(a) * r, math.sin(a) * r * .8, 0)), t={"tail": .5 + i * .035, "burst": HIT + rng.uniform(0, .12), "burn": HIT + .25 + rng.uniform(0, 2.2)}[k], life=rng.uniform(.5, .9) if k != "tail" else .4, s=rng.uniform(.5, 1.0)))
ember = [dict(o=card("glow", HOT if i % 2 else MAIN), p=V((rng.normal() * 1.1, rng.normal() * .9, .1)), t=HIT + (rng.uniform(0, .15) if i < 40 else rng.uniform(.2, 3.4)), life=rng.uniform(.9, 1.9), v=V((rng.normal() * 1.1, rng.normal() * .8, rng.uniform(1.1, 2.6))) * (1.7 if i < 40 else .75), s=rng.uniform(.014, .04), ph=rng.uniform(0, 6)) for i in range(110)]
tilt = Quaternion((0, 1, 0), .22); shake = np.random.default_rng(2)
for f in range(1, st.n + 1):
    t = (f - 1) / st.fps; u = t - HIT; e = t - STOP; live = 1 - ss(STOP, STOP + 1, t); pulse = 1 + .16 * math.sin(t * 5)
    key(edge, f, scale=R / .84, a=1.1 * ss(0, .2, t) * live * (1 if u < 0 else .35)); key(floor, f, scale=R * 1.35, a=(.2 * ss(0, HIT, t) if u < 0 else .34 * pulse + .9 * math.exp(-u * 3)) * live)
    key(w1, f, scale=max(.01, R * 2.3 * out(u / .55)) / .84, a=2.0 * (1 - ss(0, .55, u)) * (u >= 0)); key(w2, f, scale=max(.01, R * 1.7 * out((u - .1) / .8)) / .84, a=1.3 * (1 - ss(.1, .9, u)) * (u >= .1)); key(last, f, scale=max(.01, R * 1.5 * out(e / .9)) / .84, a=1.0 * (1 - ss(0, .9, e)) * (e >= 0))
    fall = max(0, min(1, (t - .52) / (HIT - .52))); down = (1 - fall ** 1.6) * 7.5; sink = ss(.05, 1.3, e) * 4.8                          # speeds up into the ground, sinks at the end
    where = V((down * -.28, 0, .72 + down - (.10 * math.exp(-u * 9) if u >= 0 else 0) - sink)); key(hero, f, loc=where if t > .5 else (0, 0, 40), rot=tilt, scale=.98)
    heat.default_value = 2.6 if u < 0 else 1.7 * pulse + 3.2 * math.exp(-u * 2.2); heat.keyframe_insert("default_value", frame=f)
    key(core, f, loc=(where.x * .5, .9, max(.9, where.z) if t > .5 else 40), rot=st.face, scale=2.1 if u < 0 else 2.0 + 1.6 * out(u / .25), a=(.5 if u < 0 else .16 * pulse + .85 * math.exp(-u * 4)) * live); key(beam, f, loc=(0, 1, 3), rot=st.face, scale=(.6 * (1 - .6 * ss(0, .5, u)), 6, 1), a=1.3 * (u >= 0) * (1 - ss(.04, .55, u)))
    pt.data.energy = (60 * fall if u < 0 else 110 * pulse + 900 * math.exp(-u * 4)) * live; pt.data.keyframe_insert("energy", frame=f)
    for x in fangs: z = (t - x["t"]) / .17; g = 1 + 1.9 * (min(1, z) - 1) ** 3 + .9 * (min(1, z) - 1) ** 2 if z > 0 else 0; up = x["rot"] @ V((0, 0, 1)); key(x["o"], f, loc=x["p"] - V((0, 0, x["s"] * .17)) - up * x["s"] * 1.15 * (1 - g) - V((0, 0, sink * .8)) if z > 0 else (0, 0, -9), rot=x["rot"], scale=x["s"])
    for x in debris: z = u - .02; p = V((0, 0, .3)) + x["v"] * z + V((0, 0, -5.2)) * z * z; key(x["o"], f, loc=p if 0 < z else (0, 0, -9), rot=Quaternion(x["ax"], x["sp"] * z), scale=x["s"] * (1 - ss(1.3, 1.7, z)))
    for x in smoke: z = (t - x["t"]) / x["life"]; g = out(z); key(x["o"], f, loc=(math.cos(x["a"]) * x["r"] * g, math.sin(x["a"]) * x["r"] * g * .8 + .2, max(.35 + x["h"] * g, x["s"] * (.5 + g) * .8)), rot=st.face @ Quaternion((0, 0, 1), x["a"] + z * .5), scale=x["s"] * (.5 + g), a=.62 * ss(0, .1, z) * (1 - ss(.45, 1, z)), cell=max(0, z) * 15)
    for x in flame:
        z = (t - x["t"]) / x["life"]; on = 0 < z < 1
        if x["k"] == "tail": p = V((where.x - .1 + x["p"].x * .5, x["p"].y * .4 - .3, where.z + .7 + z * .8)); s = 1.25 * x["s"] + .3
        elif x["k"] == "burst": p = x["p"] * (.6 + 1.3 * out(z)) + V((0, 0, .75 + z * .5)); s = x["s"] * 1.5
        else: p = x["p"] + V((0, -.1, .42 + z * .2)); s = x["s"] * .72
        p.z = max(p.z, s * .97 + .03)                                           # a card that dips into the ground is cut in a hard line
        key(x["o"], f, loc=p, rot=st.face, scale=(s * .95, s, 1), a=(1.5 if x["k"] != "burn" else 1.15) * on * ss(0, .12, z) * (1 - ss(.75, 1, z)) * (live if x["k"] == "burn" else 1), cell=max(0, z) * 15)
    for x in ember: z = t - x["t"]; g = (1 - math.exp(-1.5 * max(0, z))) / 1.5; key(x["o"], f, loc=x["p"] + x["v"] * g * 1.5 + V((.16 * math.sin(z * 4 + x["ph"]), 0, .35 * max(0, z))), rot=st.face, scale=x["s"] * 2.2, a=4.5 * (z > 0) * ss(0, .06, z) * (1 - ss(x["life"] * .5, x["life"], z)))
    k = .11 * math.exp(-max(0, u) * 6) * (u >= 0); key(st.cam, f, loc=st.eye + V((shake.uniform(-k, k), 0, shake.uniform(-k, k))))
st.film(OUT, W, 24 if W > 900 else 8)
