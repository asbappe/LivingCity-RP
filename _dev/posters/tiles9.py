#!/usr/bin/env python3
"""More nonsense for the strange dreams, batch 9 (the owner, 5 December: "add more nonsense dream
textures"): bits of people, as wallpaper. Seamless 1024 x 1024 tiles for materials/livingcity/dreams/,
picked at random by LC.DreamNonsense (LC.DreamNonsenseArt, sv_livingcity_strangedreams.lua). The kit is
tiles.py's.

Run: python3 _dev/posters/tiles9.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, light, noise, over, ramp, seam, to_arr, to_img, wrap_blur  # noqa: E402
from tiles2 import scatter  # noqa: E402


def smooth(pts, k=8):
    """A closed curve through the points (a point given twice makes a corner)."""
    out, n = [], len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * p1[a] + (-p0[a] + p2[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t
                                    + (-p0[a] + 3 * p1[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    return out


def place(pts, cx, cy, S, ang=0.0, sc=1.0):
    """Points drawn round 0, 0 put at cx, cy on the canvas (turned, sized)."""
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + (x * ca - y * sa) * sc * S, cy + (x * sa + y * ca) * sc * S) for x, y in pts]


def heart(size):
    pts = []
    for i in range(40):
        t = i / 40 * 2 * math.pi
        pts.append((16 * math.sin(t) ** 3 * size / 17, -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) * size / 17))
    return pts


# ---- batch 9: bits of people ------------------------------------------------------------------

def lips():
    """Red lips in rows on pale pink; one row blows a kiss."""
    r = np.random.default_rng(901)
    paper = noise(902, 1.4, 20, 200)
    base = np.array([250, 222, 228.0]) * (0.96 + 0.07 * paper)[..., None]
    c = Canvas()
    S = c.ss
    DARK, UP, LOW, LINE = (120, 10, 34, 255), (196, 22, 46, 255), (228, 38, 62, 255), (96, 6, 26, 255)
    w, h = 88.0, 40.0
    upper = smooth([(-w, 2), (-w, 2), (-0.62 * w, -0.56 * h), (-0.3 * w, -0.98 * h), (-0.1 * w, -0.9 * h), (0, -0.66 * h), (0.1 * w, -0.9 * h), (0.3 * w, -0.98 * h),
                    (0.62 * w, -0.56 * h), (w, 2), (w, 2), (0.5 * w, 0.1 * h), (0.2 * w, 0.2 * h), (0, 0.13 * h), (-0.2 * w, 0.2 * h), (-0.5 * w, 0.1 * h)])
    lower = smooth([(-w, 2), (-w, 2), (-0.5 * w, 0.1 * h), (-0.2 * w, 0.2 * h), (0, 0.13 * h), (0.2 * w, 0.2 * h), (0.5 * w, 0.1 * h), (w, 2), (w, 2),
                    (0.68 * w, 0.74 * h), (0.32 * w, 1.14 * h), (0, 1.22 * h), (-0.32 * w, 1.14 * h), (-0.68 * w, 0.74 * h)])
    mouth = [(-w, 2), (-0.5 * w, 0.1 * h), (-0.2 * w, 0.2 * h), (0, 0.13 * h), (0.2 * w, 0.2 * h), (0.5 * w, 0.1 * h), (w, 2)]
    kw, kh = 46.0, 46.0
    kup = smooth([(-kw, 0), (-0.86 * kw, -0.6 * kh), (-0.44 * kw, -0.98 * kh), (0, -0.7 * kh), (0.44 * kw, -0.98 * kh), (0.86 * kw, -0.6 * kh), (kw, 0),
                  (0.5 * kw, 0.2 * kh), (0, 0.26 * kh), (-0.5 * kw, 0.2 * kh)])
    klow = smooth([(-kw, 0), (-0.5 * kw, 0.2 * kh), (0, 0.26 * kh), (0.5 * kw, 0.2 * kh), (kw, 0), (0.86 * kw, 0.74 * kh), (0.44 * kw, 1.2 * kh), (0, 1.32 * kh),
                   (-0.44 * kw, 1.2 * kh), (-0.86 * kw, 0.74 * kh)])
    for j in range(4):
        for i in range(4):
            px, py = i * 256 + 128 + (128 if j % 2 else 0), j * 256 + 118
            ang = r.uniform(-0.07, 0.07)

            def smile(d, cx, cy, ang=ang):
                for pts, col in ((upper, UP), (lower, LOW)):
                    q = place(pts, cx, cy, S, ang)
                    d.polygon(q, fill=col)
                    d.line(q + [q[0]], fill=DARK, width=int(4 * S), joint="curve")
                d.line(place(mouth, cx, cy, S, ang), fill=LINE, width=int(5 * S), joint="curve")
                gx, gy = place([(0.3 * w, 0.62 * h)], cx, cy, S, ang)[0]
                d.ellipse((gx - 20 * S, gy - 7 * S, gx + 20 * S, gy + 7 * S), fill=(255, 190, 200, 210))
                gx, gy = place([(-0.34 * w, -0.52 * h)], cx, cy, S, ang)[0]
                d.ellipse((gx - 9 * S, gy - 4 * S, gx + 9 * S, gy + 4 * S), fill=(255, 170, 184, 190))

            def kiss(d, cx, cy, ang=ang):
                for pts, col in ((kup, UP), (klow, LOW)):
                    q = place(pts, cx, cy, S, ang)
                    d.polygon(q, fill=col)
                    d.line(q + [q[0]], fill=DARK, width=int(4 * S), joint="curve")
                ox, oy = place([(0, 0.2 * kh)], cx, cy, S, ang)[0]
                d.ellipse((ox - 12 * S, oy - 9 * S, ox + 12 * S, oy + 9 * S), fill=LINE)
                gx, gy = place([(0.3 * kw, 0.8 * kh)], cx, cy, S, ang)[0]
                d.ellipse((gx - 11 * S, gy - 6 * S, gx + 11 * S, gy + 6 * S), fill=(255, 190, 200, 210))
                for hx, hy, hs, ha, col in ((66, -54, 15, 0.3, (236, 60, 100, 255)), (98, -88, 11, -0.2, (244, 110, 150, 255)), (84, -116, 7, 0.4, (248, 150, 180, 255))):
                    d.polygon(place(heart(hs), cx + hx * S, cy + hy * S, S, ha), fill=col)
                for a in (-2.5, -2.9, 2.5 + math.pi * 0.2):
                    d.line((cx + math.cos(a) * 62 * S, cy + 12 * S + math.sin(a) * 50 * S, cx + math.cos(a) * 80 * S, cy + 12 * S + math.sin(a) * 64 * S), fill=(236, 120, 150, 255), width=int(4 * S))

            c.each(px, py, 150, kiss if j == 2 else smile)
    return to_img(over(base, c.done()))


def moustache():
    """A gentleman's wallpaper: curled moustaches, black on mustard."""
    x, _y = grid()
    stripe = np.floor((x + 32) / 64) % 2
    paper = noise(912, 1.2, 30, 200)
    base = (np.array([216, 166, 40.0]) - stripe[..., None] * np.array([16, 14, 6.0])) * (0.95 + 0.09 * paper)[..., None]
    c = Canvas()
    S = c.ss
    INK, SHEEN = (24, 18, 16, 255), (96, 84, 70, 255)
    #          the turn of the tip, how fast, how long, how thick, how it thins
    styles = [(0.5, -5.4, 1.9, 150, 23, 0.8),   # a handlebar, curled right round
              (0.3, -1.9, 1.4, 172, 15, 0.9),   # points, waxed straight up
              (0.15, 1.0, 1.2, 118, 30, 0.55)]  # a walrus, drooping

    def half(sign, style):
        a0, turn, pw, length, r0, thin = style
        pts, px, py = [], 0.0, 0.0
        steps = int(length)
        for i in range(steps + 1):
            s = i / steps
            a = a0 + turn * s ** pw
            pts.append((sign * px, py, r0 * (1 - s) ** thin + 2.2))
            px, py = px + math.cos(a), py + math.sin(a)
        return pts

    for j in range(4):
        for i in range(4):
            px, py = i * 256 + 128 + (128 if j % 2 else 0), j * 256 + 128
            style = styles[(i + j * 2) % 3]
            halves = [half(-1, style), half(1, style)]

            def one(d, cx, cy, halves=halves):
                for pts in halves:
                    for x0, y0, rad in pts:
                        d.ellipse((cx + (x0 - rad) * S, cy + (y0 - rad) * S, cx + (x0 + rad) * S, cy + (y0 + rad) * S), fill=INK)
                for pts in halves:
                    q = [(cx + x0 * S, cy + (y0 - rad * 0.45) * S) for x0, y0, rad in pts[10:int(len(pts) * 0.6)]]
                    d.line(q, fill=SHEEN, width=int(2.5 * S), joint="curve")

            c.each(px, py, 200, one)

            def gem(d, cx, cy):
                d.polygon([(cx, cy - 15 * S), (cx + 9 * S, cy), (cx, cy + 15 * S), (cx - 9 * S, cy)], fill=INK)
                for ox in (-24, 24):
                    d.ellipse((cx + (ox - 3.5) * S, cy - 3.5 * S, cx + (ox + 3.5) * S, cy + 3.5 * S), fill=INK)

            c.each(px + 128, py, 40, gem)
    return to_img(over(base, c.done()))


