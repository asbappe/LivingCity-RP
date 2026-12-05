#!/usr/bin/env python3
"""Tricks of the eye for the strange dreams (the owner, 5 December: "add more nonsense dream textures"):
seamless 1024 x 1024 tiles for materials/livingcity/dreams/, picked at random by LC.DreamNonsense
(LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is tiles.py's. Every one is worked out
point by point at twice the size and brought down, so the hard edges are smooth; each repeats because
its lattice divides the tile (the cubes and the stars are squeezed a hair to fit: 1 and 4 in a hundred).

Run: python3 _dev/posters/tiles8.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, noise, seam, to_arr, to_img  # noqa: E402
from tiles2 import scatter  # noqa: E402

SS = 2
R3 = math.sqrt(3)


def sgrid():
    """Every point of the tile at twice the size, in the tile's own units."""
    n = N * SS
    y, x = np.mgrid[0:n, 0:n]
    return (x.astype(np.float32) + 0.5) / SS, (y.astype(np.float32) + 0.5) / SS


def down(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGB").resize((N, N), Image.LANCZOS)


def paint(cls, cols):
    """A picture from a map of numbers and a colour for each."""
    return np.asarray(cols, np.float32)[cls]


def edges(cls, w):
    """Where one shape meets the next, w points thick (it wraps)."""
    e = (cls != np.roll(cls, 1, 0)) | (cls != np.roll(cls, 1, 1))
    out = e.copy()
    for k in range(1, w + 1):
        out |= np.roll(e, k, 1) | np.roll(e, -k, 1)
    e = out.copy()
    for k in range(1, w + 1):
        out |= np.roll(e, k, 0) | np.roll(e, -k, 0)
    return out


def finish(im, seed, amt=0.07):
    """A little unevenness, as if printed: never quite flat."""
    g = noise(seed, 1.6, 3, 160)
    return to_img(to_arr(im) * (1 - amt / 2 + amt * g)[..., None])


def wrapd(x, c):
    d = np.abs(x - c)
    return np.minimum(d, N - d)


def lattice(x, y, d, h):
    """The nearest point of a lattice of rows h apart, d between points, every other row half a step along:
    how far from it (dx, dy) and which one (i, j)."""
    j0 = np.round(y / h)
    best = None
    for dj in (-1, 0, 1):
        j = j0 + dj
        off = 0.5 * np.mod(j, 2)
        i = np.round(x / d - off)
        dx, dy = x - (i + off) * d, y - j * h
        dd = dx * dx + dy * dy
        if best is None:
            best = [dd, dx, dy, i, j]
        else:
            m = dd < best[0]
            for k, v in enumerate((dd, dx, dy, i, j)):
                best[k] = np.where(m, v, best[k])
    return best[1], best[2], best[3].astype(np.int32), best[4].astype(np.int32)


# ---- batch 8: tricks of the eye -------------------------------------------------------------------

def moire():
    """Two ponds' worth of rings, red and blue, crossing: the eye makes a third pattern of its own."""
    x, y = sgrid()

    def rings(cx, cy, pitch):
        r = np.hypot(wrapd(x, cx), wrapd(y, cy))
        return np.clip(np.sin(r / pitch * 2 * np.pi) * pitch * 0.6 + 0.5, 0, 1)

    a, b = rings(318, 350, 40), rings(742, 660, 44)
    paper = np.array([246, 238, 214], np.float32)
    red, blue = np.array([236, 58, 96], np.float32) / 255, np.array([40, 150, 226], np.float32) / 255
    out = paper * (1 - a[..., None] * (1 - red)) * (1 - b[..., None] * (1 - blue))
    return finish(down(out), 801)


def cubes():
    """Tumbling blocks: three diamonds make a cube, and the cubes will not stay the same way up."""
    x, y = sgrid()
    nx, ny = 7, 4
    s = N / (3 * ny)
    dx, dy, i, j = lattice((x + 37) * (R3 * s) / (N / nx), y + 21, R3 * s, 1.5 * s)
    ang = np.degrees(np.arctan2(-dy, dx)) % 360
    face = np.where((ang >= 30) & (ang < 150), 0, np.where((ang >= 150) & (ang < 270), 1, 2))
    r = np.random.default_rng(811)
    kind = r.choice(3, size=(nx, 2 * ny), p=[0.72, 0.16, 0.12])[i % nx, j % (2 * ny)]
    cls = kind * 3 + face
    cols = [(250, 226, 136), (232, 112, 58), (36, 92, 112),      # the usual: cream top, orange, deep teal
            (255, 190, 214), (226, 70, 130), (96, 30, 84),       # a pink one
            (40, 96, 116), (250, 226, 136), (232, 112, 58)]      # one lit from the wrong side
    out = paint(cls, cols)
    out[edges(cls, 2)] = (30, 26, 44)
    return finish(down(out), 812)


def hypno():
    """Fat spirals, pink and cream, packed like lollipops in a jar."""
    x, y = sgrid()
    r = np.random.default_rng(821)
    sizes = [(3, 168), (5, 128), (9, 96), (16, 70), (30, 50), (60, 36), (120, 26)]

    def radius(n):
        for upto, rad in sizes:
            if n < upto:
                return rad
        return 19

    spots = scatter(r, 9000, radius, 1.03)
    out = np.empty(x.shape + (3,), np.float32)
    out[:] = (126, 22, 78)
    pink, cream, rim = (242, 84, 152), (251, 236, 206), (84, 10, 52)
    for cx, cy, rad in spots:
        x0, x1, y0, y1 = cx - rad - 1, cx + rad + 1, cy - rad - 1, cy + rad + 1
        turn, rot = (1 if r.random() < 0.5 else -1), r.uniform(0, 1)
        pitch = max(rad / 2.4, 17)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if x1 + ox < 0 or x0 + ox > N or y1 + oy < 0 or y0 + oy > N:
                    continue
                c0, c1 = max(int((x0 + ox) * SS), 0), min(int((x1 + ox) * SS) + 1, N * SS)
                r0, r1 = max(int((y0 + oy) * SS), 0), min(int((y1 + oy) * SS) + 1, N * SS)
                ddx, ddy = x[r0:r1, c0:c1] - (cx + ox), y[r0:r1, c0:c1] - (cy + oy)
                rr = np.hypot(ddx, ddy)
                ph = (rr / pitch - turn * np.arctan2(ddy, ddx) / (2 * np.pi) + rot) % 1.0
                col = np.where((ph < 0.5)[..., None], np.float32(pink), np.float32(cream))
                col = np.where((rr > rad - max(4, rad * 0.06))[..., None], np.float32(rim), col)
                col = np.where((rr < pitch * 0.2)[..., None], np.float32(rim), col)
                view = out[r0:r1, c0:c1]
                view[rr < rad] = col[rr < rad]
    return finish(down(out), 822)


def warp():
    """A checked floor of sea green and ink that swells in two places and sinks in two (opart is the
    black and white one that wanders; this one is in colour and keeps to its four round places)."""
    x, y = sgrid()
    px, py = x.copy(), y.copy()
    shade = np.ones_like(x)
    glint = np.zeros_like(x)
    R = 246.0
    for cx, cy, k in ((256, 256, -0.66), (768, 768, -0.66), (768, 256, 1.0), (256, 768, 1.0)):
        dx, dy = x - cx, y - cy
        t2 = (dx * dx + dy * dy) / (R * R)
        m = t2 < 1
        f = np.where(m, (1 - np.minimum(t2, 1)) ** 2, 0)
        px, py = px + dx * k * f, py + dy * k * f
        shade = shade + f * (0.2 if k < 0 else -0.42)
        if k < 0:
            glint += np.exp(-((dx + 78) ** 2 + (dy + 88) ** 2) / (2 * 52.0 ** 2)) * m
    c = (np.floor((px + 32) / 64) + np.floor((py + 32) / 64)) % 2  # (half a square along: no line on the tile's edge)
    out = np.where(c[..., None] > 0, np.float32((34, 196, 186)), np.float32((22, 26, 74)))
    out = out * shade[..., None] + glint[..., None] * 70
    return finish(down(out), 831)


def chevron():
    """Bold zigzags, mustard, teal and white, folded like paper."""
    x, y = sgrid()
    P, A = 256.0, 64.0
    u = ((x + 64) / P) % 1.0  # (the tile's edge in the middle of a slope)
    zig = A * (2 * np.abs(2 * u - 1) - 1)
    v = (y + zig) % 256
    cls = np.where(v < 96, 0, np.where(v < 128, 1, np.where(v < 224, 2, 1)))
    out = paint(cls, [(224, 172, 38), (247, 243, 230), (18, 132, 138)])
    out *= np.where(u < 0.5, 1.0, 0.86)[..., None]  # (every other slope in shade)
    # a thin ink line down the middle of each white band
    line = (np.abs(((v - 112) + 128) % 256 - 128) < 3) | (np.abs(((v - 240) + 128) % 256 - 128) < 3)
    out[line] = (30, 40, 70)
    return finish(down(out), 841)


def nested():
    """Squares inside squares, each ring another colour, and no two looking down the same way."""
    x, y = sgrid()
    r = np.random.default_rng(851)
    K = 4
    cell = N / K
    x, y = x + cell / 2, y + cell / 2  # (the tile's edge through the middle of a square)
    ci, cj = np.floor(x / cell).astype(np.int32) % K, np.floor(y / cell).astype(np.int32) % K
    px, py = (x % cell) / cell * 2 - 1, (y % cell) / cell * 2 - 1
    ax = r.uniform(-0.5, 0.5, (K, K)).astype(np.float32)[ci, cj]
    ay = r.uniform(-0.5, 0.5, (K, K)).astype(np.float32)[ci, cj]
    off = r.integers(0, 7, (K, K))[ci, cj]
    tx = np.where(px >= ax, (px - ax) / (1 - ax), (ax - px) / (1 + ax))
    ty = np.where(py >= ay, (py - ay) / (1 - ay), (ay - py) / (1 + ay))
    t = np.maximum(tx, ty)
    ring = np.minimum(np.floor(t * 6), 5).astype(np.int32)
    pal = [(232, 56, 64), (246, 140, 40), (250, 214, 60), (70, 184, 96), (48, 130, 220), (124, 74, 190), (244, 130, 180)]
    out = paint((ring + off) % 7, pal)
    side = np.where(tx > ty, np.where(px >= ax, 0.9, 1.0), np.where(py >= ay, 0.8, 1.1))
    out *= side[..., None].astype(np.float32)
    cls = ring + 8 * (ci + K * cj)
    out[edges(cls, 1)] = (34, 24, 48)
    return finish(down(out), 852)


def hexstars():
    """Six-pointed stars of gold, tip to tip, with purple hexagons locked between them."""
    x, y = sgrid()
    nx, ny = 5, 6
    d = N / nx
    H = d * R3 / 2
    dx, dy, i, j = lattice(x, y * H / (N / ny), d, H)
    Rr = d / 2
    ux, uy = dx / Rr, -dy / Rr

    def tri(a0):
        inside = np.ones(ux.shape, bool)
        for k in range(3):
            a = math.radians(a0 + 60 + 120 * k)
            inside &= (ux * math.cos(a) + uy * math.sin(a)) <= 0.5
        return inside

    ta, tb = tri(0), tri(60)
    ang = np.degrees(np.arctan2(uy, ux)) % 360
    tip = np.round(ang / 60).astype(np.int32) % 6
    gap = np.floor(ang / 60).astype(np.int32) % 2
    rr = np.hypot(ux, uy)
    cls = np.where(ta & tb, np.where(rr < 0.2, 5, 0), np.where(ta | tb, 1 + tip % 2, 3 + gap))
    cols = [(253, 214, 84), (238, 178, 40), (246, 194, 58), (118, 54, 168), (78, 32, 126), (118, 54, 168)]
    out = paint(cls, cols)
    out[edges(np.where(cls < 3, 0, cls), 2)] = (40, 14, 62)  # (a line round each whole star, none across it)
    return finish(down(out), 861)


TILES = {"moire": moire, "cubes": cubes, "hypno": hypno, "warp": warp, "chevron": chevron, "nested": nested, "hexstars": hexstars}
SMALL = {"moire": 88}     # (name = quality: saved at 512 x 512; the rings are all edges)
QUALITY = {}   # (name = quality, at full size; 86 else)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name in (sys.argv[2:] or list(TILES)):
        im = TILES[name]()
        path = os.path.join(out, name + ".jpg")
        if name in SMALL:
            im = im.resize((512, 512), Image.LANCZOS)
        im.save(path, quality=SMALL.get(name, QUALITY.get(name, 86)), optimize=True)
        lr, tb, usual = seam(im)
        print("%-10s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
