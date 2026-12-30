"""Sample solid flames (fierce): Blender -b -P flame_blaze.py -- out_dir. Column = pillar around the player, Fist = tight fire for a hand or projectile."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, showcase as sc
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(OUT, exist_ok=True); sc.reset()
sc.ramp(OUT, "Blaze", {"fire": [(0, (214, 44, 14)), (.22, (240, 84, 16)), (.42, (255, 140, 22)), (.62, (255, 194, 34)), (.85, (255, 232, 72)), (1, (255, 250, 178))], "line": [(0, (150, 26, 8)), (1, (150, 26, 8))], "cut": [(0, (120, 14, 4)), (.4, (255, 70, 10)), (.8, (255, 190, 50)), (1, (255, 246, 190))], "arc": [(0, (255, 90, 16)), (1, (255, 226, 120))], "body": [(0, (30, 14, 12)), (1, (110, 50, 34))]})
a = sc.boil("Column", 8, h=4.6, r=.95, lumps=26, tris=3200, seed=3, outline=.05, voxel=.06, tongues=7, heat=-.13); b = sc.boil("Fist", 8, h=1.5, r=.42, lumps=12, tris=1500, seed=5, outline=.032, voxel=.032, tongues=5); sc.check(a[0], a[4], b[0])
[sc.swirl(f"Swirl{i}", t, a, b, h, w, seed=i, outline=.04, licks=20) for i, (t, a, b, h, w) in enumerate(((1.5, 2.1, 1.1, 6.2, .60), (1.2, 2.5, 1.5, 4.0, .50), (1.8, 1.6, 2.2, 7.4, .46)))]; sc.fissure("Cracks", 11, 5.4, .12, "cut", 4); sc.blade("Streak", row="arc"); [sc.shard(f"Shard{i}", i, "body", .2, .9, .5) for i in range(4)]
sc.export(os.path.join(OUT, "blaze.glb")); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "blaze.blend"), compress=True)
