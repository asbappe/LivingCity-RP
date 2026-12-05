#!/usr/bin/env python3
"""The sky, indoors: seven more nonsense tiles for the strange dreams (the owner, 5 December: "add more
nonsense dream textures"; "you can easily make a dozen batches"). Seamless 1024 x 1024, for
materials/livingcity/dreams/, picked at random by LC.DreamNonsense (LC.DreamNonsenseArt,
sv_livingcity_strangedreams.lua). The kit is tiles.py's; the places that must not touch are tiles2.py's.

Run: python3 _dev/posters/tiles10.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, Canvas, grid, noise, over, ramp, seam, to_img, wrap_blur  # noqa: E402
from tiles2 import scatter  # noqa: E402


def stamp(c, sp, x, y):
    """A small picture of its own (at the canvas's scale) with its middle at x, y, wherever it shows."""
    S, W = c.ss, N * c.ss
    w, h = sp.size
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            x0, y0 = int(round((x + ox) * S - w / 2)), int(round((y + oy) * S - h / 2))
            a0, b0, a1, b1 = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, W)
            if a1 > a0 and b1 > b0:
                c.im.alpha_composite(sp.crop((a0 - x0, b0 - y0, a1 - x0, b1 - y0)), dest=(a0, b0))


def spark(d, cx, cy, L, col, a=255):
    """A star with four points."""
    k = L * 0.2
    d.polygon([(cx, cy - L), (cx + k, cy - k), (cx + L, cy), (cx + k, cy + k), (cx, cy + L), (cx - k, cy + k), (cx - L, cy), (cx - k, cy - k)], fill=col + (a,))


STARS = ((255, 255, 255), (255, 240, 190), (190, 220, 255))


def stars(c, r, dots, sparks, cols=STARS):
    """Small stars all over: dots, and a few with four points."""
    S = c.ss
    for _ in range(dots):
        px, py, sz, col = r.uniform(0, N), r.uniform(0, N), float(r.choice([2.0, 2.8, 4.0])), cols[int(r.integers(len(cols)))]
        c.each(px, py, 8, lambda d, cx, cy, sz=sz, col=col: d.ellipse((cx - sz * S, cy - sz * S, cx + sz * S, cy + sz * S), fill=col + (235,)))
    for _ in range(sparks):
        px, py, L, col = r.uniform(0, N), r.uniform(0, N), r.uniform(12, 24), cols[int(r.integers(len(cols)))]
        c.each(px, py, 30, lambda d, cx, cy, L=L, col=col: spark(d, cx, cy, L * S, col))


# ---- planets --------------------------------------------------------------------------------------