def fingerprint():
    """Huge fingerprints, ink blue on cream."""
    r = np.random.default_rng(921)
    x, y = grid()
    spots = scatter(r, 3000, lambda n: r.uniform(236, 290) if n < 4 else r.uniform(104, 160), 0.84)
    warp = noise(922, 2.6, 2, 12) - 0.5
    ragged = noise(923, 2.0, 4, 40) - 0.5
    best, phase = np.full((N, N), 9.0), np.zeros((N, N))
    for i, (px, py, rad) in enumerate(spots):
        dx, dy = (x - px + N / 2) % N - N / 2, (y - py + N / 2) % N - N / 2
        a = r.uniform(0, math.pi)
        u, v = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
        d = np.hypot(u / 0.76, v) / rad
        ph = d * rad / 34 + np.arctan2(v, u) / (2 * math.pi) * (1 if i % 2 else -1) + warp * 1.5
        m = d < best
        best, phase = np.where(m, d, best), np.where(m, ph, phase)
    ridge = np.clip((np.cos(phase * 2 * math.pi) + 0.08) * 3.2, 0, 1)
    inside = np.clip((1 - best + ragged * 0.14) * 14, 0, 1)
    press = noise(924, 2.0, 3, 30)
    pores = noise(925, 1.0, 40, 120)
    ink = ridge * inside * np.clip(0.5 + press * 0.95, 0, 1) * np.clip((0.9 - pores) * 6, 0.6, 1)
    paper = noise(926, 2.0, 6, 60)
    cream = np.array([240, 230, 206.0]) * (0.95 + 0.08 * paper)[..., None]
    out = cream * (1 - ink[..., None]) + np.array([24, 46, 118.0]) * ink[..., None]
    # (the same tile, cut where the fewest ridges cross the edge)
    for axis in (0, 1):
        step = np.abs(out - np.roll(out, 1, axis)).mean(axis=(1 - axis, 2))
        out = np.roll(out, -int(np.argmin(step)), axis)
    return to_img(out)


