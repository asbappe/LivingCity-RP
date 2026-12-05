#!/usr/bin/env python3
"""More nonsense for the strange dreams (the owner, 5 December: "add more nonsense dream textures"): seamless
1024 x 1024 tiles for materials/livingcity/dreams/, picked at random by LC.DreamNonsense
(LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is tiles.py's.

Run: python3 _dev/posters/tiles2.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, light, noise, over, ramp, seam, to_arr, to_img, wrap_blur  # noqa: E402


def scatter(r, tries, radius, gap=1.0):
    """Places for things that must not touch, on a tile that wraps: [(x, y, r)]."""
    spots = []
    for _ in range(tries):
        px, py, rad = r.uniform(0, N), r.uniform(0, N), radius(len(spots))
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > (rad + qr) * gap for qx, qy, qr in spots):
            spots.append((px, py, rad))
    return spots


# ---- batch 6 --------------------------------------------------------------------------------------

def cowhide():
    """A cow: black patches on white hair."""
    b = noise(201, 3.0, 1, 5)
    edge = noise(202, 2.0, 6, 40) - 0.5
    m = np.clip((b + edge * 0.12 - 0.52) * 30, 0, 1)
    hair = noise(203, 1.0, 60)
    out = np.array([238, 232, 220.0]) * (1 - m[..., None]) + np.array([30, 24, 22.0]) * m[..., None]
    return to_img(out * (0.88 + 0.24 * hair)[..., None])


def sprinkles():
    """Pink icing and sprinkles."""
    r = np.random.default_rng(211)
    diff, spec = light(noise(212, 3.0, 1, 6), 0.5, shine=0.5, gloss=30)
    base = np.array([244, 150, 190.0]) * (0.86 + 0.2 * diff[..., None]) + spec[..., None] * 120
    c = Canvas()
    S = c.ss
    cols = [(250, 240, 90), (90, 200, 250), (250, 250, 250), (120, 220, 120), (250, 120, 60), (170, 110, 230), (240, 70, 90)]
    for _ in range(330):
        px, py, a, L, col = r.uniform(0, N), r.uniform(0, N), r.uniform(0, math.pi), r.uniform(22, 34), cols[int(r.integers(len(cols)))]

        def one(d, cx, cy, a=a, L=L, col=col):
            dx, dy = math.cos(a) * L * S / 2, math.sin(a) * L * S / 2
            d.line((cx - dx + 3 * S, cy - dy + 4 * S, cx + dx + 3 * S, cy + dy + 4 * S), fill=(150, 60, 100, 110), width=int(10 * S))
            d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=col + (255,), width=int(10 * S))
            for ex, ey in ((cx - dx, cy - dy), (cx + dx, cy + dy)):
                d.ellipse((ex - 5 * S, ey - 5 * S, ex + 5 * S, ey + 5 * S), fill=col + (255,))
            d.line((cx - dx * 0.6 - 2 * S, cy - dy * 0.6 - 2 * S, cx + dx * 0.6 - 2 * S, cy + dy * 0.6 - 2 * S), fill=(255, 255, 255, 120), width=int(2 * S))

        c.each(px, py, 30, one)
    return to_img(over(base, c.done()))


def eggs():
    """Fried eggs on a blue cloth."""
    r = np.random.default_rng(221)
    cloth = noise(222, 1.2, 30)
    base = np.array([60, 130, 190.0]) * (0.88 + 0.22 * cloth)[..., None]
    c = Canvas()
    S = c.ss
    for (px, py, rad) in scatter(r, 3000, lambda n: r.uniform(64, 100), 1.34):
        lobes = [(r.uniform(0, 2 * math.pi), r.uniform(0.25, 0.5), r.uniform(0.5, 0.74)) for _ in range(6)]

        def one(d, cx, cy, rad=rad, lobes=lobes):
            R = rad * S
            for sh, col in (((5 * S, 8 * S), (20, 60, 100, 90)), ((0, 0), (250, 248, 240, 255))):
                for a, off, sz in lobes:
                    ex, ey = cx + math.cos(a) * R * off + sh[0], cy + math.sin(a) * R * off + sh[1]
                    d.ellipse((ex - R * sz, ey - R * sz, ex + R * sz, ey + R * sz), fill=col)
                d.ellipse((cx - R * 0.62 + sh[0], cy - R * 0.62 + sh[1], cx + R * 0.62 + sh[0], cy + R * 0.62 + sh[1]), fill=col)
            yx, yy, yr = cx + R * 0.08, cy - R * 0.05, R * 0.36
            d.ellipse((yx - yr, yy - yr, yx + yr, yy + yr), fill=(236, 150, 22, 255))
            d.ellipse((yx - yr * 0.86, yy - yr * 0.9, yx + yr * 0.7, yy + yr * 0.66), fill=(250, 190, 44, 255))
            d.ellipse((yx - yr * 0.56, yy - yr * 0.62, yx - yr * 0.12, yy - yr * 0.3), fill=(255, 246, 210, 230))

        c.each(px, py, rad * 1.4 + 12, one)
    return to_img(over(base, wrap_blur(c.done(), 0.8)))


def opart():
    """A black and white checker that bulges and pinches."""
    x, y = grid()
    w1, w2 = noise(231, 3.2, 1, 4) - 0.5, noise(232, 3.2, 1, 4) - 0.5
    u = x / N * 2 * np.pi * 10 + w1 * 14
    v = y / N * 2 * np.pi * 10 + w2 * 14
    m = np.clip(np.sin(u) * np.sin(v) * 40 + 0.5, 0, 1)
    return to_img(np.dstack([20 + m * 226, 20 + m * 222, 22 + m * 212]))


def clouds():
    """A painted sky: small white clouds on blue, all the way across."""
    n1, n2 = noise(241, 3.0, 2, 14), noise(242, 2.2, 8, 80)
    d = np.clip((n1 + 0.25 * (n2 - 0.5) - 0.5) * 7, 0, 1)
    diff, _ = light(n1 * d, 2.2, sun=(0.0, -0.8, 0.6))
    cl = np.dstack([196 + 59 * diff, 206 + 49 * diff, 226 + 29 * diff])
    out = np.array([84, 150, 222.0]) * (1 - d[..., None]) + cl * d[..., None]
    return to_img(out)


def jigsaw():
    """A jigsaw, done: every piece its own colour."""
    r = np.random.default_rng(251)
    G, C = 4, N // 4
    pastel = [(238, 150, 150), (240, 200, 120), (236, 232, 130), (150, 214, 150), (130, 200, 226), (160, 160, 236), (214, 150, 226), (240, 170, 200)]
    col = [[pastel[(i * 3 + j * 5 + int(r.integers(2))) % len(pastel)] for j in range(G)] for i in range(G)]
    c = Canvas(bg=(0, 0, 0, 255))
    S = c.ss
    d0 = c.layer()
    from PIL import ImageDraw
    d = ImageDraw.Draw(c.im, "RGBA")
    dark = (40, 34, 40, 255)
    for i in range(G):
        for j in range(G):
            d.rectangle((i * C * S, j * C * S, (i + 1) * C * S, (j + 1) * C * S), fill=col[i][j] + (255,))
    for k in range(G + 1):
        d.line((k * C * S, 0, k * C * S, N * S), fill=dark, width=5 * S)
        d.line((0, k * C * S, N * S, k * C * S), fill=dark, width=5 * S)
    KR, NECK, OUT = 34, 20, 30
    for i in range(G):
        for j in range(G):
            for vert in (True, False):
                # the edge on this cell's right (vert) or foot: whose knob is it?
                mine = r.random() < 0.5
                owner = col[i][j] if mine else (col[(i + 1) % G][j] if vert else col[i][(j + 1) % G])
                sgn = 1 if mine else -1
                ex, ey = ((i + 1) * C, j * C + C / 2) if vert else (i * C + C / 2, (j + 1) * C)

                def one(dd, cx, cy, vert=vert, sgn=sgn, owner=owner):
                    kx, ky = (cx + sgn * OUT * S, cy) if vert else (cx, cy + sgn * OUT * S)
                    nx0, nx1 = sorted((cx - sgn * 6 * S, kx)) if vert else (cx - NECK * S, cx + NECK * S)
                    ny0, ny1 = (cy - NECK * S, cy + NECK * S) if vert else sorted((cy - sgn * 6 * S, ky))
                    o = 3 * S
                    dd.ellipse((kx - KR * S - o, ky - KR * S - o, kx + KR * S + o, ky + KR * S + o), fill=dark)
                    if vert:
                        dd.rectangle((nx0, ny0 - o, nx1, ny1 + o), fill=dark)
                    else:
                        dd.rectangle((nx0 - o, ny0, nx1 + o, ny1), fill=dark)
                    dd.ellipse((kx - KR * S, ky - KR * S, kx + KR * S, ky + KR * S), fill=owner + (255,))
                    dd.rectangle((nx0, ny0, nx1, ny1), fill=owner + (255,))

                c.each(ex, ey, 80, one)
    out = to_arr(c.done())
    card = noise(252, 1.2, 40)
    return to_img(out * (0.9 + 0.18 * card)[..., None])


def spaghetti():
    """Spaghetti, in its sauce."""
    r = np.random.default_rng(261)
    sauce = noise(262, 2.2, 3, 40)
    base = ramp(sauce, [(0, (120, 24, 14)), (0.5, (176, 44, 22)), (1, (214, 84, 36))])
    c = Canvas()
    S = c.ss
    for _ in range(64):
        px, py, a, curv = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 2 * math.pi), r.uniform(-0.05, 0.05)
        pts = [(0.0, 0.0)]
        for _i in range(58):
            curv = float(np.clip(curv + r.normal(0, 0.035), -0.16, 0.16))
            a += curv
            pts.append((pts[-1][0] + math.cos(a) * 12, pts[-1][1] + math.sin(a) * 12))
        reach = max(math.hypot(x, y) for x, y in pts) + 20

        def one(d, cx, cy, pts=pts):
            q = [(cx + x * S, cy + y * S) for x, y in pts]
            d.line(q, fill=(140, 84, 26, 255), width=int(18 * S), joint="curve")
            d.line(q, fill=(236, 204, 120, 255), width=int(13 * S), joint="curve")
            d.line([(x - 2 * S, y - 2.5 * S) for x, y in q], fill=(250, 234, 172, 255), width=int(4 * S), joint="curve")
            for ex, ey in (q[0], q[-1]):
                d.ellipse((ex - 6.5 * S, ey - 6.5 * S, ex + 6.5 * S, ey + 6.5 * S), fill=(236, 204, 120, 255))

        c.each(px, py, reach, one)
    return to_img(over(base, c.done()))


TILES = {"cowhide": cowhide, "sprinkles": sprinkles, "eggs": eggs, "opart": opart, "clouds": clouds, "jigsaw": jigsaw, "spaghetti": spaghetti}
SMALL = {}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name in (sys.argv[2:] or list(TILES)):
        im = TILES[name]()
        path = os.path.join(out, name + ".jpg")
        if name in SMALL:
            im = im.resize((512, 512), Image.LANCZOS)
        im.save(path, quality=SMALL.get(name, 86), optimize=True)
        lr, tb, usual = seam(im)
        print("%-10s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
