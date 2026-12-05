#!/usr/bin/env python3
"""More nonsense for the strange dreams, batch 3 (the owner, 5 December: "add more nonsense dream
textures"): animal skins, wrong and bright. Seamless 1024 x 1024 tiles for materials/livingcity/dreams/,
picked at random by LC.DreamNonsense (LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is
tiles.py's.

Run: python3 _dev/posters/tiles3.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, noise, over, ramp, seam, to_arr, to_img  # noqa: E402
from tiles2 import scatter  # noqa: E402


def bands(seed, k0, along, across):
    """Stripes that wobble and fork, running top to bottom: noise kept only near k0 stripes a tile
    (along: how fast a stripe wanders down its length; across: how uneven the spacing is)."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(N) * N
    fx, fy = np.meshgrid(f, f)
    amp = np.exp(-((np.abs(fx) - k0) ** 2 / (2 * across ** 2) + fy ** 2 / (2 * along ** 2)))
    z = np.fft.ifft2(amp * np.exp(1j * r.uniform(0, 2 * np.pi, (N, N)))).real
    return z / z.std()


def mix(a, b, m):
    return np.array(a, float) * (1 - m[..., None]) + np.array(b, float) * m[..., None]


# ---- batch 8: animal skins ------------------------------------------------------------------------

def zebra():
    """A zebra: black stripes that fork and wobble."""
    z = bands(301, 7, 2.4, 1.1) + (noise(302, 1.0, 70) - 0.5) * 0.2
    m = np.clip(z * 12 + 0.5, 0, 1)
    hair = noise(303, 1.2, 50)
    return to_img(mix((246, 242, 232), (20, 18, 22), m) * (0.9 + 0.2 * hair)[..., None])


def giraffe():
    """A giraffe: brown patches, a cream net between them."""
    r = np.random.default_rng(311)
    x, y = grid()
    x = x + (noise(312, 2.6, 2, 14) - 0.5) * 90
    y = y + (noise(313, 2.6, 2, 14) - 0.5) * 90
    d1 = np.full((N, N), 1e9)
    d2 = np.full((N, N), 1e9)
    for px, py, _ in scatter(r, 4000, lambda n: 84, 1.0):
        dx = np.abs(x - px) % N
        dy = np.abs(y - py) % N
        d = np.hypot(np.minimum(dx, N - dx), np.minimum(dy, N - dy))
        d2 = np.where(d < d1, d1, np.minimum(d2, d))
        d1 = np.minimum(d1, d)
    net = 1 - np.clip((d2 - d1 - 20) / 5, 0, 1)
    patch = ramp(np.clip(d1 / 120, 0, 1), [(0, (112, 54, 18)), (0.6, (164, 88, 30)), (1, (204, 124, 48))])
    hair = noise(314, 1.2, 50)
    return to_img(mix(patch, (240, 220, 168), net) * (0.9 + 0.2 * hair)[..., None])


def tigerstripe():
    """A tiger: orange, with black flames."""
    z = bands(321, 6, 2.3, 1.7) + (noise(322, 1.0, 70) - 0.5) * 0.2
    m = np.clip((z - 0.42) * 10 + 0.5, 0, 1)
    belly = noise(323, 3.0, 1, 3)
    base = ramp(belly, [(0, (212, 80, 6)), (0.5, (244, 136, 20)), (0.78, (252, 190, 86)), (1, (255, 238, 204))])
    fur = bands(324, 90, 10, 40) * 0.05 + 1
    return to_img(mix(base * fur[..., None], (22, 14, 12), m))


