#!/usr/bin/env python3
"""More nonsense for the strange dreams, snacks and sweets (the owner, 5 December: "add more nonsense
dream textures"): seamless 1024 x 1024 tiles for materials/livingcity/dreams/, picked at random by
LC.DreamNonsense (LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is tiles.py's.

Run: python3 _dev/posters/tiles5.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, noise, over, ramp, seam, to_img, wrap_blur  # noqa: E402
from tiles2 import scatter  # noqa: E402


def mix(a, b, t):
    return tuple(int(round(x * (1 - t) + y * t)) for x, y in zip(a, b))


def disc(d, x, y, rad, fill):
    d.ellipse((x - rad, y - rad, x + rad, y + rad), fill=fill)


def ring(d, x, y, outer, inner, fill):
    d.ellipse((x - outer, y - outer, x + outer, y + outer), outline=fill, width=max(1, int(round(outer - inner))))


def popcorn():
    """Popcorn, a heap of it: butter yellow and white."""
    r = np.random.default_rng(501)
    base = np.array([104, 58, 20.0]) * (0.8 + 0.4 * noise(502, 2.0, 4, 60))[..., None]
    c = Canvas()
    S = c.ss
    white, butter = (252, 246, 226), (250, 208, 84)
    for _ in range(340):
        px, py, rad = r.uniform(0, N), r.uniform(0, N), r.uniform(44, 62)
        n = int(r.integers(5, 8))
        a0 = r.uniform(0, 2 * math.pi)
        lobes = [(a0 + i * 2 * math.pi / n + r.uniform(-0.3, 0.3), r.uniform(0.36, 0.52), r.uniform(0.38, 0.52), butter if r.random() < 0.34 else white) for i in range(n)]
        hull = (r.uniform(0, 2 * math.pi), r.uniform(0.0, 0.2))

        def one(d, cx, cy, rad=rad, lobes=lobes, hull=hull):
            R = rad * S
            pts = [(cx + math.cos(a) * R * off, cy + math.sin(a) * R * off, R * sz, col) for a, off, sz, col in lobes]
            for ex, ey, er, _c in pts:  # (what it throws on the heap under it)
                disc(d, ex + 6 * S, ey + 9 * S, er, (50, 24, 6, 110))
            for ex, ey, er, _c in pts:
                disc(d, ex, ey, er + 3 * S, (160, 104, 36, 255))
            disc(d, cx, cy, R * 0.4, (236, 220, 180, 255))
            for ex, ey, er, col in pts:
                disc(d, ex, ey, er, mix(col, (196, 140, 50), 0.34) + (255,))
                disc(d, ex - er * 0.13, ey - er * 0.15, er * 0.84, col + (255,))
                disc(d, ex - er * 0.34, ey - er * 0.38, er * 0.24, (255, 255, 250, 200))
            hx, hy = cx + math.cos(hull[0]) * R * hull[1], cy + math.sin(hull[0]) * R * hull[1]
            d.ellipse((hx - R * 0.16, hy - R * 0.1, hx + R * 0.16, hy + R * 0.1), fill=(176, 108, 34, 255))
            d.ellipse((hx - R * 0.1, hy - R * 0.08, hx + R * 0.1, hy + R * 0.02), fill=(214, 150, 60, 255))

        c.each(px, py, rad * 1.1 + 16, one)
    return to_img(over(base, c.done()))


def peas():
    """Peas, a plate of them with no edge; a few have rolled away."""
    r = np.random.default_rng(511)
    base = np.array([240, 234, 216.0]) * (0.94 + 0.1 * noise(512, 1.6, 2, 30))[..., None]
    COLS, ROWS, R = 12, 14, 41
    sx, sy = N / COLS, N / ROWS

    def at(i, j):
        return (i + (0.5 if j % 2 else 0.0)) * sx + sx / 4, j * sy + sy * 0.28

    gone, strays = set(), []
    for _ in range(8):
        i, j = int(r.integers(COLS)), int(r.integers(ROWS))
        gone.update([(i, j), ((i + 1) % COLS, j)])
        if r.random() < 0.6:
            gone.add((i, (j + 1) % ROWS))
        if r.random() < 0.5:  # (one came to rest in the gap, out of line)
            hx, hy = at(i, j)
            strays.append((hx + sx * 0.5 + r.uniform(-10, 10), hy + r.uniform(-4, 16), R * 0.94))
    spots = [(at(i, j)[0] + r.normal(0, 2.5), at(i, j)[1] + r.normal(0, 2.5), R * r.uniform(0.92, 1.03))
             for j in range(ROWS) for i in range(COLS) if (i, j) not in gone] + strays
    c = Canvas()
    S = c.ss
    for i, j in sorted(gone):  # (where each sat: a damp mark)
        gx, gy = at(i, j)
        c.each(gx, gy, R, lambda d, cx, cy: disc(d, cx, cy, R * 0.8 * S, (224, 222, 196, 255)))
    for px, py, rad in spots:
        c.each(px, py, rad + 14, lambda d, cx, cy, rad=rad: disc(d, cx + 5 * S, cy + 7 * S, rad * S, (120, 108, 70, 96)))
    for px, py, rad in spots:
        def one(d, cx, cy, rad=rad):
            q = rad * S
            disc(d, cx, cy, q, (46, 100, 30, 255))
            disc(d, cx, cy, q - 3 * S, (90, 160, 48, 255))
            disc(d, cx - q * 0.12, cy - q * 0.14, q * 0.78, (124, 200, 70, 255))
            d.ellipse((cx - q * 0.5, cy - q * 0.56, cx - q * 0.1, cy - q * 0.26), fill=(236, 252, 206, 220))

        c.each(px, py, rad + 4, one)
    return to_img(over(base, c.done()))


def donuts():
    """Ring doughnuts, iced pink, brown and white, on mint."""
    r = np.random.default_rng(521)
    base = np.array([164, 226, 198.0]) * (0.94 + 0.1 * noise(522, 1.6, 2, 24))[..., None]
    icings = [(244, 126, 170), (112, 64, 36), (250, 244, 232)]
    bits = [(250, 236, 90), (90, 196, 246), (250, 250, 250), (120, 216, 120), (240, 70, 90), (244, 126, 170)]
    c = Canvas()
    S = c.ss
    made = []
    for k, (px, py, rad) in enumerate(scatter(r, 5000, lambda n: r.uniform(84, 112), 1.07)):
        ice = icings[k % 3]
        drips = [(r.uniform(0, 2 * math.pi), r.uniform(0.07, 0.13)) for _ in range(12)]
        spr = [(r.uniform(0, 2 * math.pi), r.uniform(0.56, 0.8), r.uniform(0, math.pi), bits[int(r.integers(len(bits)))]) for _ in range(16)] if r.random() < 0.6 else []
        made.append((px, py, rad, ice, drips, spr))
    for px, py, rad, *_rest in made:
        c.each(px, py, rad + 20, lambda d, cx, cy, rad=rad: ring(d, cx + 7 * S, cy + 10 * S, rad * S, rad * S * 0.36, (60, 130, 104, 110)))
    for px, py, rad, ice, drips, spr in made:
        def one(d, cx, cy, rad=rad, ice=ice, drips=drips, spr=spr):
            R = rad * S
            ring(d, cx, cy, R, R * 0.34, (156, 100, 44, 255))
            ring(d, cx, cy, R - 3 * S, R * 0.34 + 3 * S, (224, 166, 92, 255))
            ring(d, cx, cy, R * 0.84, R * 0.5, ice + (255,))
            for a, sz in drips:
                disc(d, cx + math.cos(a) * R * 0.83, cy + math.sin(a) * R * 0.83, R * sz, ice + (255,))
                disc(d, cx + math.cos(a + 0.26) * R * 0.5, cy + math.sin(a + 0.26) * R * 0.5, R * sz * 0.7, ice + (255,))
            for a, off, rot, col in spr:
                if col == ice:
                    continue
                ex, ey = cx + math.cos(a) * R * off, cy + math.sin(a) * R * off
                dx, dy = math.cos(rot) * R * 0.07, math.sin(rot) * R * 0.07
                d.line((ex - dx, ey - dy, ex + dx, ey + dy), fill=col + (255,), width=int(R * 0.05))
            q = R * 0.72
            d.arc((cx - q, cy - q, cx + q, cy + q), 196, 262, fill=(255, 255, 255, 150), width=int(R * 0.06))

        c.each(px, py, rad + 6, one)
    return to_img(over(base, c.done()))


def candycane():
    """Candy canes laid side by side, each twisting the other way from its neighbour."""
    x, y = grid()
    CANES, TURNS = 8, 4
    W = N / CANES
    xs = x + W / 2  # (the tile's edge runs down the middle of a cane)
    i = np.floor(xs / W)
    t = np.clip((xs - i * W) / W * 2 - 1, -1, 1)
    i = i % CANES
    th = np.arcsin(t)
    way = np.where(i % 2 == 0, 1.0, -1.0)
    ph = (y / N * TURNS + way * th / (2 * np.pi) + i * 0.375) % 1.0

    def band(mid, width):
        return np.clip((width / 2 - np.abs((ph - mid + 0.5) % 1.0 - 0.5)) * 110, 0, 1)

    red = np.clip(band(0.2, 0.3) + band(0.56, 0.06) + band(0.68, 0.06), 0, 1)[..., None]
    col = np.array([252, 246, 238.0]) * (1 - red) + np.array([212, 20, 38.0]) * red
    shade = 0.36 + 0.64 * np.cos(th) ** 0.7
    gloss = np.exp(-((t + 0.4) / 0.11) ** 2) * 0.8 + np.exp(-((t - 0.6) / 0.07) ** 2) * 0.18
    return to_img(col * shade[..., None] + gloss[..., None] * 255)


def bacon():
    """Rashers of streaky bacon, side by side."""
    x, y = grid()
    r = np.random.default_rng(531)
    RASH = 6
    W = N / RASH
    wide = W - 12
    streak = noise(532, 2.0, 1, 40)
    streak = streak[:, (np.arange(N) * 3) % N]  # (drawn out along the rasher)
    fine = noise(533, 1.4, 20, 200)
    out = np.zeros((N, N, 3)) + np.array([44, 30, 26.0])
    out *= (0.85 + 0.3 * noise(534, 1.5, 8, 80))[..., None]
    fat, meat1, meat2, meat3 = (240, 206, 166), (146, 34, 30), (198, 66, 50), (176, 46, 38)
    stops = [(0, fat), (0.1, fat), (0.15, meat1), (0.3, meat2), (0.34, fat), (0.41, fat), (0.45, meat3), (0.61, meat2), (0.65, fat), (0.71, fat),
             (0.75, meat1), (0.89, meat2), (0.93, fat), (1, fat)]
    yy = y / N * 2 * np.pi
    for k in range(RASH):
        p1, p2, p3 = r.uniform(0, 2 * np.pi, 3)
        sway = 15 * np.sin(yy * 2 + p1) + 7 * np.sin(yy * 5 + p2)
        crinkle = np.sin(yy * 9 + p3 + 1.4 * np.sin(yy * 3 + p1))
        u = (x - (k * W + 6 + sway + 4 * crinkle) + N / 2) % N - N / 2
        v = u / wide
        inside = np.clip(np.minimum(u, wide - u) * 0.7 + 0.5, 0, 1)
        vv = v if k % 2 == 0 else 1 - v
        vv = np.clip(vv + (streak - 0.5) * 0.16 + 0.03 * np.sin(yy * 4 + p2), 0, 1)
        col = ramp(vv, stops)
        ripple = np.sin(yy * 9 + p3 + 1.4 * np.sin(yy * 3 + p1) + v * 1.6)
        edge = np.clip(np.minimum(v, 1 - v) * 10, 0, 1)
        lit = (0.84 + 0.16 * ripple) * (0.74 + 0.26 * edge) * (0.94 + 0.12 * fine)
        col = col * lit[..., None] + (np.clip(ripple - 0.78, 0, 1) * 90 * edge)[..., None]
        out = out * (1 - inside[..., None]) + col * inside[..., None]
    return to_img(out)


def swissroll():
    """Slices of Swiss roll: sponge, cream and jam, wound up."""
    r = np.random.default_rng(541)
    base = np.array([50, 118, 128.0]) * (0.9 + 0.2 * noise(542, 1.6, 2, 30))[..., None]
    c = Canvas()
    S = c.ss
    made = []
    for k, (px, py, rad) in enumerate(scatter(r, 5000, lambda n: r.uniform(92, 124), 1.06)):
        choc = k % 3 == 2
        a0, way = r.uniform(0, 2 * math.pi), (1 if r.random() < 0.5 else -1)
        crumbs = [(r.uniform(0, 2 * math.pi), r.uniform(0.1, 0.9), r.uniform(0.012, 0.028)) for _ in range(26)]
        made.append((px, py, rad, choc, a0, way, crumbs))
    for px, py, rad, *_rest in made:
        c.each(px, py, rad + 22, lambda d, cx, cy, rad=rad: disc(d, cx + 7 * S, cy + 10 * S, rad * S, (16, 56, 64, 120)))
    for px, py, rad, choc, a0, way, crumbs in made:
        def one(d, cx, cy, rad=rad, choc=choc, a0=a0, way=way, crumbs=crumbs):
            R = rad * S
            crust, sponge, crumb = ((84, 46, 24), (128, 78, 42), (104, 60, 30)) if choc else ((170, 106, 44), (242, 202, 112), (222, 174, 84))
            disc(d, cx, cy, R, crust + (255,))
            disc(d, cx, cy, R - 5 * S, sponge + (255,))
            for a, off, sz in crumbs:
                disc(d, cx + math.cos(a) * R * off, cy + math.sin(a) * R * off, R * sz, crumb + (255,))
            turns, steps = 2.6, 90
            pts = []
            for i in range(steps + 1):
                f = i / steps
                rr, a = R * (0.1 + 0.76 * f), a0 + way * f * turns * 2 * math.pi
                pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
            d.line(pts, fill=(255, 250, 238, 255), width=int(R * 0.15), joint="curve")
            for ex, ey in (pts[0], pts[-1]):
                disc(d, ex, ey, R * 0.075, (255, 250, 238, 255))
            d.line(pts, fill=(204, 26, 48, 255), width=int(R * 0.055), joint="curve")
            q = R - 9 * S
            d.arc((cx - q, cy - q, cx + q, cy + q), 200, 250, fill=(255, 255, 255, 110), width=int(4 * S))

        c.each(px, py, rad + 4, one)
    return to_img(over(base, c.done()))


def outline(half, inset=0.0, bend=0.0, n=26):
    """A sweet's outline from its half-width along its length (half(t): t 0 at the foot, 1 at the top);
    it lies along y, from 1 down to -1. inset: the same shape, that much smaller all round."""
    side = []
    for i in range(n + 1):
        t = i / n
        yy = (1 - inset) - (2 - 2 * inset) * t
        side.append((max(half(t) - inset, 0.012), yy, bend * (1 - yy * yy) - bend / 2))
    return [(-w + b, yy) for w, yy, b in side] + [(w + b, yy) for w, yy, b in reversed(side)]


def bottle(t):
    if t < 0.06:
        return 0.5 * math.sqrt(max(1 - ((0.06 - t) / 0.06) ** 2, 0))
    if t < 0.5:
        return 0.5
    if t < 0.68:
        return 0.35 + 0.15 * math.cos((t - 0.5) / 0.18 * math.pi)
    if t < 0.86:
        return 0.2
    return 0.28 * math.sqrt(max(1 - ((t - 0.93) / 0.075) ** 4, 0)) if t < 1 else 0.012


def drop(t):
    foot = math.sqrt(max(1 - ((0.08 - t) / 0.08) ** 2, 0)) if t < 0.08 else 1.0
    return 0.7 * foot * math.sqrt(max(1 - t ** 2.4, 0))


def bean(t):
    return 0.46 * max(1 - (2 * t - 1) ** 2, 0) ** 0.42


def gummies():
    """Jelly sweets on white: drops, beans and little bottles."""
    r = np.random.default_rng(551)
    base = np.array([250, 248, 244.0]) * (0.97 + 0.05 * noise(552, 1.6, 2, 30))[..., None]
    cols = [(230, 36, 58), (250, 136, 26), (248, 206, 34), (84, 186, 66), (150, 78, 212), (250, 104, 168), (52, 156, 232)]
    kinds = [(bottle, 0.0, 1.0), (drop, 0.0, 0.86), (bean, 0.3, 0.9)]
    c = Canvas()
    S = c.ss
    made = []
    for k, (px, py, rad) in enumerate(scatter(r, 6000, lambda n: r.uniform(50, 66), 0.9)):
        half, bend, size = kinds[int(r.integers(len(kinds)))]
        made.append((px, py, rad * size, half, bend, r.uniform(0, 2 * math.pi), cols[int(r.integers(len(cols)))]))

    def turned(pts, cx, cy, k, ang, dx=0.0, dy=0.0):
        ca, sa = math.cos(ang), math.sin(ang)
        return [(cx + (px * ca - py * sa) * k + dx, cy + (px * sa + py * ca) * k + dy) for px, py in pts]

    for px, py, rad, half, bend, ang, col in made:
        c.each(px, py, rad + 16, lambda d, cx, cy, rad=rad, half=half, bend=bend, ang=ang, col=col:
               d.polygon(turned(outline(half, 0, bend), cx, cy, rad * S, ang, 5 * S, 8 * S), fill=mix(col, (120, 110, 110), 0.5) + (84,)))
    for px, py, rad, half, bend, ang, col in made:
        def one(d, cx, cy, rad=rad, half=half, bend=bend, ang=ang, col=col):
            k = rad * S
            d.polygon(turned(outline(half, 0, bend), cx, cy, k, ang), fill=mix(col, (30, 10, 30), 0.42) + (255,))
            d.polygon(turned(outline(half, 0.06, bend), cx, cy, k, ang), fill=col + (255,))
            d.polygon(turned(outline(half, 0.17, bend), cx, cy, k, ang), fill=mix(col, (255, 255, 255), 0.3) + (255,))
            # the light on it: a streak up one side of the body, and a spot
            w = half(0.3)
            streak = [(-w * 0.62 + bend * 0.5 - bend / 2, 0.62), (-w * 0.62 + bend * 0.9 - bend / 2, 0.12)]
            q = turned(streak, cx, cy, k, ang)
            d.line(q, fill=(255, 255, 255, 215), width=int(k * 0.085))
            for ex, ey in q:
                disc(d, ex, ey, k * 0.042, (255, 255, 255, 215))
            sx_, sy_ = turned([(w * 0.34 + bend * 0.9 - bend / 2, -0.02)], cx, cy, k, ang)[0]
            disc(d, sx_, sy_, k * 0.05, (255, 255, 255, 170))

        c.each(px, py, rad + 4, one)
    return to_img(over(base, wrap_blur(c.done(), 0.6)))


TILES = {"popcorn": popcorn, "peas": peas, "donuts": donuts, "candycane": candycane, "bacon": bacon, "swissroll": swissroll, "gummies": gummies}
SMALL = {}
QUALITY = {"popcorn": 74, "peas": 82}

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
