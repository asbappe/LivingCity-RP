#!/usr/bin/env python3
"""More nonsense for the strange dreams, a toy box (the owner, 5 December: "add more nonsense dream
textures"): seamless 1024 x 1024 tiles for materials/livingcity/dreams/, picked at random by
LC.DreamNonsense (LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is tiles.py's.

Run: python3 _dev/posters/tiles6.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, light, noise, over, ramp, seam, to_img  # noqa: E402


def scatter(r, tries, radius, gap=1.0, spots=None):
    """Places for things that must not touch, on a tile that wraps: [(x, y, r)]."""
    spots = spots if spots is not None else []
    for _ in range(tries):
        px, py, rad = r.uniform(0, N), r.uniform(0, N), radius(len(spots))
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > (rad + qr) * gap for qx, qy, qr in spots):
            spots.append((px, py, rad))
    return spots


def turned(pts, cx, cy, ang, S):
    """Points (in tile pixels, about 0, 0) turned by ang and set at cx, cy on a canvas of scale S."""
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + (x * ca - y * sa) * S, cy + (x * sa + y * ca) * S) for x, y in pts]


def rounded(hw, hh, rad):
    """A rounded rectangle's outline, about 0, 0."""
    pts = []
    for qx, qy, a0 in ((hw - rad, hh - rad, 0), (-hw + rad, hh - rad, 90), (-hw + rad, -hh + rad, 180), (hw - rad, -hh + rad, 270)):
        for i in range(7):
            a = math.radians(a0 + i * 15)
            pts.append((qx + math.cos(a) * rad, qy + math.sin(a) * rad))
    return pts


# where the pips go on a face, on a three by three grid (7, 8 and 9: dice no shop sells)
PIPS = {0: [], 1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (1, -1), (-1, 1), (1, 1)],
        5: [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)], 6: [(-1, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (1, 1)],
        7: [(-1, -1), (1, -1), (-1, 0), (0, 0), (1, 0), (-1, 1), (1, 1)],
        8: [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],
        9: [(x, y) for y in (-1, 0, 1) for x in (-1, 0, 1)]}


# ---- batch 9: a toy box ---------------------------------------------------------------------------

def ducks():
    """Rubber ducks on the bath, all facing one way but one."""
    r = np.random.default_rng(601)
    w = noise(602, 2.4, 2, 24)
    diff, spec = light(w, 0.35, shine=0.6, gloss=24)
    base = ramp(w, [(0, (40, 130, 204)), (0.5, (70, 170, 228)), (1, (132, 212, 246))]) * (0.9 + 0.14 * diff[..., None]) + spec[..., None] * 90
    c = Canvas()
    S = c.ss
    OL, Y = (170, 104, 8, 255), (253, 210, 38, 255)
    odd, k = 6, 0
    for j in range(4):
        for i in range(4):
            px = i * 256 + (192 if j % 2 else 64) + r.uniform(-8, 8)
            py = j * 256 + 128 + r.uniform(-8, 8)
            f = -1 if k == odd else 1
            k += 1

            def one(d, cx, cy, f=f):
                def E(x, y, rx, ry, fill):
                    d.ellipse((cx + (x * f - rx) * S, cy + (y - ry) * S, cx + (x * f + rx) * S, cy + (y + ry) * S), fill=fill)

                def Pg(pts, fill):
                    q = [(cx + x * f * S, cy + y * S) for x, y in pts]
                    d.polygon(q, fill=fill)
                    d.line(q + [q[0]], fill=OL, width=int(4 * S), joint="curve")

                o = 5
                Pg([(-62, 8), (-96, -34), (-44, -14)], Y)
                E(-4, 22, 74 + o, 46 + o, OL)
                E(40, -36, 38 + o, 38 + o, OL)
                Pg([(62, -46), (108, -32), (64, -18)], (242, 122, 30, 255))
                E(-4, 22, 74, 46, Y)
                E(40, -36, 38, 38, Y)
                E(-14, 22, 38, 23, OL)
                E(-14, 20, 35, 20, (240, 184, 22, 255))
                E(-26, -6, 24, 7, (255, 244, 170, 190))
                E(30, -56, 12, 6, (255, 244, 170, 200))
                E(54, -44, 7.5, 7.5, (20, 20, 24, 255))
                E(56, -47, 2.6, 2.6, (255, 255, 255, 255))
                # the water it sits in
                E(-4, 66, 96, 16, (62, 160, 222, 255))
                for rx, ry, a in ((104, 20, 190), (132, 30, 110)):
                    d.arc((cx + (-4 * f - rx) * S, cy + (58 - ry) * S, cx + (-4 * f + rx) * S, cy + (58 + ry) * S), 10, 170, fill=(255, 255, 255, a), width=int(4 * S))

            c.each(px, py, 150, one)
    return to_img(over(base, c.done()))


