#!/usr/bin/env python3
"""More nonsense for the strange dreams, batch 4: food as walls and floors (the owner, 5 December: "you
can easily make a dozen batches"). Seamless 1024 x 1024 tiles for materials/livingcity/dreams/, picked at
random by LC.DreamNonsense (LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is tiles.py's.

Run: python3 _dev/posters/tiles4.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, light, noise, over, ramp, seam, to_img, wrap_blur  # noqa: E402
from tiles2 import scatter  # noqa: E402


def nearest(cs):
    """For every pixel of a tile that wraps: which of the places cs is nearest, how far across and down
    it is from there, and the distances to the nearest and the next nearest."""
    x, y = grid()
    d1, d2 = np.full((N, N), 1e9), np.full((N, N), 1e9)
    idx = np.zeros((N, N), int)
    ox, oy = np.zeros((N, N)), np.zeros((N, N))
    for i, (cx, cy) in enumerate(cs):
        dx = (x - cx + N / 2) % N - N / 2
        dy = (y - cy + N / 2) % N - N / 2
        d = np.hypot(dx, dy)
        near = d < d1
        d2 = np.where(near, d1, np.minimum(d2, d))
        idx[near] = i
        ox, oy = np.where(near, dx, ox), np.where(near, dy, oy)
        d1 = np.where(near, d, d1)
    return idx, ox, oy, d1, d2


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# ---- batch 8: food ----------------------------------------------------------------------------------

def honeycomb():
    """Honeycomb: golden cells, some empty, some full to the brim and shining."""
    r = np.random.default_rng(401)
    W, H = N / 7, N / 8  # (seven across, eight rows: as near to true hexagons as a square tile gets)
    cs = [((i + 0.5 * (j % 2)) * W, j * H) for j in range(8) for i in range(7)]  # (the tile's edge runs through cells' middles)
    idx, ox, oy, d1, d2 = nearest(cs)
    e = (d2 * d2 - d1 * d1) / (2 * 147.0)  # (how far in from the cell's wall)
    full = (r.random(len(cs)) < 0.42)[idx]
    tone = r.uniform(0.9, 1.08, len(cs))[idx]
    wall = np.clip((10 - e) / 2.5, 0, 1)
    depth = np.clip((e - 9) / 40, 0, 1)
    lit = np.clip(0.5 + (ox * 0.55 + oy * 0.65) / 90, 0, 1)  # (light from the top left: a cell's far side is lit)
    emp = ramp((1 - depth) * lit * 0.9 + depth * 0.12, [(0, (92, 42, 4)), (0.5, (160, 90, 12)), (1, (226, 150, 34))])
    dome = np.clip(1 - (d1 / 72) ** 2, 0, 1)
    ful = ramp(0.2 + 0.8 * (0.6 * (1 - lit) + 0.4 * dome), [(0, (190, 100, 4)), (0.6, (244, 164, 20)), (1, (255, 208, 72))])
    hl = np.exp(-((ox + 20) ** 2 / (2 * 16.0 ** 2) + (oy + 27) ** 2 / (2 * 8.0 ** 2)))[..., None]
    ful = ful * (1 - 0.85 * hl) + np.array([255, 252, 222.0]) * 0.85 * hl
    cell = np.where(full[..., None], ful, emp) * tone[..., None]
    wax = noise(402, 2.0, 2, 30)
    wallcol = np.array([250, 208, 84.0]) * (0.92 + 0.14 * wax)[..., None]
    return to_img(cell * (1 - wall[..., None]) + wallcol * wall[..., None])


def waffle():
    """A waffle: deep square pockets, syrup pooled in some."""
    r = np.random.default_rng(411)
    x, y = grid()
    G = 8
    C = N / G
    u, v = (x % C) / C - 0.5, (y % C) / C - 0.5
    m = (np.abs(u) ** 4 + np.abs(v) ** 4) ** 0.25  # (0 in a pocket's middle; the pockets' corners are round)
    h = smooth((m - 0.27) / 0.11)
    bake = noise(412, 2.0, 3, 70)
    diff, spec = light(h * 0.045 + bake * 0.003, 1.0, shine=0.2, gloss=18)
    col = ramp(h * 0.75 + bake * 0.25, [(0, (112, 56, 12)), (0.5, (200, 132, 44)), (1, (246, 192, 94))])
    col = col * (0.6 + 0.52 * diff)[..., None] + spec[..., None] * 90
    ci, cj = (x // C).astype(int) % G, (y // C).astype(int) % G
    wet = (r.random((G, G)) < 0.36)[cj, ci]
    pool = np.clip((0.315 - m) / 0.02, 0, 1) * wet
    syr = ramp(np.clip((m - 0.16) / 0.15, 0, 1), [(0, (112, 44, 4)), (1, (190, 98, 12))])
    hl = np.exp(-(((u + 0.09) / 0.1) ** 2 + ((v + 0.13) / 0.03) ** 2)) + 0.6 * np.exp(-(((u + 0.17) / 0.025) ** 2 + ((v + 0.03) / 0.05) ** 2))
    syr = syr + np.clip(hl, 0, 1)[..., None] * np.array([150, 150, 130.0])
    return to_img(col * (1 - pool[..., None]) + syr * pool[..., None])


def pizza():
    """Pizza: cheese, pepperoni and a few olives."""
    r = np.random.default_rng(421)
    n = noise(422, 2.6, 2, 22)
    cheese = ramp(n, [(0, (170, 40, 20)), (0.27, (204, 72, 26)), (0.35, (240, 180, 70)), (0.7, (250, 212, 110)), (1, (255, 234, 152))])
    blister = np.clip((noise(423, 2.2, 5, 34) - 0.66) * 9, 0, 1) * np.clip((n - 0.36) * 20, 0, 1)
    cheese = cheese * (1 - 0.7 * blister[..., None]) + np.array([176, 104, 34.0]) * 0.7 * blister[..., None]
    diff, _ = light(n, 0.5)
    base = cheese * (0.84 + 0.24 * diff)[..., None]
    c = Canvas()
    S = c.ss
    for _ in range(240):  # (oregano)
        px, py, a = r.uniform(0, N), r.uniform(0, N), r.uniform(0, math.pi)

        def fleck(d, cx, cy, a=a):
            dx, dy = math.cos(a) * 5 * S, math.sin(a) * 5 * S
            d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=(52, 84, 30, 230), width=int(3 * S))

        c.each(px, py, 8, fleck)
    spots = scatter(r, 70, lambda k: r.uniform(58, 72) if k < 15 else r.uniform(22, 27), 1.3)[:37]
    for (px, py, rad) in spots:
        fat = [(r.uniform(0, 2 * math.pi), r.uniform(0.1, 0.62), r.uniform(0.07, 0.15)) for _ in range(7)]

        def one(d, cx, cy, rad=rad, fat=fat):
            R = rad * S
            d.ellipse((cx - R + 4 * S, cy - R + 7 * S, cx + R + 4 * S, cy + R + 7 * S), fill=(120, 60, 10, 110))
            if rad > 40:  # (pepperoni)
                d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(126, 20, 18, 255))
                d.ellipse((cx - R * 0.9, cy - R * 0.9, cx + R * 0.9, cy + R * 0.9), fill=(186, 40, 30, 255))
                for a, off, sz in fat:
                    ex, ey = cx + math.cos(a) * R * off, cy + math.sin(a) * R * off
                    d.ellipse((ex - R * sz, ey - R * sz, ex + R * sz, ey + R * sz), fill=(216, 86, 58, 255))
                d.arc((cx - R * 0.76, cy - R * 0.76, cx + R * 0.76, cy + R * 0.76), 195, 262, fill=(244, 160, 130, 220), width=int(5 * S))
            else:  # (an olive, sliced)
                d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(26, 22, 30, 255))
                d.ellipse((cx - R * 0.46, cy - R * 0.46, cx + R * 0.46, cy + R * 0.46), fill=(238, 190, 88, 255))
                d.arc((cx - R * 0.76, cy - R * 0.76, cx + R * 0.76, cy + R * 0.76), 200, 260, fill=(130, 126, 150, 230), width=int(3 * S))

        c.each(px, py, rad + 14, one)
    return to_img(over(base, c.done()))


def corn():
    """Corn on the cob, up close: rows of fat yellow kernels."""
    r = np.random.default_rng(431)
    base = np.zeros((N, N, 3)) + np.array([146, 80, 12.0])
    c = Canvas()
    S = c.ss
    COLS, ROWS = 12, 16
    W, H = N / COLS, N / ROWS
    for i in range(COLS):
        for j in range(ROWS):
            px, py = (i + 0.5) * W + r.uniform(-2.5, 2.5), (j + 0.5 + 0.5 * (i % 2)) * H + r.uniform(-2, 2)
            w, h, t = W * r.uniform(0.88, 0.96), H * r.uniform(0.86, 0.95), r.uniform(-14, 14)
            col = (250, int(200 + t), int(46 + t))
            if r.random() < 0.05:
                col = (252, 238, 200)  # (a pale one, here and there)
            hi = (255, min(255, col[1] + 36), min(255, col[2] + 70))
            lo = (int(col[0] * 0.84), int(col[1] * 0.72), int(col[2] * 0.5))

            def one(d, cx, cy, w=w, h=h, col=col, hi=hi, lo=lo):
                x0, y0, x1, y1 = cx - w / 2 * S, cy - h / 2 * S, cx + w / 2 * S, cy + h / 2 * S
                d.rounded_rectangle((x0, y0, x1, y1), radius=h * 0.44 * S, fill=lo + (255,))
                d.rounded_rectangle((x0, y0, x1 - w * 0.07 * S, y1 - h * 0.1 * S), radius=h * 0.42 * S, fill=col + (255,))
                d.rounded_rectangle((x0 + w * 0.1 * S, y0 + h * 0.1 * S, x1 - w * 0.3 * S, y1 - h * 0.42 * S), radius=h * 0.2 * S, fill=hi + (255,))
                d.ellipse((x0 + w * 0.17 * S, y0 + h * 0.17 * S, x0 + w * 0.36 * S, y0 + h * 0.34 * S), fill=(255, 255, 240, 235))

            c.each(px, py, W, one)
    out = over(base, wrap_blur(c.done(), 0.7))
    return to_img(out * (0.93 + 0.14 * noise(432, 2.4, 1, 6))[..., None])


def strawberry():
    """A strawberry's skin: red, with a pale seed in every dimple."""
    r = np.random.default_rng(441)
    x, y = grid()
    W, H = N / 6, N / 8
    seeds = [((i + 0.5 * (j % 2) + 0.25) * W + r.uniform(-14, 14), (j + 0.5) * H + r.uniform(-12, 12), r.uniform(-0.35, 0.35)) for j in range(8) for i in range(6)]
    h = noise(442, 3.0, 1, 5) * 0.5
    for sx, sy, _a in seeds:
        dx = (x - sx + N / 2) % N - N / 2
        dy = (y - sy + N / 2) % N - N / 2
        h -= 0.5 * np.exp(-(dx * dx + dy * dy) / (2 * 30.0 ** 2))
    diff, spec = light(h, 0.14, shine=0.55, gloss=26)
    base = ramp(diff, [(0, (112, 4, 18)), (0.62, (214, 26, 40)), (1, (246, 76, 74))]) + spec[..., None] * 170
    c = Canvas()
    S = c.ss
    for sx, sy, a in seeds:

        def one(d, cx, cy, a=a):
            pts = []
            for k in range(24):  # (a seed: a drop, its point up)
                t = k / 24 * 2 * math.pi
                rx = 17 * (1 - 0.34 * max(0.0, -math.sin(t)))
                px, py = math.cos(t) * rx, math.sin(t) * 25
                pts.append((cx + (px * math.cos(a) - py * math.sin(a)) * S, cy + 5 * S + (px * math.sin(a) + py * math.cos(a)) * S))
            d.polygon([(px + 2 * S, py + 3 * S) for px, py in pts], fill=(96, 0, 14, 150))
            d.polygon(pts, fill=(170, 124, 34, 255))
            d.polygon([(cx + (px - cx) * 0.74 - 1 * S, cy + 5 * S + (py - cy - 5 * S) * 0.74 - 1.5 * S) for px, py in pts], fill=(244, 228, 136, 255))

        c.each(sx, sy, 52, one)
    return to_img(over(base, c.done()))