def peacock():
    """A peacock's tail: rows of feather eyes, teal and gold."""
    barbs = bands(332, 50, 6, 16)
    base = np.array([6, 64, 66.0]) + barbs[..., None] * np.array([3, 12, 7.0])
    c = Canvas()
    S = c.ss
    cells = [(i * 256 + (128 if j % 2 else 0), j * 256 + 128) for j in range(4) for i in range(4)]
    for px, py in cells:
        def fan(d, cx, cy):
            bx, by = cx, cy + 170 * S
            for k in range(-24, 25):
                a = -math.pi / 2 + k * 0.045
                L = (330 - abs(k) * 3.5) * S
                col = (176, 196, 44, 170) if k % 2 else (22, 150, 112, 170)
                d.line((bx, by, bx + math.cos(a) * L, by + math.sin(a) * L), fill=col, width=int(3 * S))

        c.each(px, py, 360, fan)
    for px, py in cells:
        def eye(d, cx, cy):
            def e(ox, oy, rx, ry, col):
                d.ellipse((cx + (ox - rx) * S, cy + (oy - ry) * S, cx + (ox + rx) * S, cy + (oy + ry) * S), fill=col + (255,))

            e(0, 6, 75, 93, (60, 40, 10))
            e(0, 6, 70, 88, (214, 156, 34))
            e(0, 2, 57, 72, (124, 200, 46))
            e(0, -6, 45, 54, (14, 178, 200))
            e(0, -12, 32, 30, (24, 26, 118))
            e(0, 15, 13, 12, (14, 178, 200))
            e(-12, -24, 8, 5, (120, 136, 232))

        c.each(px, py, 110, eye)
    return to_img(over(base, c.done()))