def studs():
    """A building-brick baseplate: studs in rows, patches of colour."""
    G, C = 16, N // 16
    x, y = grid()
    x, y = (x + C / 2) % N, (y + C / 2) % N  # (the tile's edge runs through the studs, not between two colours)
    ci, cj = (x // C).astype(int), (y // C).astype(int)
    pal = np.array([(210, 38, 40), (36, 104, 200), (246, 200, 28), (38, 150, 72), (238, 238, 232), (240, 122, 30), (54, 54, 60)], float)
    small = noise(611, 2.2, 1, 4, n=G)
    rank = np.argsort(np.argsort(small.ravel())).reshape(G, G)
    idx = (rank * len(pal) // (G * G)).astype(int)
    col = pal[idx[cj, ci]]
    u, v = (x % C) - C / 2 + 0.5, (y % C) - C / 2 + 0.5
    # a thin dark line where two colours meet
    line = np.zeros((N, N))
    for dx, dy, m in ((1, 0, (x % C) >= C - 2), (-1, 0, (x % C) < 2), (0, 1, (y % C) >= C - 2), (0, -1, (y % C) < 2)):
        other = idx[(cj + dy) % G, (ci + dx) % G]
        line = np.maximum(line, (m & (other != idx[cj, ci])) * 1.0)
    Rr = 21.0
    dist = np.hypot(u, v)
    shadow = np.clip((Rr + 3 - np.hypot(u - 5, v - 7)) / 5, 0, 1) * 0.38
    plate = col * 0.84 * (1 - shadow[..., None]) * (1 - 0.5 * line[..., None])
    m = np.clip(Rr - dist + 0.5, 0, 1)
    ring = np.clip((dist - (Rr - 6)) / 6, 0, 1)
    t = -(u * 0.6 + v * 0.75) / Rr
    top = col * (1.03 + ring * t * 0.42)[..., None] + (np.exp(-((u + 7) ** 2 + (v + 8) ** 2) / 26) * 70)[..., None]
    out = plate * (1 - m[..., None]) + top * m[..., None]
    grain = noise(612, 1.0, 80)
    return to_img(out * (0.96 + 0.08 * grain)[..., None])


def marbles():
    """Glass marbles with coloured swirls, packed."""
    r = np.random.default_rng(621)
    cloth = noise(622, 1.2, 40)
    out = np.ones((N, N, 3)) * np.array([36, 30, 56.0]) * (0.8 + 0.4 * cloth)[..., None]

    def stamp(px, py, rad, fn):
        x0, y0 = int(math.floor(px - rad - 2)), int(math.floor(py - rad - 2))
        n = int(2 * rad + 5)
        ys, xs = np.mgrid[y0:y0 + n, x0:x0 + n]
        colr, a = fn((xs - px) / rad, (ys - py) / rad)
        iy, ix = ys % N, xs % N
        out[iy, ix] = out[iy, ix] * (1 - a[..., None]) + colr * a[..., None]

    spots = scatter(r, 2500, lambda n: r.uniform(64, 96), 1.01)
    spots = scatter(r, 6000, lambda n: r.uniform(30, 50), 1.01, spots)
    spots = scatter(r, 6000, lambda n: r.uniform(16, 24), 1.02, spots)
    for px, py, rad in spots:
        stamp(px + 7, py + 11, rad * 1.1, lambda u, v: (np.zeros(3), np.clip((1 - np.hypot(u, v)) * 4, 0, 1) * 0.6))
    glass = [(196, 232, 222), (60, 112, 222), (232, 164, 52), (52, 172, 96), (212, 52, 62), (144, 84, 204), (238, 238, 230), (40, 40, 48), (60, 200, 210)]
    bright = [(250, 240, 80), (250, 250, 250), (240, 60, 70), (60, 120, 240), (250, 140, 40), (80, 210, 110), (250, 120, 200), (30, 30, 40)]
    for px, py, rad in spots:
        base = np.array(glass[int(r.integers(len(glass)))], float)
        ca = np.array(bright[int(r.integers(len(bright)))], float)
        cb = np.array(bright[int(r.integers(len(bright)))], float)
        phi, twist, ph, kind = r.uniform(0, 2 * math.pi), r.uniform(-2.6, 2.6), r.uniform(0, 6.28), r.random()

        def one(u, v, rad=rad, base=base, ca=ca, cb=cb, phi=phi, twist=twist, ph=ph, kind=kind):
            rr = np.hypot(u, v)
            a = np.clip((1 - rr) * rad, 0, 1)
            z = np.sqrt(np.clip(1 - rr * rr, 0, 1))
            up, vp = u * math.cos(phi) - v * math.sin(phi), u * math.sin(phi) + v * math.cos(phi)
            if kind < 0.6:  # a cat's eye: three blades, twisted
                th = np.arctan2(vp, up) + twist * rr
                rin = rr / 0.8
                sw = np.clip((np.cos(3 * th) - 0.1) * 5, 0, 1) * np.clip((1 - rin) * 6, 0, 1)
                swc = np.where((np.cos(1.5 * th) > 0)[..., None], ca, cb)
            else:  # ribbons, wavy
                band = np.sin(7 * (up + 0.3 * np.sin(3 * vp + ph)))
                sw = np.clip((np.abs(band) - 0.45) * 6, 0, 1) * np.clip((0.93 - rr) * 8, 0, 1)
                swc = np.where((band > 0)[..., None], ca, cb)
            dif = np.clip(-u * 0.45 - v * 0.55 + z * 0.7, 0, 1)
            colr = base * (0.42 + 0.78 * dif)[..., None]
            caust = np.clip(u * 0.5 + v * 0.62, 0, 1) ** 2 * np.clip((rr - 0.3) / 0.6, 0, 1)
            colr = colr + (base * 0.5 + 60) * caust[..., None]
            colr = colr * (1 - 0.92 * sw[..., None]) + swc * (0.72 + 0.4 * dif)[..., None] * 0.92 * sw[..., None]
            colr = colr + (np.exp(-((u + 0.38) ** 2 + (v + 0.42) ** 2) / 0.02) * 255 + np.exp(-((u + 0.12) ** 2 + (v + 0.62) ** 2) / 0.004) * 150)[..., None]
            edge = np.clip((rr - (1 - 4.5 / rad)) * rad / 4.5, 0, 1)
            return colr * (1 - 0.62 * edge)[..., None], a

        stamp(px, py, rad, one)
    return to_img(out)


def dice():
    """White dice tumbled on green baize (some show a seven, an eight or a nine)."""
    r = np.random.default_rng(631)
    fib, lump = noise(632, 0.8, 80), noise(633, 2.4, 1, 6)
    base = np.array([24, 110, 62.0]) * (0.8 + 0.3 * fib + 0.14 * lump)[..., None]
    c = Canvas()
    S = c.ss
    spots = scatter(r, 5000, lambda n: 86, 1.07)
    odd = set(int(i) for i in r.choice(len(spots), 4, replace=False))
    for n, (px, py, rad) in enumerate(spots):
        ang = r.uniform(0, 2 * math.pi)
        face = int(r.integers(7, 10)) if n in odd else int(r.integers(1, 7))

        def one(d, cx, cy, ang=ang, face=face):
            body = rounded(58, 58, 18)
            d.polygon(turned(body, cx + 7 * S, cy + 11 * S, ang, S), fill=(0, 36, 18, 120))
            d.polygon(turned(body, cx + 3 * S, cy + 5 * S, ang, S), fill=(168, 162, 150, 255))
            d.polygon(turned(body, cx, cy, ang, S), fill=(238, 234, 222, 255))
            d.polygon(turned(rounded(51, 51, 15), cx - 1 * S, cy - 1.5 * S, ang, S), fill=(252, 250, 244, 255))
            for gx, gy in PIPS[face]:
                pr, colr = (15, (204, 30, 42, 255)) if face == 1 else (10.5, (22, 22, 28, 255))
                (qx, qy), = turned([(gx * 30, gy * 30)], cx, cy, ang, S)
                d.ellipse((qx - pr * S, qy - pr * S, qx + pr * S, qy + pr * S), fill=colr)
                d.ellipse((qx - (pr - 5) * S, qy - (pr - 5) * S, qx + (pr - 2) * S, qy + (pr - 2) * S), fill=(colr[0] + 30, colr[1] + 30, colr[2] + 34, 255))

        c.each(px, py, 110, one)
    return to_img(over(base, c.done()))


def suits():
    """Hearts, spades, diamonds and clubs, a wallpaper (and one suit nobody deals)."""
    x, y = grid()
    paper = noise(641, 1.0, 30)
    stripe = (((x + 32) // 64) % 2)[..., None]
    base = (np.array([240, 229, 204.0]) * (1 - stripe) + np.array([231, 217, 187.0]) * stripe) * (0.95 + 0.1 * paper)[..., None]
    c = Canvas()
    S = c.ss
    RED, BLACK, BLUE = (198, 30, 46, 255), (32, 28, 32, 255), (40, 110, 210, 255)

    def shape(d, cx, cy, kind, s, fill):
        def E(px, py, rr):
            d.ellipse((cx + (px - rr) * s, cy + (py - rr) * s, cx + (px + rr) * s, cy + (py + rr) * s), fill=fill)

        def Pg(pts):
            d.polygon([(cx + px * s, cy + py * s) for px, py in pts], fill=fill)

        if kind == "heart":
            E(-0.5, -0.3, 0.5)
            E(0.5, -0.3, 0.5)
            Pg([(-0.94, -0.06), (0, -0.34), (0.94, -0.06), (0, 1.0)])
        elif kind == "spade":
            E(-0.5, 0.16, 0.5)
            E(0.5, 0.16, 0.5)
            Pg([(-0.94, -0.08), (0, 0.2), (0.94, -0.08), (0, -1.06)])
            Pg([(0, 0.2), (-0.36, 1.0), (0.36, 1.0)])
        elif kind == "diamond":
            Pg([(0, -1.06), (0.76, 0), (0, 1.06), (-0.76, 0)])
        elif kind == "club":
            E(0, -0.52, 0.44)
            E(-0.5, 0.14, 0.44)
            E(0.5, 0.14, 0.44)
            E(0, -0.04, 0.3)
            Pg([(0, 0.0), (-0.32, 1.0), (0.32, 1.0)])
        else:  # the fifth suit: a star
            Pg([(math.sin(i * math.pi / 5) * (1.08 if i % 2 == 0 else 0.46), -math.cos(i * math.pi / 5) * (1.08 if i % 2 == 0 else 0.46)) for i in range(10)])

    order = ["heart", "spade", "diamond", "club"]
    ink = {"heart": RED, "diamond": RED, "spade": BLACK, "club": BLACK, "star": BLUE}
    for j in range(4):
        for i in range(4):
            big = "star" if (i, j) == (2, 1) else order[(i + j) % 4]
            little = order[(i + j + 2) % 4]
            for px, py, kind, sz in ((i * 256 + 128, j * 256 + 128, big, 78), (i * 256, j * 256, little, 26)):

                def one(d, cx, cy, kind=kind, sz=sz):
                    shape(d, cx + 4 * S, cy + 6 * S, kind, sz * S, (120, 96, 60, 90))
                    shape(d, cx, cy, kind, sz * S, ink[kind])

                c.each(px, py, sz * 1.3 + 10, one)
    return to_img(over(base, c.done()))


def dominoes():
    """Dominoes laid end to end, a line that winds across a table (each end matches the next)."""
    r = np.random.default_rng(651)
    x, y = grid()
    n1, n2 = noise(652, 2.4, 1, 6), noise(653, 1.0, 40)
    t = (y / N * 8 + n1 * 1.6 + n2 * 0.06) % 1.0
    wood = ramp(np.abs(t * 2 - 1), [(0, (74, 40, 22)), (0.6, (104, 60, 32)), (1, (128, 80, 44))])
    xs = noise(654, 1.0, 60)
    stretch = np.repeat(xs[:, ::16], 16, axis=1)
    base = wood * (0.9 + 0.2 * stretch)[..., None]
    C = N / 12
    # the line, cell by cell: up a column, across the top, down the next, across the foot
    cells = []
    for c0 in (0, 6):
        cells += [(c0, row) for row in range(10, 0, -1)] + [(c0 + 1, 1), (c0 + 2, 1)]
        cells += [(c0 + 3, row) for row in range(1, 11)] + [(c0 + 4, 10), (c0 + 5, 10)]
    pairs = [(cells[i], cells[i + 1]) for i in range(0, len(cells), 2)]
    vals = [int(r.integers(0, 7)) for _ in pairs]
    c = Canvas()
    S = c.ss
    HL, HW = C - 4.5, C / 2 - 4.5
    for k, ((ax, ay), (bx, by)) in enumerate(pairs):
        px, py = ((ax + bx) / 2 + 0.5) * C + r.uniform(-2, 2), ((ay + by) / 2 + 0.5) * C + r.uniform(-2, 2)
        ang = math.atan2(by - ay, bx - ax) + math.radians(r.uniform(-2.5, 2.5))
        va, vb = vals[k], vals[(k + 1) % len(vals)]

        def one(d, cx, cy, ang=ang, va=va, vb=vb):
            body = rounded(HL, HW, 11)
            d.polygon(turned(body, cx + 6 * S, cy + 9 * S, ang, S), fill=(20, 8, 0, 130))
            d.polygon(turned(body, cx + 2 * S, cy + 4 * S, ang, S), fill=(150, 136, 106, 255))
            d.polygon(turned(body, cx, cy, ang, S), fill=(48, 34, 24, 255))
            d.polygon(turned(rounded(HL - 3, HW - 3, 9), cx, cy, ang, S), fill=(242, 234, 210, 255))
            d.line(turned([(0, -HW + 9), (0, HW - 9)], cx, cy, ang, S), fill=(60, 44, 30, 255), width=int(3 * S))
            (qx, qy), = turned([(0, 0)], cx, cy, ang, S)
            d.ellipse((qx - 6 * S, qy - 6 * S, qx + 6 * S, qy + 6 * S), fill=(120, 90, 30, 255))
            d.ellipse((qx - 4 * S, qy - 4.5 * S, qx + 3 * S, qy + 2.5 * S), fill=(214, 176, 80, 255))
            for side, val in ((-1, va), (1, vb)):
                for gx, gy in PIPS[val]:
                    (qx, qy), = turned([(side * HL / 2 + gx * 21, gy * 21)], cx, cy, ang, S)
                    d.ellipse((qx - 8 * S, qy - 8 * S, qx + 8 * S, qy + 8 * S), fill=(22, 20, 24, 255))

        c.each(px, py, C + 20, one)
    return to_img(over(base, c.done()))


def scribble():
    """A child's wax crayons, all over the paper."""
    r = np.random.default_rng(661)
    paper = noise(662, 1.0, 20)
    base = np.ones((N, N, 3)) * np.array([246, 242, 230.0]) * (0.95 + 0.08 * paper)[..., None]
    c = Canvas()
    S = c.ss
    cols = [(226, 40, 44), (40, 100, 214), (44, 160, 70), (250, 196, 20), (244, 124, 26), (140, 70, 190), (240, 110, 170), (120, 76, 40), (30, 30, 36), (40, 180, 200)]

    def wobble(pts, amt=2.5, step=14):
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
            for i in range(n):
                u = i / n
                out.append((x0 + (x1 - x0) * u + r.normal(0, amt), y0 + (y1 - y0) * u + r.normal(0, amt)))
        out.append(pts[-1])
        return out

    def ring(cx, cy, rad, n=22, turns=1.08):
        return [(cx + math.cos(i / n * 2 * math.pi * turns) * rad, cy + math.sin(i / n * 2 * math.pi * turns) * rad) for i in range(n + 1)]

    def stroke(px, py, pts, col, width=10, reach=200):
        pts = wobble(pts)

        def one(d, cx, cy):
            q = [(cx + x * S, cy + y * S) for x, y in pts]
            d.line(q, fill=col + (236,), width=int(width * S), joint="curve")
            for ex, ey in (q[0], q[-1]):
                d.ellipse((ex - width * S / 2, ey - width * S / 2, ex + width * S / 2, ey + width * S / 2), fill=col + (236,))

        c.each(px, py, reach, one)

    # the scribbles: back and forth, as hard as the crayon will go
    for px, py, rad in scatter(r, 400, lambda n: r.uniform(80, 120), 0.8)[:15]:
        a, W, L, n = r.uniform(0, math.pi), rad * r.uniform(1.4, 2.0), rad * r.uniform(1.2, 1.9), int(r.integers(12, 20))
        pts = []
        for i in range(n):
            al, ac = (i / (n - 1) - 0.5) * W, (1 if i % 2 else -1) * L / 2 * r.uniform(0.65, 1.0)
            pts.append((al * math.cos(a) - ac * math.sin(a), al * math.sin(a) + ac * math.cos(a)))
        stroke(px, py, pts, cols[int(r.integers(len(cols)))], width=r.uniform(9, 13), reach=rad * 2.4)
    # and what was drawn on top
    kinds = ["sun", "house", "person", "flower", "star", "heart", "person", "spiral", "sun"]
    for (px, py, rad), kind in zip(scatter(r, 3000, lambda n: 118, 1.0), kinds):
        s = 96
        if kind == "sun":
            stroke(px, py, [(math.cos(i * 0.5) * i * 0.75, math.sin(i * 0.5) * i * 0.75) for i in range(56)], (250, 196, 20), 12)
            for i in range(9):
                a = i / 9 * 2 * math.pi
                stroke(px, py, [(math.cos(a) * 58, math.sin(a) * 58), (math.cos(a) * 98, math.sin(a) * 98)], (244, 124, 26), 9)
        elif kind == "house":
            stroke(px, py, [(-60, 90), (-60, -6), (60, -6), (60, 90), (-60, 90)], (226, 40, 44), 10)
            stroke(px, py, [(-78, -4), (0, -84), (78, -4)], (120, 76, 40), 11)
            stroke(px, py, [(-14, 90), (-14, 40), (16, 40), (16, 90)], (40, 100, 214), 9)
            stroke(px, py, [(26, 16), (48, 16), (48, 38), (26, 38), (26, 16)], (40, 100, 214), 8)
        elif kind == "person":
            col = cols[int(r.integers(len(cols) - 3))]
            stroke(px, py, ring(0, -58, 24), col, 10)
            stroke(px, py, [(0, -34), (0, 34)], col, 10)
            stroke(px, py, [(-50, -20), (0, -6), (50, -24)], col, 10)
            stroke(px, py, [(-38, 96), (0, 34), (38, 96)], col, 10)
            stroke(px, py, [(-10, -52), (0, -46), (10, -52)], (30, 30, 36), 5)
        elif kind == "flower":
            stroke(px, py, [(0, 10), (6, 96)], (44, 160, 70), 10)
            stroke(px, py, [(4, 60), (36, 40), (8, 74)], (44, 160, 70), 9)
            for i in range(6):
                a = i / 6 * 2 * math.pi
                stroke(px, py, ring(math.cos(a) * 34, -30 + math.sin(a) * 34, 20, 14), (240, 110, 170), 9)
            stroke(px, py, ring(0, -30, 10, 10, 2.0), (250, 196, 20), 10)
        elif kind == "star":
            stroke(px, py, [(math.sin(i * 4 * math.pi / 5) * s * 0.9, -math.cos(i * 4 * math.pi / 5) * s * 0.9) for i in range(6)], (140, 70, 190), 11)
        elif kind == "heart":
            stroke(px, py, [(0, 70), (-70, -6), (-64, -50), (-30, -64), (0, -30), (30, -64), (64, -50), (70, -6), (0, 70)], (226, 40, 44), 12)
        else:
            stroke(px, py, [(math.cos(i * 0.42) * i * 1.5, math.sin(i * 0.42) * i * 1.5) for i in range(60)], (40, 100, 214), 10)
    wax = np.asarray(c.done(), float)
    grain = noise(663, 0.7, 90)
    wax[..., 3] *= 0.5 + 0.5 * np.clip((grain - 0.36) * 14, 0, 1)
    return to_img(over(base, wax))


TILES = {"ducks": ducks, "studs": studs, "marbles": marbles, "dice": dice, "suits": suits, "dominoes": dominoes, "scribble": scribble}
SMALL = {}
QUALITY = {"scribble": 76}  # (the wax is all grain: saved a little harder, to keep the file small)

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