def handprints():
    """Children's paint handprints, bright on white."""
    r = np.random.default_rng(931)
    paper = noise(932, 1.3, 20, 200)
    base = np.array([250, 248, 242.0]) * (0.96 + 0.06 * paper)[..., None]
    c = Canvas()
    S = c.ss
    cols = [(230, 50, 50), (40, 110, 220), (250, 196, 30), (60, 180, 80), (250, 130, 30), (150, 70, 200), (240, 90, 160), (30, 180, 190)]
    fingers = [(-0.62, -0.5, -0.36, 0.92), (-0.22, -0.72, -0.12, 1.22), (0.2, -0.72, 0.1, 1.16), (0.6, -0.5, 0.34, 0.9)]
    last = -1
    for (px, py, rad) in scatter(r, 4000, lambda n: r.uniform(92, 128), 0.9):
        p = rad * 0.46
        ang = r.uniform(0, 2 * math.pi)
        left = r.random() < 0.5
        k = int(r.integers(len(cols)))
        if k == last:
            k = (k + 1) % len(cols)
        last = k
        col = cols[k] + (255,)

        def one(d, cx, cy, p=p, ang=ang, left=left, col=col):
            mir = -1 if left else 1

            def cap(x0, y0, x1, y1, wd):
                (ax, ay), (bx, by) = place([(x0 * mir * p, y0 * p), (x1 * mir * p, y1 * p)], cx, cy, S, ang)
                d.line((ax, ay, bx, by), fill=col, width=int(wd * p * S))
                for ex, ey in ((ax, ay), (bx, by)):
                    rr = wd * p * S / 2
                    d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=col)

            # the palm, its heel and the ball of the thumb
            d.polygon(place([(xx * mir * p, yy * p) for xx, yy in smooth([(-0.86, -0.5), (0, -0.74), (0.84, -0.5), (0.9, 0.3), (0.62, 1.0), (0, 1.16), (-0.6, 1.02), (-0.98, 0.42)])], cx, cy, S, ang), fill=col)
            for fx, fy, fa, fl in fingers:
                ux, uy = math.sin(fa), -math.cos(fa)
                at = 0.0
                for seg, gap in ((0.44, 0.07), (0.27, 0.07), (0.29, 0)):  # (the creases of a finger)
                    cap(fx + ux * at * fl, fy + uy * at * fl, fx + ux * (at + seg - 0.06) * fl, fy + uy * (at + seg - 0.06) * fl, 0.36 - at * 0.05)
                    at += seg + gap
            cap(-0.92, 0.36, -1.36, -0.02, 0.42)
            cap(-1.5, -0.14, -1.74, -0.36, 0.38)

        c.each(px, py, rad * 1.5, one)
    top = np.asarray(c.done(), float).copy()
    patchy = noise(933, 1.0, 14, 160)
    thin = noise(934, 2.0, 3, 20)
    top[..., 3] *= np.clip((patchy - 0.3) * 5, 0.3, 1) * np.clip(0.72 + thin * 0.5, 0, 1)
    return to_img(over(base, top))