def fishscales():
    """A fish: overlapping scales, mother of pearl."""
    r = np.random.default_rng(341)
    cols, rows = 6, 12
    dx, dy = N / cols, N / rows
    R = dx * 0.56
    pearl = [(246, 214, 228), (212, 232, 246), (220, 246, 228), (244, 236, 208), (228, 216, 246), (206, 240, 238)]
    pick = [[int(r.integers(len(pearl))) for _ in range(rows)] for _ in range(cols)]
    c = Canvas(bg=(200, 210, 230, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    # (from the foot up, so each row lies over the one below it, round the edges too)
    for j in range(rows + 2, -4, -1):
        for i in range(-2, cols + 2):
            cx, cy = (i * dx + dx / 4 + (dx / 2 if j % 2 else 0)) * S, j * dy * S
            col = pearl[pick[i % cols][j % rows]]

            def e(oy, rad, fill):
                d.ellipse((cx - rad * S, cy + (oy - rad) * S, cx + rad * S, cy + (oy + rad) * S), fill=fill)

            e(12, R + 4, (40, 50, 90, 90))
            e(0, R + 3, (84, 92, 128, 255))
            e(0, R, tuple(int(v * 0.8) for v in col) + (255,))
            e(R * 0.08, R * 0.86, col + (255,))
            e(R * 0.36, R * 0.5, tuple(min(255, v + 12) for v in col) + (255,))
            for k in range(-3, 4):
                a = math.pi / 2 + k * 0.24
                d.line((cx, cy + R * 0.1 * S, cx + math.cos(a) * R * 0.9 * S, cy + math.sin(a) * R * 0.9 * S), fill=(110, 110, 150, 70), width=int(2 * S))
    out = to_arr(c.done())
    n = noise(342, 3.0, 1, 4)
    sheen = ramp((n * 3) % 1.0, [(0, (255, 150, 200)), (0.25, (110, 220, 240)), (0.5, (250, 240, 140)), (0.75, (190, 150, 250)), (1, (255, 150, 200))])
    return to_img((out * 0.7 + sheen * 0.3) * (0.9 + 0.2 * noise(343, 2.0, 1, 6))[..., None])


def feathers():
    """A parrot: feathers over feathers, every colour it has."""
    r = np.random.default_rng(351)
    cols, rows = 8, 8
    dx, dy = N / cols, N / rows
    hues = [(222, 40, 44), (242, 120, 28), (250, 208, 40), (134, 204, 48), (28, 160, 92), (20, 170, 204), (40, 92, 222), (136, 72, 204)]
    jit = [[(r.uniform(-0.13, 0.13), r.uniform(0.92, 1.08), int(r.integers(0, 2))) for _ in range(rows)] for _ in range(cols)]
    c = Canvas(bg=(20, 20, 30, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")

    def feather(x0, y0, w, L, ang, col):
        ca, sa = math.cos(ang), math.sin(ang)

        def at(lx, ly, ox=0.0, oy=0.0):
            return (x0 + lx * ca - ly * sa + ox, y0 + lx * sa + ly * ca + oy)

        def half(t):
            return w * max(0.0, 1 - abs(2 * t - 1) ** 2.6) ** 0.5

        ts = [k / 40 for k in range(41)]
        edge = [(half(t), t * L) for t in ts] + [(-half(t), t * L) for t in reversed(ts)]
        dark = tuple(int(v * 0.5) for v in col)
        d.polygon([at(lx, ly, 6 * S, 12 * S) for lx, ly in edge], fill=(0, 0, 0, 100))
        d.polygon([at(lx, ly) for lx, ly in edge], fill=col + (255,))
        tip = [(half(t), t * L) for t in ts if t >= 0.7] + [(-half(t), t * L) for t in reversed(ts) if t >= 0.7]
        d.polygon([at(lx, ly) for lx, ly in tip], fill=tuple(min(255, v + 60) for v in col) + (120,))
        t = 0.06
        while t < 0.9:
            for side in (-1, 1):
                d.line((at(0, t * L), at(side * half(t + 0.1) * 0.96, (t + 0.1) * L)), fill=dark + (150,), width=int(2 * S))
            t += 0.045
        d.line([at(lx, ly) for lx, ly in edge] + [at(*edge[0])], fill=dark + (255,), width=int(3 * S))
        d.line((at(0, 0.02 * L), at(0, 0.9 * L)), fill=(255, 244, 210, 235), width=int(3 * S))

    # (from the foot up: each row lies over the one below it)
    for j in range(rows + 1, -5, -1):
        for i in range(-1, cols + 2):
            ang, k, hs = jit[i % cols][j % rows]
            feather((i * dx + (dx / 2 if j % 2 else 0)) * S, j * dy * S, 62 * S, 300 * k * S, ang, hues[(j + hs) % rows])
    return to_img(to_arr(c.done()) * (0.9 + 0.2 * noise(352, 2.0, 1, 6))[..., None])


def snakeskin():
    """A snake: diamond scales, acid green and black."""
    x, y = grid()
    s = N / 12
    u, v = (x + y) / s, (x - y) / s
    iu, iv = np.floor(u), np.floor(v)
    fu, fv = u - iu, v - iv
    a, b = iu % 6, iv % 6
    ring = (a >= 1) & (a <= 4) & (b >= 1) & (b <= 4)
    heart = (a >= 2) & (a <= 3) & (b >= 2) & (b <= 3)
    spot = ((a == 0) & (b == 5)) | ((a == 5) & (b == 0))
    r = np.random.default_rng(361)
    shade = r.uniform(0.86, 1.06, (12, 12))[(iu % 12).astype(int), (iv % 12).astype(int)]
    col = np.zeros((N, N, 3)) + np.array([150, 236, 26.0])
    col[ring | spot] = (30, 30, 36)
    col[heart] = (252, 232, 40)
    top = ((1 - fu) + fv) / 2
    edge = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    line = np.clip(edge / 0.07, 0, 1)
    glint = np.clip(1 - np.hypot(fu - 0.3, fv - 0.7) / 0.14, 0, 1)
    out = col * ((0.66 + 0.5 * top) * shade * (0.3 + 0.7 * line))[..., None] + (glint * line * 70)[..., None]
    return to_img(out)


TILES = {"zebra": zebra, "giraffe": giraffe, "tigerstripe": tigerstripe, "peacock": peacock, "fishscales": fishscales, "feathers": feathers,
         "snakeskin": snakeskin}
SMALL = {"peacock": 768, "fishscales": 768, "feathers": 768}  # (busy ones: saved smaller)
QUALITY = {"feathers": 77}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name in (sys.argv[2:] or list(TILES)):
        im = TILES[name]()
        path = os.path.join(out, name + ".jpg")
        if name in SMALL:
            im = im.resize((SMALL[name], SMALL[name]), Image.LANCZOS)
        im.save(path, quality=QUALITY.get(name, 84), optimize=True)
        lr, tb, usual = seam(im)
        print("%-11s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