def kiwi():
    """Kiwi slices, packed: green, a white heart, a ring of black seeds."""
    r = np.random.default_rng(451)
    skin = ramp(noise(452, 2.4, 2, 20), [(0, (84, 58, 28)), (1, (140, 104, 56))])
    base = skin * (0.84 + 0.3 * noise(453, 1.0, 40))[..., None]
    c = Canvas()
    S = c.ss
    spots = scatter(r, 5000, lambda k: r.uniform(124, 150) if k < 9 else (r.uniform(72, 100) if k < 24 else r.uniform(34, 54)), 1.03)
    for (px, py, rad) in spots:
        rot, rays = r.uniform(0, 2 * math.pi), int(rad / 6) + 8
        pips = [(r.uniform(0, 2 * math.pi), r.uniform(0.36, 0.42), r.uniform(0.09, 0.13)) for _ in range(int(rad / 4.2) + 6)]
        heart = (r.uniform(0.24, 0.3), r.uniform(0.2, 0.26), r.uniform(0, math.pi))

        def one(d, cx, cy, rad=rad, rot=rot, rays=rays, pips=pips, heart=heart):
            R = rad * S
            d.ellipse((cx - R + 5 * S, cy - R + 8 * S, cx + R + 5 * S, cy + R + 8 * S), fill=(30, 20, 8, 120))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(98, 70, 32, 255))
            d.ellipse((cx - R * 0.95, cy - R * 0.95, cx + R * 0.95, cy + R * 0.95), fill=(116, 170, 36, 255))
            d.ellipse((cx - R * 0.87, cy - R * 0.87, cx + R * 0.87, cy + R * 0.87), fill=(158, 206, 58, 255))
            for k in range(rays):
                a = rot + k * 2 * math.pi / rays
                d.line((cx + math.cos(a) * R * 0.3, cy + math.sin(a) * R * 0.3, cx + math.cos(a) * R * 0.82, cy + math.sin(a) * R * 0.82), fill=(196, 230, 110, 255), width=int(R * 0.035) + 1)
            for a, off, ln in pips:
                d.line((cx + math.cos(a) * R * off, cy + math.sin(a) * R * off, cx + math.cos(a) * R * (off + ln), cy + math.sin(a) * R * (off + ln)), fill=(22, 18, 14, 255), width=int(R * 0.045) + 1)
            hx, hy = R * heart[0], R * heart[1]
            d.ellipse((cx - hx - R * 0.04, cy - hy - R * 0.04, cx + hx + R * 0.04, cy + hy + R * 0.04), fill=(214, 232, 150, 255))
            d.ellipse((cx - hx, cy - hy, cx + hx, cy + hy), fill=(246, 242, 208, 255))

        c.each(px, py, rad + 12, one)
    return to_img(over(base, wrap_blur(c.done(), 0.7)))