def fur():
    """Thick shaggy fur in the wrong colour, combed into swirls."""
    r = np.random.default_rng(941)
    h = noise(942, 3.2, 1, 4)
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0)
    ang = np.arctan2(gx, -gy)  # (along the hills' sides: round and round each crown)
    lum = noise(943, 2.0, 2, 24)
    c = Canvas(bg=(50, 18, 82, 255))
    S = c.ss
    stops = [(58, 20, 96), (104, 40, 160), (156, 78, 212), (216, 164, 246)]
    for layer in range(3):
        for _ in range(4600):
            px, py = r.uniform(0, N), r.uniform(0, N)
            pts, x0, y0 = [(0.0, 0.0)], px, py
            a = ang[int(py) % N, int(px) % N]
            for _i in range(8):
                a2 = ang[int(y0) % N, int(x0) % N]
                a += math.atan2(math.sin(a2 - a), math.cos(a2 - a)) * 0.7 + r.normal(0, 0.1)
                x0, y0 = x0 + math.cos(a + 0.22) * 12, y0 + math.sin(a + 0.22) * 12
                pts.append((x0 - px, y0 - py))
            t = float(np.clip(lum[int(py) % N, int(px) % N] * 0.75 + layer * 0.3 - 0.12 + r.uniform(-0.14, 0.14), 0, 0.999)) * 3
            k, f = int(t), t - int(t)
            col = tuple(int(stops[k][n] * (1 - f) + stops[k + 1][n] * f) for n in range(3)) + (255,)
            wd = int((7 - layer * 1.5) * S)

            def one(d, cx, cy, pts=pts, col=col, wd=wd):
                d.line([(cx + x * S, cy + y * S) for x, y in pts], fill=col, width=wd, joint="curve")

            c.each(px, py, 110, one)
    return to_img(to_arr(c.done()))


