"""Soft white particle pictures for game-vfx, tinted by the theme in game: Blender -b -P pictures.py -- out_dir
glow, star, ring (512) and smoke (1024, 4x4 flipbook). flame (1024, 4x4) too. Every picture fades to exactly 0 before its border."""
import bpy, os, sys, math
import numpy as np
OUT = os.path.abspath(sys.argv[sys.argv.index("--") + 1]); os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(7)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def grid(n): a = (np.arange(n) + .5) / n * 2 - 1; return np.meshgrid(a, a)
def save(name, L, A, bg=None):
    n = A.shape[0]; p = np.ones((n, A.shape[1], 4), np.float32); p[..., :3] = np.clip(L, 0, 1)[..., None] if np.ndim(L) == 2 else L; p[..., 3] = np.clip(A, 0, 1)
    im = bpy.data.images.new(name, A.shape[1], n, alpha=True); im.alpha_mode = "STRAIGHT"; im.pixels.foreach_set(p[::-1].ravel()); im.filepath_raw = os.path.join(OUT, name + ".png"); im.file_format = "PNG"; im.save()
X, Y = grid(512); r = np.hypot(X, Y); one = np.ones_like(r); edge = 1 - ss(.72, .98, r); pics = {}
pics["glow"] = (one, (.62 * np.exp(-(r / .20) ** 2) + .38 * np.exp(-(r / .44) ** 2)) * edge)
def ray(a, b, w, l): return np.exp(-(np.abs(b) / (w * (1.02 - np.clip(np.abs(a) / l, 0, 1)))) ** 1.6) * (1 - ss(.05, l, np.abs(a)))
d = math.sqrt(.5); pics["star"] = (one, np.clip(ray(X, Y, .030, .92) + ray(Y, X, .030, .92) + .5 * ray((X + Y) * d, (X - Y) * d, .02, .45) + .5 * ray((X - Y) * d, (X + Y) * d, .02, .45) + .8 * np.exp(-(r / .10) ** 2) + .22 * np.exp(-(r / .30) ** 2), 0, 1) * edge)
pics["ring"] = (one, np.where(r > .84, np.exp(-((r - .84) / .035) ** 2), .55 * np.exp(-((r - .84) / .05) ** 2) + .45 * np.exp(-((r - .84) / .22) ** 2)) * (1 - ss(.93, .99, r)))
# smoke: one 3D cloud volume, frames slide through it so it rolls instead of jumping
n = 96; k = np.fft.fftfreq(n) * n; KX, KY, KZ = np.meshgrid(k, k, k, indexing="ij"); K = np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2); K[0, 0, 0] = 1
vol = np.real(np.fft.ifftn(np.fft.fftn(rng.normal(size=(n, n, n))) * K ** -2.1 * (K > 1.5) * np.exp(-(K / 26) ** 2))); vol = (vol - vol.mean()) / vol.std()
def sample(x, y, z):
    c = [np.asarray(q) % n for q in (x, y, z)]; i = [np.floor(q).astype(int) % n for q in c]; f = [q - np.floor(q) for q in c]; f = [q * q * (3 - 2 * q) for q in f]; v = 0
    for a in (0, 1):
        for b in (0, 1):
            for e in (0, 1): v = v + vol[(i[0] + a) % n, (i[1] + b) % n, (i[2] + e) % n] * (f[0] if a else 1 - f[0]) * (f[1] if b else 1 - f[1]) * (f[2] if e else 1 - f[2])
    return v
S = 256; x, y = grid(S); L = np.zeros((1024, 1024)); A = np.zeros((1024, 1024))
def density(x, y, t):
    g = .52 + .26 * t ** .6; rr = np.hypot(x, y) / g; v = sample(x / g * 17 + 40, y / g * 17 + 40, 6 + t * 11)
    return ss(-.05, .75, 1.05 - rr + .23 * v - .30 * t ** 2) * (1 - ss(.74, .95, np.hypot(x, y)))
for i in range(16):
    t = i / 15; q = density(x, y, t); lit = q - density(x + .07, y + .10, t); a, b = divmod(i, 4)          # lit from the upper left
    L[a * S:(a + 1) * S, b * S:(b + 1) * S] = .80 - .34 * lit * 1.4 - .10 * q + .12 * (1 - q); A[a * S:(a + 1) * S, b * S:(b + 1) * S] = q * (.92 - .1 * t) * (1 - ss(.55, 1, t))
pics["smoke"] = (L, A)
# flame: tongues licked upward through the same volume; bright heart, torn soft edge
L = np.zeros((1024, 1024)); A = np.zeros((1024, 1024))
for i in range(16):
    t = i / 15; up = (1 - y) / 2                                                    # 0 at the foot, 1 at the top (y runs down the picture)
    q = np.zeros_like(x)
    for j, (cx, w, h, z0) in enumerate(((0, .40, .92, 8), (-.24, .24, .66, 34), (.25, .22, .58, 61))):          # three tongues that melt together
        warp = .17 * ss(0, .5, up) * sample(x * 10 + z0, up * 30 - t * 34 + z0, z0 + t * 9); v = sample(x * 26 + z0, up * 34 - t * 44, z0 + 7 + t * 12); k = np.clip(up / (h * (1 - .22 * t)), 0, 1)
        prof = w * np.sin(np.pi * k ** .62) ** .9 * (1 - k) ** .25 + 1e-3; q = np.maximum(q, ss(0, .75, 1 - np.abs(x - cx * (1 - .5 * k) + warp) / prof + .26 * v * ss(.05, .5, k)) * ss(0, .10, k) * (1 - ss(.86, 1, k)))
    q = q * ss(.03, .36, up) * (1 - ss(.82, .97, up)) * (1 - ss(.78, .97, np.abs(x)))
    a, b = divmod(i, 4); L[a * S:(a + 1) * S, b * S:(b + 1) * S] = .45 + .55 * ss(.35, 1, q) * (1 - .55 * up); A[a * S:(a + 1) * S, b * S:(b + 1) * S] = q * ss(0, .12, t + .05) * (1 - ss(.55, 1, t))
pics["flame"] = (L, A)
for k_, (l, a) in pics.items(): save("vfx_soft_" + k_, l, a); print("CHECK", k_, "border alpha", round(float(max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max())), 4))
bg = np.array([.09, .07, .13]); tint = np.array([1, .45, .68]); cells = []
for k_ in ("glow", "star", "ring", "smoke", "flame"):
    l, a = pics[k_]; l, a = (l[::2, ::2], a[::2, ::2]) if len(a) == 1024 else (l, a); cells.append(bg * (1 - a[..., None]) + tint * l[..., None] * a[..., None])
sh = np.concatenate(cells, 1).astype(np.float32); save("pictures_sheet", sh, np.ones(sh.shape[:2])); print("SHEET done")