def ball(R, cols, levels, spots=()):
    """A planet's body: bands across it (or craters on it), lit from the upper left."""
    half = int(R + 4)
    sp = Image.new("RGBA", (half * 2, half * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    box = (half - R, half - R, half + R, half + R)
    d.rectangle((0, 0, half * 2, half * 2), fill=cols[0] + (255,))
    for k, a in enumerate(levels):  # (everything below a line across it, in the next colour)
        d.rectangle((0, half + R * math.sin(math.radians(a)), half * 2, half * 2), fill=cols[(k + 1) % len(cols)] + (255,))
    for sx, sy, sr in spots:
        d.ellipse((half + (sx - sr) * R, half + (sy - sr) * R, half + (sx + sr) * R, half + (sy + sr) * R), fill=cols[-1] + (255,))
    round_ = Image.new("L", sp.size, 0)
    ImageDraw.Draw(round_).ellipse(box, fill=255)
    sp.putalpha(round_)  # (only the ball itself: nothing of a band past its edge)
    a = np.asarray(sp, float).copy()
    yy, xx = np.mgrid[0:half * 2, 0:half * 2]
    dist = np.hypot(xx - (half - R * 0.35), yy - (half - R * 0.4)) / R
    a[..., :3] *= np.clip(1.14 - 0.34 * dist ** 2, 0.55, 1.12)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")


def planet(R, cols, levels, ring=None, tilt=0.0, spots=()):
    body = ball(R, cols, levels, spots)
    if not ring:
        return body
    half = int(R * 2.45)
    sp = Image.new("RGBA", (half * 2, half * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    w = max(3, int(R * 0.38))
    box = (half - R * 2.25, half - R * 0.62, half + R * 2.25, half + R * 0.62)
    box2 = (box[0] + w * 0.36, box[1] + w * 0.36, box[2] - w * 0.36, box[3] - w * 0.36)
    for a0, a1 in ((180, 360), (0, 180)):  # (the far half of the ring, the planet, the near half)
        d.arc(box, a0, a1, fill=ring[0] + (255,), width=w)
        d.arc(box2, a0, a1, fill=ring[1] + (255,), width=max(2, w // 3))
        if a0 == 180:
            sp.alpha_composite(body, dest=(half - body.size[0] // 2, half - body.size[1] // 2))
            d = ImageDraw.Draw(sp)
    return sp.rotate(tilt, resample=Image.BICUBIC)


def planets():
    """A child's space: ringed planets, striped planets, moons and stars on deep blue."""
    r = np.random.default_rng(1001)
    base = ramp(noise(1002, 3.0, 1, 5), [(0, (10, 14, 54)), (0.5, (18, 28, 88)), (1, (44, 30, 112))])
    c = Canvas()
    S = c.ss
    stars(c, r, 170, 30)
    gas = [[(240, 150, 60), (250, 204, 116), (204, 92, 50)], [(90, 200, 222), (166, 236, 240), (50, 150, 204)], [(240, 110, 152), (252, 184, 204), (204, 72, 124)],
           [(160, 220, 110), (224, 246, 150), (92, 172, 82)], [(180, 140, 240), (224, 204, 250), (132, 92, 204)], [(250, 220, 90), (255, 244, 170), (230, 160, 50)]]
    rings = [((250, 230, 150), (255, 250, 220)), ((250, 160, 200), (255, 220, 236)), ((150, 230, 240), (230, 250, 255))]
    spots = scatter(r, 3000, lambda n: r.uniform(118, 150) if n < 5 else r.uniform(40, 72), 1.08)[:17]
    for i, (px, py, rad) in enumerate(spots):
        cols = gas[i % len(gas)]
        if i < 5 and i % 2 == 0:  # ringed
            levels = sorted(r.uniform(-60, 60, 3))
            sp = planet(rad * 0.46 * S, cols, levels, rings[(i // 2) % 3], float(r.uniform(-28, 28)))
        elif i % 3 == 1:  # a moon with craters
            cr = [(float(r.uniform(-0.5, 0.5)), float(r.uniform(-0.5, 0.5)), float(r.uniform(0.1, 0.22))) for _ in range(5)]
            sp = planet(rad * 0.86 * S, [(214, 208, 196), (160, 154, 150)], [], spots=cr)
        else:  # striped
            levels = sorted(r.uniform(-64, 64, int(r.integers(4, 7))))
            sp = planet(rad * 0.86 * S, cols, levels)
        stamp(c, sp, px, py)
    return to_img(over(base, c.done()))


# ---- aurora ---------------------------------------------------------------------------------------

def aurora():
    """The northern lights: green and violet curtains over a black sky."""
    r = np.random.default_rng(1011)
    _, y = grid()
    base = np.array([4, 7, 18.0]) + noise(1012, 3.0, 1, 4)[..., None] * np.array([6, 10, 28.0])
    c = Canvas()
    stars(c, r, 150, 8)
    out = over(base, c.done())
    green, teal, violet, pink = np.array([50, 255, 130.0]), np.array([40, 236, 210.0]), np.array([176, 84, 255.0]), np.array([246, 90, 200.0])
    for h0, amp, reach, low, high, seed, gain in ((330, 120, 170, green, violet, 1013, 0.95), (690, 100, 150, teal, pink, 1016, 0.8), (1000, 130, 180, green, violet, 1019, 0.9)):
        h = h0 + amp * 2 * (noise(seed, 3.2, 1, 5)[0] - 0.5)  # (the curtain's hem, across the tile)
        ray = noise(seed + 1, 1.5, 5, 110)[0]
        ray = (ray - ray.min()) / (ray.max() - ray.min())
        dy = (h[None, :] - y) % N  # (how far above the hem)
        hem = dy > N - 60
        b = np.where(hem, np.exp(-(N - dy) / 9.0), 0.6 * np.exp(-dy / reach) + 0.4 * np.exp(-dy / (reach * 1.7))) * (0.3 + 0.7 * ray[None, :]) * gain
        t = np.where(hem, 0.0, np.clip(dy / (reach * 1.1), 0, 1))
        out = out + b[..., None] * (low * (1 - t)[..., None] + high * t[..., None])
    return to_img(255 * (1 - np.exp(-out / 190.0)) * 1.12)


# ---- rainbow --------------------------------------------------------------------------------------

def rainbow():
    """Fat rainbow bands that wave."""
    x, y = grid()
    w = noise(1021, 3.0, 1, 3) - 0.5
    u = (y / N * 2 + 0.085 * np.sin(x / N * 2 * np.pi * 2) + 0.03 * np.sin(x / N * 2 * np.pi * 5 + 1.3) + w * 0.22) * 7
    i = np.floor(u).astype(int)
    f = u - i
    cols = np.array([(232, 44, 48), (246, 136, 32), (252, 224, 60), (70, 190, 84), (48, 150, 230), (64, 76, 190), (150, 70, 190)], float)
    e = np.clip((f - 0.955) / 0.045, 0, 1)[..., None]
    out = cols[i % 7] * (1 - e) + cols[(i + 1) % 7] * e
    shade = 1.05 - 0.15 * f + 0.1 * np.exp(-((f - 0.2) / 0.09) ** 2)  # (each band a little round)
    return to_img(out * shade[..., None])


# ---- lightning ------------------------------------------------------------------------------------

def zig(r, length, ang):
    """A cartoon bolt: long strokes one way, short strokes back, as points from 0, 0."""
    pts, d, side = [(0.0, 0.0)], 0.0, 1 if r.random() < 0.5 else -1
    first = side
    while d < length:
        L = r.uniform(84, 124) if side == first else r.uniform(40, 60)
        a = ang + side * (r.uniform(0.28, 0.5) if side == first else r.uniform(1.0, 1.3))
        pts.append((pts[-1][0] + math.cos(a) * L, pts[-1][1] + math.sin(a) * L))
        side, d = -side, d + L * math.cos(a - ang)
    return pts


def lightning():
    """Forked lightning, white and yellow, on storm purple."""
    r = np.random.default_rng(1031)
    base = ramp(noise(1032, 2.6, 1, 12), [(0, (26, 12, 58)), (0.5, (62, 34, 112)), (1, (124, 88, 176))])
    c, glow = Canvas(), Canvas()
    S = c.ss
    for px, py, _rad in scatter(r, 2500, lambda n: 178, 1.0)[:7]:
        ang = math.pi / 2 + r.uniform(-0.3, 0.3)
        main = zig(r, r.uniform(330, 410), ang)
        mx, my = (main[0][0] + main[-1][0]) / 2, (main[0][1] + main[-1][1]) / 2
        lines = [([(x - mx, y - my) for x, y in main], 1.0)]
        for k in r.choice(np.arange(1, len(main) - 1), size=min(2, len(main) - 2), replace=False):
            br = zig(r, r.uniform(90, 150), ang + float(r.choice([-1, 1])) * r.uniform(0.6, 0.95))
            lines.append(([(main[k][0] - mx + x, main[k][1] - my + y) for x, y in br], 0.58))
        reach = max(math.hypot(x, y) for pts, _ in lines for x, y in pts) + 50

        def one(d, cx, cy, lines=lines, lay=((30, (236, 170, 20, 255)), (20, (255, 226, 60, 255)), (8, (255, 255, 238, 255)))):
            for wid, col in lay:
                for pts, wf in lines:
                    q = [(cx + x * S, cy + y * S) for x, y in pts]
                    d.line(q, fill=col, width=int(wid * wf * S), joint="curve")
                    for ex, ey in q:
                        rr = wid * wf * S / 2
                        d.ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=col)

        c.each(px, py, reach, one)
        glow.each(px, py, reach, lambda d, cx, cy, lines=lines: one(d, cx, cy, lines, ((70, (255, 240, 170, 150)),)))
    out = over(base, wrap_blur(glow.done(), 16))
    return to_img(over(out, c.done()))


# ---- sunset ---------------------------------------------------------------------------------------

def sunset():
    """A sunset in stacked bands, the low sun on the water, made to repeat."""
    r = np.random.default_rng(1041)
    x, y = grid()
    H = 600  # the horizon
    sky = np.array([(44, 20, 84), (84, 28, 112), (146, 36, 122), (212, 58, 102), (244, 108, 70), (250, 160, 60), (252, 206, 92)], float)
    sea = np.array([(150, 62, 110), (112, 42, 108), (80, 32, 100), (58, 24, 90), (44, 20, 84)], float)  # (the last is the sky's top: it repeats)
    wave = 10 * np.sin(x / N * 2 * np.pi * 3) + 5 * np.sin(x / N * 2 * np.pi * 7 + 1.0)
    ys = y + wave * np.sin(np.pi * np.clip(y / H, 0, 1))
    ks = np.clip(np.floor(ys / (H / 7.0)), 0, 6).astype(int)
    yw = (y - H) + 0.6 * wave * np.sin(np.pi * np.clip((y - H) / (N - H), 0, 1))
    kw = np.clip(np.floor(yw / ((N - H) / 5.0)), 0, 4).astype(int)
    base = np.where((y < H)[..., None], sky[ks], sea[kw])
    c = Canvas()
    S = c.ss
    # long thin clouds across the sky
    for _ in range(7):
        px, py, L, wid, col = r.uniform(0, N), r.uniform(70, H - 150), r.uniform(120, 300), r.uniform(12, 22), [(118, 30, 116), (182, 46, 112), (232, 84, 86)][int(r.integers(3))]

        def cloud(d, cx, cy, L=L, wid=wid, col=col):
            d.line((cx - L * S / 2, cy, cx + L * S / 2, cy), fill=col + (255,), width=int(wid * S))
            for ex in (cx - L * S / 2, cx + L * S / 2):
                d.ellipse((ex - wid * S / 2, cy - wid * S / 2, ex + wid * S / 2, cy + wid * S / 2), fill=col + (255,))

        c.each(px, py, L / 2 + 20, cloud)
    # the sun, half down
    R, cx, cy = 176 * S, 512 * S, H * S
    d = ImageDraw.Draw(c.im, "RGBA")
    box = (cx - R, cy - R, cx + R, cy + R)
    d.ellipse((cx - R - 10 * S, cy - R - 10 * S, cx + R + 10 * S, cy + R + 10 * S), fill=(255, 226, 130, 90))
    d.ellipse(box, fill=(255, 246, 190, 255))
    for a, col in ((-52, (255, 226, 120)), (-30, (254, 196, 84)), (-13, (250, 150, 70))):
        d.chord(box, a, 180 - a, fill=col + (255,))
    c.im.paste((0, 0, 0, 0), (0, cy, N * S, N * S))  # (nothing of it under the horizon)
    d = ImageDraw.Draw(c.im, "RGBA")
    d.line((0, cy, N * S, cy), fill=(255, 226, 150, 255), width=3 * S)
    # its light on the water, and other glints
    for k in range(11):
        yk = (H + 16 + k * 36) * S
        hw = 176 * (1 - 0.05 * k) * r.uniform(0.5, 1.0) * S
        xo = r.uniform(-20, 20) * S
        t = k / 10.0
        col = (int(255 - 12 * t), int(226 - 96 * t), int(130 - 40 * t), int(255 - 120 * t))
        wid = (15 - 0.7 * k) * S
        d.line((cx + xo - hw, yk, cx + xo + hw, yk), fill=col, width=int(wid))
        for ex in (cx + xo - hw, cx + xo + hw):
            d.ellipse((ex - wid / 2, yk - wid / 2, ex + wid / 2, yk + wid / 2), fill=col)
    for _ in range(34):
        px, py, L = r.uniform(0, N), r.uniform(H + 24, N - 20), r.uniform(26, 70)
        if abs(px - 512) < 230:
            continue
        c.each(px, py, 50, lambda dd, gx, gy, L=L: dd.line((gx - L * S / 2, gy, gx + L * S / 2, gy), fill=(250, 150, 110, 120), width=int(6 * S)))
    return to_img(over(base, c.done()))


# ---- comets ---------------------------------------------------------------------------------------

def comet(L, hr, S, cols):
    """A comet flying to the right, on a square of its own (so it turns about its middle)."""
    D = int((L + 2 * hr + 24) * S)
    sp = Image.new("RGBA", (D, D), (0, 0, 0, 0))
    d = ImageDraw.Draw(sp)
    m, hx, tx = D / 2, D / 2 + L * S / 2, D / 2 - L * S / 2 - hr * S
    for col, ln, wd in ((cols[0], 1.0, 1.0), (cols[1], 0.72, 0.74), (cols[2], 0.42, 0.46)):
        d.polygon([(hx, m - hr * S * wd), (hx + (tx - hx) * ln, m), (hx, m + hr * S * wd)], fill=col + (255,))
        d.ellipse((hx - hr * S * wd, m - hr * S * wd, hx + hr * S * wd, m + hr * S * wd), fill=col + (255,))
    d.ellipse((hx - hr * S * 0.2, m - hr * S * 0.5, hx + hr * S * 0.22, m - hr * S * 0.1), fill=(255, 255, 255, 255))
    return sp


def comets():
    """Comets with long tails, all flying the same way; one the wrong way."""
    r = np.random.default_rng(1051)
    base = ramp(noise(1052, 3.0, 1, 4), [(0, (8, 12, 42)), (1, (28, 36, 92))])
    c = Canvas()
    S = c.ss
    stars(c, r, 190, 22)
    warm, cold = [(236, 110, 40), (252, 200, 70), (255, 248, 214)], [(60, 120, 236), (120, 220, 250), (240, 255, 255)]
    spots = scatter(r, 4000, lambda n: 132, 1.0)[:11]
    wrong = len(spots) // 2
    for i, (px, py, _rad) in enumerate(spots):
        L, hr = r.uniform(190, 240), r.uniform(26, 34)
        sp = comet(L, hr, S, cold if i == wrong else warm)
        stamp(c, sp.rotate(32 + (180 if i == wrong else 0) + r.uniform(-3, 3), resample=Image.BICUBIC), px, py)
    return to_img(over(base, c.done()))


# ---- phases ---------------------------------------------------------------------------------------

def phases():
    """The moon's phases in rows, cream on navy."""
    r = np.random.default_rng(1061)
    base = np.array([18, 26, 64.0]) * (0.9 + 0.2 * noise(1062, 2.4, 1, 20))[..., None]
    c = Canvas()
    S = c.ss
    C, R = N // 4, 90 * S
    half = int(R + 6)
    box = (half - R, half - R, half + R, half + R)
    craters = [(-0.3, -0.36, 0.2), (0.34, -0.14, 0.14), (-0.1, 0.3, 0.26), (0.42, 0.42, 0.11), (-0.56, 0.12, 0.1), (0.12, -0.56, 0.09)]

    def disc(body, mark):
        sp = Image.new("RGBA", (half * 2, half * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(sp)
        d.ellipse(box, fill=body + (255,))
        for sx, sy, sr in craters:
            d.ellipse((half + (sx - sr) * R, half + (sy - sr) * R, half + (sx + sr) * R, half + (sy + sr) * R), fill=mark + (255,))
        return sp

    full, dark = disc((238, 228, 198), (208, 196, 162)), disc((40, 54, 108), (34, 46, 96))
    for j in range(4):
        for i in range(4):
            k = (j * 4 + i) % 8  # new, waxing crescent, first quarter, waxing gibbous, full, and back again
            m = Image.new("L", (half * 2, half * 2), 0)
            d = ImageDraw.Draw(m)
            w = R * 0.5
            if k == 4:
                d.ellipse(box, fill=255)
            elif k:
                d.pieslice(box, -90, 90, fill=255) if k < 4 else d.pieslice(box, 90, 270, fill=255)
                if k in (1, 3, 5, 7):
                    d.ellipse((half - w, half - R, half + w, half + R), fill=255 if k in (3, 5) else 0)
            x0, y0 = i * C + C / 4, j * C + C / 4  # (a quarter in: nothing sits on the tile's edge)
            stamp(c, Image.composite(full, dark, m), x0 + C / 2, y0 + C / 2)
            c.each(x0, y0, 30, lambda dd, gx, gy: spark(dd, gx, gy, 17 * S, (238, 228, 198)))
            for ox, oy in ((C / 2, 0), (0, C / 2)):
                c.each(x0 + ox, y0 + oy, 10, lambda dd, gx, gy: dd.ellipse((gx - 4 * S, gy - 4 * S, gx + 4 * S, gy + 4 * S), fill=(200, 210, 240, 255)))
    del r
    return to_img(over(base, c.done()))


TILES = {"planets": planets, "aurora": aurora, "rainbow": rainbow, "lightning": lightning, "sunset": sunset, "comets": comets, "phases": phases}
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