def brain():
    """A brain's folds, pink, as a cartoon draws them."""
    n = noise(951, 0.0, 7, 9)
    s = np.abs(n - np.median(n)) / n.std()
    hgt = np.tanh(s * 2.4)
    diff, spec = light(hgt, 0.03, shine=0.5, gloss=26)
    tone = noise(952, 3.0, 1, 3)
    col = ramp(hgt, [(0, (150, 58, 88)), (0.4, (222, 122, 144)), (1, (248, 178, 188))])
    col = col * (0.66 + 0.46 * diff)[..., None] * (0.94 + 0.12 * tone)[..., None] + spec[..., None] * 110
    furrow = np.clip((0.2 - s) * 12, 0, 1)[..., None]
    out = col * (1 - furrow) + np.array([112, 34, 62.0]) * furrow
    return to_img(out)


def plasters():
    """Sticking plasters stuck every which way, on skin of every tone."""
    r = np.random.default_rng(961)
    t = noise(962, 3.2, 1, 3)
    q = np.clip((t - 0.18) * 1.5, 0, 1)
    base = ramp(q, [(0, (252, 220, 196)), (0.3, (240, 192, 152)), (0.55, (208, 152, 110)), (0.8, (152, 100, 68)), (1, (108, 68, 46))])
    pores = noise(963, 0.8, 60, 300)
    base = base * (0.95 + 0.1 * pores)[..., None]
    c = Canvas()
    S = c.ss
    kinds = [((228, 180, 132), (244, 212, 176), (190, 140, 96))] * 4 + [((96, 170, 236), (232, 244, 252), (56, 120, 190)), ((244, 150, 184), (254, 232, 240), (206, 100, 140)),
                                                                     ((126, 204, 134), (236, 250, 236), (80, 156, 90))]

    def plaster(d, cx, cy, a, kind, L=78, W=50):
        body, pad, hole = kind
        ca, sa = math.cos(a), math.sin(a)
        for (ox, oy), col in (((5 * S, 7 * S), (40, 20, 10, 80)), ((0, 0), body + (255,))):
            ax, ay, bx, by = cx - ca * L * S + ox, cy - sa * L * S + oy, cx + ca * L * S + ox, cy + sa * L * S + oy
            d.line((ax, ay, bx, by), fill=col, width=int(W * S))
            for ex, ey in ((ax, ay), (bx, by)):
                d.ellipse((ex - W * S / 2, ey - W * S / 2, ex + W * S / 2, ey + W * S / 2), fill=col)
        d.polygon(place([(-32, -W / 2 + 3), (32, -W / 2 + 3), (32, W / 2 - 3), (-32, W / 2 - 3)], cx, cy, S, a), fill=pad + (255,))
        for side in (-1, 1):
            for i in range(3):
                for j in range(3):
                    hx, hy = place([(side * (48 + i * 13), (j - 1) * 13)], cx, cy, S, a)[0]
                    d.ellipse((hx - 2.6 * S, hy - 2.6 * S, hx + 2.6 * S, hy + 2.6 * S), fill=hole + (255,))
        # a line of light along one edge
        d.line(place([(-L + 8, -W / 2 + 5), (L - 8, -W / 2 + 5)], cx, cy, S, a), fill=(255, 255, 255, 70), width=int(3 * S))

    for (px, py, rad) in scatter(r, 3000, lambda n: 92, 0.86):
        a, kind = r.uniform(0, math.pi), kinds[int(r.integers(len(kinds)))]
        cross = r.random() < 0.22
        a2, kind2 = a + math.pi / 2 + r.uniform(-0.35, 0.35), kinds[int(r.integers(len(kinds)))]

        def one(d, cx, cy, a=a, kind=kind, cross=cross, a2=a2, kind2=kind2):
            plaster(d, cx, cy, a, kind)
            if cross:
                plaster(d, cx, cy, a2, kind2)

        c.each(px, py, 120, one)
    return to_img(over(base, wrap_blur(c.done(), 0.6)))


TILES = {"lips": lips, "moustache": moustache, "fingerprint": fingerprint, "handprints": handprints, "fur": fur, "brain": brain, "plasters": plasters}
SMALL = {"fur": 86}  # (name = the quality: saved 512 x 512, a busy one)
QUALITY = {"fingerprint": 80}  # (name = the jpg's quality, where 86 makes too big a file)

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
        print("%-11s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