def chocbar():
    """A chocolate bar: raised squares, and one bite out of it, down to the foil."""
    x, y = grid()
    CW, CH = N / 4, N / 8
    u, v = (x % CW) - CW / 2, (y % CH) - CH / 2
    e = np.minimum(CW / 2 - np.abs(u), CH / 2 - np.abs(v))  # (how far in from the piece's edge)
    h = smooth((e - 6) / 16)
    q = np.hypot(u / 72, v / 34)
    h2 = h + np.exp(-((q - 1) / 0.1) ** 2) * 0.3 * h  # (an oval pressed into each piece)
    diff, spec = light(h2 * 0.035, 1.0, shine=0.6, gloss=24)
    out = np.array([104, 58, 32.0]) * ((0.45 + 0.8 * diff) * (0.72 + 0.28 * h))[..., None] + spec[..., None] * np.array([190, 150, 120.0])
    # the bite: scallops along its edge, the cut chocolate paler, foil under it
    bx, by, br = 548, 500, 112
    teeth = [(bx + math.cos(a) * br * 0.8, by + math.sin(a) * br * 0.8, 50) for a in [k * 2 * math.pi / 6 for k in range(6)]] + [(bx, by, br * 0.86)]
    rim, hole = Canvas(), Canvas()
    S = rim.ss
    for tx, ty, tr in teeth:
        rim.each(tx, ty, tr + 10, lambda d, cx, cy, tr=tr: d.ellipse((cx - (tr + 8) * S, cy - (tr + 8) * S, cx + (tr + 8) * S, cy + (tr + 8) * S), fill=(150, 94, 56, 255)))
        hole.each(tx + 3, ty + 4, tr, lambda d, cx, cy, tr=tr: d.ellipse((cx - tr * S, cy - tr * S, cx + tr * S, cy + tr * S), fill=(255, 255, 255, 255)))
    out = over(out, rim.done())
    fd, fs = light(noise(461, 2.6, 3, 30), 1.6, shine=0.9, gloss=10)
    foil = np.dstack([120 + 120 * fd, 126 + 120 * fd, 140 + 114 * fd]) + fs[..., None] * 90
    a = np.asarray(hole.done(), float)[..., 3:4] / 255
    return to_img(out * (1 - a) + foil * a)


TILES = {"honeycomb": honeycomb, "waffle": waffle, "pizza": pizza, "corn": corn, "strawberry": strawberry, "kiwi": kiwi, "chocbar": chocbar}
SMALL = {}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name in (sys.argv[2:] or list(TILES)):
        im = TILES[name]()
        path = os.path.join(out, name + ".jpg")
        if name in SMALL:
            im = im.resize((512, 512), Image.LANCZOS)
        im.save(path, quality=SMALL.get(name, 84), optimize=True)
        lr, tb, usual = seam(im)
        print("%-10s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
