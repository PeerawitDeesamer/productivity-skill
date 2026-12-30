"""Sample relic (fierce, brass + blue lightning): Blender -b -P relic_clock.py -- out_dir. Pattern for any ornate hero that breaks: build, join, shatter, crawl."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, showcase as sc
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(OUT, exist_ok=True); sc.reset(); TAU = math.tau
sc.ramp(OUT, "Clock", {"trim": [(0, (46, 24, 8)), (.35, (140, 88, 24)), (.7, (232, 186, 74)), (1, (255, 242, 176))], "body": [(0, (10, 6, 5)), (.45, (30, 15, 8)), (.8, (92, 46, 16)), (1, (150, 84, 30))],
    "cut": [(0, (120, 70, 20)), (.5, (255, 196, 84)), (1, (255, 246, 206))], "arc": [(0, (16, 30, 220)), (.7, (30, 88, 255)), (.93, (70, 150, 255)), (1, (190, 226, 255))], "fire": [(0, (10, 20, 150)), (.3, (18, 60, 240)), (.6, (50, 140, 255)), (.85, (130, 210, 255)), (1, (232, 248, 255))], "line": [(0, (6, 8, 70)), (1, (6, 8, 70))], "dust": [(0, (22, 12, 14)), (.35, (52, 24, 20)), (.6, (118, 44, 18)), (.85, (220, 96, 26)), (1, (255, 176, 80))], "soot": [(0, (20, 8, 8)), (1, (20, 8, 8))], "stone": [(0, (90, 90, 98)), (1, (214, 212, 208))]})
p = []; T = lambda o, lo=.45, hi=.95: p.append(sc.paint(o, "trim", lo, hi, 1.6)); B = lambda o, lo=.0, hi=.9: p.append(sc.paint(o, "body", lo, hi, 3.2))
# big dial
B(sc.hoop(2.55, .62, .16)); [T(sc.hoop(r, w, d, .035)) for r, w, d in ((2.26, .13, .34), (2.42, .035, .24), (2.70, .035, .24), (2.86, .15, .38), (2.98, .05, .22))]
for i, s in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")): T(sc.around(sc.word(s, .40, .16, .014), 2.56, i / 12 * TAU, y=-.10), .6, 1)
for i in range(60):
    if i % 5: T(sc.around(sc.relief([[(-.012, -.13), (.012, -.13), (.012, .13), (-.012, .13)]], .12, .004), 2.56, i / 60 * TAU, y=-.09), .4, .8)
# star band, a little in front
B(sc.hoop(1.62, .34, .14, y=-.22)); [T(sc.hoop(r, .07, .24, .025, y=-.22)) for r in (1.44, 1.81)]; [T(sc.around(sc.relief([sc.star(4, .115, .34)], .12, .015), 1.62, i / 16 * TAU, y=-.31), .7, 1) for i in range(16)]
# heart: gears, thin rings, spokes
for r, x, z, y, n in ((.62, 0, 0, .0, 22), (.40, .72, -.52, .12, 16), (.46, -.70, .50, .14, 18), (.30, .62, .66, .10, 12)):
    T(sc.place(sc.relief([sc.gear(n, r), sc.oval(r * .62, r * .62)], .12, .014), x, z, y=y), .2, .8); T(sc.place(sc.hoop(r * .22, r * .16, .16, .02), x, z, y=y), .5, 1); [B(sc.place(sc.relief([[(-r * .05, 0), (r * .05, 0), (r * .07, r * .68), (-r * .07, r * .68)]], .08, .008), x, z, i / 5 * TAU, y=y), .5, 1) for i in range(5)]
[T(sc.hoop(r, .035, .08, .01, y=.05), .3, .8) for r in (.86, 1.02, 1.2)]
for i in range(8): B(sc.around(sc.relief([[(-.035, -.68), (.035, -.68), (.07, .68), (-.07, .68)]], .10, .012), 1.72, (i + .5) / 8 * TAU, y=.06), .3, 1)
# hands
T(sc.place(sc.relief([[(-.02, -.5), (.02, -.5), (.05, 0), (.075, 1.0), (0, 2.1), (-.075, 1.0), (-.05, 0)]], .07, .012), 0, 0, 0, y=-.42), .5, 1); T(sc.place(sc.relief([sc.oval(.13, .13)], .16, .03), y=-.42), .7, 1)
T(sc.place(sc.relief([[(-.03, -.3), (.03, -.3), (.06, 0), (.12, .8), (0, 1.35), (-.12, .8), (-.06, 0)]], .07, .012), turn=2.1, y=-.36), .4, .9)
# crown of gothic arches and spires over the top half
for i in range(-5, 6):
    a = i * .215; k = 1.25 - .09 * abs(i); T(sc.around(sc.relief([sc.arch(.50, .72 * k), [(x * .66, z * .8 + .06) for x, z in sc.arch(.50, .72 * k)]], .14, .018), 2.95, a), .3, .9); T(sc.around(sc.relief([[(-.045, 0), (.045, 0), (0, .62 * k)]], .09, .01), 2.95 + .66 * k, a), .5, 1)
    if i < 5: B(sc.around(sc.relief([[(-.05, 0), (.05, 0), (.05, .7), (0, 1.02), (-.05, .7)]], .12, .012), 2.95, a + .107), .4, 1)
relic = sc.join(p, "Dial"); sc.check(relic); pieces = sc.shatter(relic, 46, seed=4, impact=(1.3, 0, -1.6))
# broken outer orbit: arcs with ovals, already separate
q = []; T2 = lambda o, lo=.45, hi=1.: q.append(sc.paint(o, "trim", lo, hi, 1.4))
q.append(sc.paint(sc.hoop(4.5, .34, .14), "body", .1, .95, 2.6)); [T2(sc.hoop(r, .07, .26, .025)) for r in (4.32, 4.68)]; [T2(sc.around(sc.relief([sc.oval(.10, .19), sc.oval(.065, .15)], .22, .012), 4.5, i / 30 * TAU)) for i in range(30)]
orbit = sc.join(q, "Orbit"); sc.check(orbit); arcs = sc.shatter(orbit, 15, seed=8, sites=[(math.sin(i / 15 * TAU + .1 * (i % 2)) * 4.5, 0, math.cos(i / 15 * TAU + .1 * (i % 2)) * 4.5) for i in range(15)])
print("PIECES", len(pieces), len(arcs)); sc.check(*pieces[:3], pieces[-1], arcs[0]); print("TOTAL tris", sum(len(x.data.polygons) for x in pieces + arcs), "leaking pieces", sum(sc.leaks(x) > 0 for x in pieces + arcs))
for o in sorted(pieces + arcs, key=lambda x: -x.dimensions.length)[:24]:                                 # only the big pieces carry lightning, same as fx.relic
    n = max(3, min(8, int(o["volume"] * 90)))
    for s in range(3): c = sc.crawl(o, n, width=.015, length=12, step=.10, seed=s, name=f"{o.name}_arc{s}"); c.location = o.location
[sc.shard(f"Shard{i}", i, "stone", .3, 1) for i in range(5)]; sc.blade("Streak"); sc.blade("StreakGold", row="cut"); [sc.bolt(f"Bolt{i}", (0, 0, 0), (0, 0, 1), .012, seed=i) for i in range(4)]
sc.boil("Core", 8, h=5.2, r=.62, lumps=22, tris=2600, seed=11, outline=.045, voxel=.055, tongues=6); sc.boil("Dust", 8, h=1.7, r=.95, lumps=46, tris=2600, seed=21, row="dust", line="soot", outline=.022, voxel=.05, tongues=0, lump=.30, heat=-.36); [sc.swirl(f"Swirl{i}", t, a, b, h, w, seed=i) for i, (t, a, b, h, w) in enumerate(((1.4, 1.5, .5, 4.4, .42), (1.1, 2.3, .8, 3.0, .30), (1.6, 1.0, 1.7, 5.0, .26)))]; sc.fissure("Cracks", 10, 5.0, .09, "fire", 2); sc.dome(); bpy.data.objects.remove(relic); bpy.data.objects.remove(orbit); sc.export(os.path.join(OUT, "clock.glb")); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "clock.blend"), compress=True)
