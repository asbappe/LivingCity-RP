#!/usr/bin/env python3
"""The dreams' own tiles, drawn by code (the owner, 4 December: "can you make the rest of the remaining
art yourself?"): seamless 1024 x 1024 pictures for materials/livingcity/dreams/, from the list in
IMAGE_PROMPTS.md. Every tile repeats without a seam: the noise is periodic (made in the frequency
domain) and every shape that crosses an edge is drawn again on the other side.

Run: python3 _dev/posters/tiles.py OUTDIR [name ...]   (needs numpy and pillow; no name: all of them)
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

N = 1024
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


# ---- the kit ----------------------------------------------------------------------------------

def noise(seed, beta=2.0, lo=1, hi=None, n=N):
    """Periodic fractal noise, 0 to 1 (beta: how smooth; lo, hi: the wavelengths kept, in cycles a tile)."""
    r = np.random.default_rng(seed)
    f = np.fft.fftfreq(n) * n
    fx, fy = np.meshgrid(f, f)
    k = np.hypot(fx, fy)
    k[0, 0] = 1
    amp = 1 / k ** (beta / 2)
    amp[0, 0] = 0
    if lo:
        amp[k < lo] = 0
    if hi:
        amp[k > hi] = 0
    z = np.fft.ifft2(amp * np.exp(1j * r.uniform(0, 2 * np.pi, (n, n)))).real
    return (z - z.min()) / (z.max() - z.min())


def grid(n=N):
    y, x = np.mgrid[0:n, 0:n]
    return x.astype(float), y.astype(float)


def light(h, strength=1.0, sun=(-0.5, -0.6, 0.62), shine=0.0, gloss=40):
    """Shade a height field (it wraps): the diffuse light, and the highlights."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength * N / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength * N / 2
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx * nz, -gy * nz
    s = np.array(sun, float)
    s /= np.linalg.norm(s)
    diff = np.clip(nx * s[0] + ny * s[1] + nz * s[2], 0, 1)
    hv = s + np.array([0, 0, 1.0])
    hv /= np.linalg.norm(hv)
    spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** gloss * shine
    return diff, spec


def ramp(t, stops):
    """Colours along t (0 to 1): stops = [(t, (r, g, b)), ...]."""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        m = (t >= t0) & (t <= t1)
        u = ((t - t0) / max(t1 - t0, 1e-9))[..., None]
        out = np.where(m[..., None], np.array(c0) * (1 - u) + np.array(c1) * u, out)
    return out


def to_img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGB")


def to_arr(im):
    return np.asarray(im.convert("RGB"), float)


class Canvas:
    """A drawing that wraps: whatever crosses an edge comes back in on the other side. Drawn at twice
    the size and brought down, so edges are smooth."""

    def __init__(self, bg=(0, 0, 0, 0), ss=2):
        self.ss = ss
        self.im = Image.new("RGBA", (N * ss, N * ss), bg)

    def each(self, x, y, r, fn):
        """Call fn(draw, x, y) wherever a thing at x, y of reach r shows (up to nine places)."""
        d = ImageDraw.Draw(self.im, "RGBA")
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                cx, cy = x + ox, y + oy
                if -r <= cx <= N + r and -r <= cy <= N + r:
                    fn(d, cx * self.ss, cy * self.ss)

    def layer(self):
        return Image.new("RGBA", self.im.size, (0, 0, 0, 0))

    def done(self):
        return self.im.resize((N, N), Image.LANCZOS)


def over(base, top):
    """An RGBA picture over an RGB array."""
    t = np.asarray(top, float)
    a = t[..., 3:4] / 255
    return base * (1 - a) + t[..., :3] * a


def wrap_blur(im, radius):
    """A blur that wraps round the edges."""
    w, h = im.size
    big = Image.new(im.mode, (w * 3, h * 3))
    for i in range(3):
        for j in range(3):
            big.paste(im, (i * w, j * h))
    return big.filter(ImageFilter.GaussianBlur(radius)).crop((w, h, 2 * w, 2 * h))


# ---- batch 1: the dreams' own grounds ---------------------------------------------------------

def clocks():
    """Stop the Clocks: antique clock faces lying thick on dark wood, every one at its own time."""
    r = np.random.default_rng(11)
    x, y = grid()
    wood = noise(3, 2.2, 1, 40)
    grain = 0.5 + 0.5 * np.sin((y / N * 26 + wood * 9) * 2 * np.pi)
    base = ramp(0.25 + 0.5 * wood + 0.12 * grain, [(0, (30, 18, 10)), (1, (78, 50, 28))])
    c = Canvas()
    S = c.ss
    numerals = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    spots = []
    for _ in range(1500):  # (big ones first, then smaller ones in what room is left; they overlap a little)
        rad = r.uniform(70, 150) if len(spots) < 10 else r.uniform(30, 84)
        px, py = r.uniform(0, N), r.uniform(0, N)
        ok = True
        for (qx, qy, qr) in spots:
            dx, dy = abs(px - qx), abs(py - qy)
            dx, dy = min(dx, N - dx), min(dy, N - dy)
            if math.hypot(dx, dy) < (rad + qr) * 0.66:
                ok = False
                break
        if ok:
            spots.append((px, py, rad))
        if len(spots) >= 64:
            break
    for (px, py, rad) in spots:
        hour, minute = r.integers(0, 12), r.integers(0, 60)
        brass = [(176, 140, 60), (150, 116, 46), (190, 158, 80)][r.integers(0, 3)]
        cream = [(238, 229, 204), (229, 218, 190), (244, 238, 220)][r.integers(0, 3)]
        font = ImageFont.truetype(SERIF, max(8, int(rad * 0.2 * S)))

        def one(d, cx, cy, rad=rad, hour=hour, minute=minute, brass=brass, cream=cream, font=font):
            R = rad * S
            d.ellipse((cx - R + 5 * S, cy - R + 7 * S, cx + R + 5 * S, cy + R + 7 * S), fill=(8, 5, 3, 120))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=brass + (255,))
            d.ellipse((cx - R * 0.95, cy - R * 0.95, cx + R * 0.95, cy + R * 0.95), fill=tuple(int(v * 0.72) for v in brass) + (255,))
            d.ellipse((cx - R * 0.9, cy - R * 0.9, cx + R * 0.9, cy + R * 0.9), fill=brass + (255,))
            d.ellipse((cx - R * 0.84, cy - R * 0.84, cx + R * 0.84, cy + R * 0.84), fill=cream + (255,))
            d.ellipse((cx - R * 0.80, cy - R * 0.80, cx + R * 0.80, cy + R * 0.80), outline=(40, 34, 30, 255), width=max(1, int(R * 0.012)))
            for m in range(60):
                a = m / 60 * 2 * math.pi
                r0 = R * (0.70 if m % 5 == 0 else 0.755)
                w = max(1, int(R * (0.022 if m % 5 == 0 else 0.008)))
                d.line((cx + math.sin(a) * r0, cy - math.cos(a) * r0, cx + math.sin(a) * R * 0.79, cy - math.cos(a) * R * 0.79), fill=(40, 34, 30, 255), width=w)
            if rad > 44:
                for hnum in range(12):
                    a = hnum / 12 * 2 * math.pi
                    d.text((cx + math.sin(a) * R * 0.58, cy - math.cos(a) * R * 0.58), numerals[hnum], font=font, fill=(34, 28, 26, 255), anchor="mm")
            ah = (hour + minute / 60) / 12 * 2 * math.pi
            am = minute / 60 * 2 * math.pi
            d.line((cx - math.sin(ah) * R * 0.08, cy + math.cos(ah) * R * 0.08, cx + math.sin(ah) * R * 0.42, cy - math.cos(ah) * R * 0.42), fill=(22, 18, 18, 255), width=max(2, int(R * 0.05)))
            d.line((cx - math.sin(am) * R * 0.1, cy + math.cos(am) * R * 0.1, cx + math.sin(am) * R * 0.68, cy - math.cos(am) * R * 0.68), fill=(22, 18, 18, 255), width=max(2, int(R * 0.03)))
            d.ellipse((cx - R * 0.05, cy - R * 0.05, cx + R * 0.05, cy + R * 0.05), fill=brass + (255,))

        c.each(px, py, rad + 12, one)
    out = over(base, c.done())
    age = noise(5, 2.4, 1, 60)
    out *= (0.86 + 0.2 * age)[..., None]  # (a little yellowing and dirt over everything)
    out += (noise(6, 0.6, 60) - 0.5)[..., None] * 14
    return to_img(out)


def canvas():
    """The Main Event: a worn boxing ring canvas, scuffed and stained, a faint ring printed on it."""
    x, y = grid()
    weave = 0.5 + 0.25 * np.sin(x * 2 * np.pi * 256 / N) + 0.25 * np.sin(y * 2 * np.pi * 256 / N)
    dirt = noise(21, 2.6, 1, 30)
    fine = noise(22, 1.0, 40)
    base = np.array([226, 218, 198.0]) * (0.80 + 0.10 * weave + 0.16 * dirt + 0.06 * fine)[..., None]
    # the printed ring, worn half away
    d = np.hypot(x - N / 2, y - N / 2)
    ring = np.clip(1 - np.abs(d - 300) / 9, 0, 1) + 0.6 * np.clip(1 - np.abs(d - 262) / 3, 0, 1)
    ring *= np.clip((noise(23, 2.0, 2, 80) - 0.35) * 3, 0, 1) * 0.5
    base = base * (1 - ring[..., None]) + np.array([58, 70, 110.0]) * ring[..., None]
    # old blood, washed and washed again: brown blots with darker rims
    blot = noise(24, 3.0, 2, 24)
    m = np.clip((blot - 0.70) * 9, 0, 1)
    rim = np.clip(1 - np.abs(blot - 0.70) * 40, 0, 1) * 0.5
    stain = np.clip(m * 0.42 + rim * 0.3, 0, 1) * (0.6 + 0.4 * noise(25, 1.5, 8))
    base = base * (1 - stain[..., None]) + np.array([112, 52, 40.0]) * stain[..., None]
    # scuffs from boots: short dark smears, every way
    c = Canvas()
    S = c.ss
    r = np.random.default_rng(26)
    for _ in range(80):
        px, py, a, ln = r.uniform(0, N), r.uniform(0, N), r.uniform(0, math.pi), r.uniform(14, 60)
        w, al = r.uniform(3, 9), int(r.uniform(14, 40))
        c.each(px, py, ln, lambda d, cx, cy, a=a, ln=ln, w=w, al=al: d.line(
            (cx - math.cos(a) * ln * S / 2, cy - math.sin(a) * ln * S / 2, cx + math.cos(a) * ln * S / 2, cy + math.sin(a) * ln * S / 2), fill=(50, 44, 40, al), width=int(w * S)))
    base = over(base, wrap_blur(c.done(), 3.2))
    return to_img(base)


def molasses():
    """Running in Molasses: thick dark treacle, glossy, with slow ripples."""
    h = noise(31, 3.4, 1, 9)
    warp = noise(32, 3.0, 1, 6)
    rip = 0.5 + 0.5 * np.sin((h * 7 + warp * 2) * 2 * np.pi)
    height = h * 0.75 + rip * 0.045 + noise(33, 2.6, 6, 40) * 0.02
    diff, spec = light(height, 5.0, shine=1.0, gloss=26)
    _, glint = light(height, 9.0, sun=(0.5, -0.3, 0.8), shine=0.6, gloss=90)
    thin = np.clip(rip * 0.6 + h * 0.6 - 0.2, 0, 1)
    col = ramp(0.15 + 0.55 * diff * thin + 0.25 * diff, [(0, (14, 6, 3)), (0.45, (52, 24, 8)), (0.8, (120, 62, 16)), (1, (176, 104, 30))])
    col += (spec[..., None] * np.array([255, 226, 170.0])) + (glint[..., None] * np.array([255, 245, 220.0]))
    return to_img(col)


def exampaper():
    """The Exam: blank lined exam paper, faint blue lines, a red margin."""
    x, y = grid()
    fibre = noise(41, 1.4, 6)
    blot = noise(42, 2.6, 1, 20)
    base = np.array([243, 239, 224.0]) * (0.93 + 0.05 * fibre + 0.04 * blot)[..., None]
    line = np.clip(1 - np.abs((y % 32) - 22) / 1.3, 0, 1) * (0.55 + 0.25 * noise(43, 1.0, 30))
    base = base * (1 - line[..., None] * 0.7) + np.array([118, 150, 200.0]) * (line[..., None] * 0.7)
    for mx in (126, 132):
        mar = np.clip(1 - np.abs(x - mx) / 1.2, 0, 1) * 0.65
        base = base * (1 - mar[..., None]) + np.array([200, 80, 80.0]) * mar[..., None]
    return to_img(base)


# ---- the nonsense pool: what a strange dream may put on anything ------------------------------

def leopard():
    """Leopard print: broken dark rings on gold fur."""
    r = np.random.default_rng(51)
    fur = noise(52, 1.6, 20)
    patch = noise(53, 2.6, 1, 10)
    base = ramp(0.2 + 0.6 * patch + 0.2 * fur, [(0, (176, 118, 44)), (0.6, (214, 160, 76)), (1, (236, 198, 120))])
    c = Canvas()
    S = c.ss
    spots = []
    for _ in range(4000):
        px, py, rad = r.uniform(0, N), r.uniform(0, N), r.uniform(22, 44)
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > (rad + qr) * 1.12 for qx, qy, qr in spots):
            spots.append((px, py, rad))
    for (px, py, rad) in spots:
        arcs = [(r.uniform(0, 360), r.uniform(50, 130)) for _ in range(int(r.integers(2, 5)))]
        sq, wd = r.uniform(0.7, 1.0), r.uniform(0.3, 0.46)

        def one(d, cx, cy, rad=rad, arcs=arcs, sq=sq, wd=wd):
            R = rad * S
            d.ellipse((cx - R * 0.7, cy - R * 0.7 * sq, cx + R * 0.7, cy + R * 0.7 * sq), fill=(150, 92, 30, 255))
            for a0, ext in arcs:
                d.arc((cx - R, cy - R * sq, cx + R, cy + R * sq), a0, a0 + ext, fill=(28, 18, 10, 255), width=int(R * wd))

        c.each(px, py, rad + 4, one)
    out = over(base, wrap_blur(c.done(), 1.4))
    out *= (0.9 + 0.2 * fur)[..., None]
    return to_img(out)


def static():
    """Television static: snow, in bands."""
    r = np.random.default_rng(61)
    snow = np.kron(r.random((N // 2, N // 2)), np.ones((2, 2)))
    x, y = grid()
    band = 0.5 + 0.5 * np.sin(y * 2 * np.pi * 3 / N + noise(62, 3.0, 1, 4) * 6)
    line = 0.9 + 0.1 * np.sin(y * 2 * np.pi * 256 / N)
    v = np.clip((snow * 0.85 + 0.15 * band) * line, 0, 1) ** 1.2 * 255
    tint = np.dstack([v * 0.97, v, v * 1.04])
    return to_img(tint)


def tartan():
    """Red tartan: the sett twice across, woven two over, two under."""
    sett = [(96, (176, 28, 34)), (16, (16, 34, 78)), (16, (176, 28, 34)), (40, (16, 34, 78)), (8, (236, 208, 80)),
            (48, (18, 70, 44)), (8, (240, 236, 224)), (48, (18, 70, 44)), (8, (236, 208, 80)), (40, (16, 34, 78)),
            (16, (176, 28, 34)), (16, (16, 34, 78)), (152, (176, 28, 34))]  # (512 in all)
    line = np.zeros((512, 3))
    p = 0
    for w, col in sett:
        line[p:p + w] = col
        p += w
    line = np.tile(line, (2, 1))
    x, y = grid()
    xi, yi = x.astype(int), y.astype(int)
    warp, weft = line[xi], line[yi]
    over_ = (((xi // 2) + (yi // 2)) % 4) < 2
    out = np.where(over_[..., None], warp, weft)
    out *= (0.88 + 0.12 * np.where(over_, 0.5 + 0.5 * np.sin(x * np.pi), 0.5 + 0.5 * np.sin(y * np.pi)))[..., None]
    out *= (0.9 + 0.18 * noise(71, 1.2, 30))[..., None]
    return to_img(out)


def piano():
    """Piano keys: two keyboards, one above the other."""
    c = Canvas((20, 16, 14, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    kw = N / 14
    for row in range(2):
        y0 = row * 512
        for k in range(14):
            d.rectangle((k * kw * S + S * 1.5, (y0 + 6) * S, (k + 1) * kw * S - S * 1.5, (y0 + 506) * S), fill=(240, 236, 224, 255))
            d.rectangle((k * kw * S + S * 1.5, (y0 + 470) * S, (k + 1) * kw * S - S * 1.5, (y0 + 506) * S), fill=(206, 200, 186, 255))
        for k in range(14):
            if k % 7 in (0, 1, 3, 4, 5):  # (a black key after C, D, F, G and A)
                bx = (k + 1) * kw
                for ox in (-N, 0, N):
                    d.rectangle(((bx - kw * 0.3 + ox) * S, (y0 + 6) * S, (bx + kw * 0.3 + ox) * S, (y0 + 320) * S), fill=(18, 16, 16, 255))
                    d.rectangle(((bx - kw * 0.2 + ox) * S, (y0 + 12) * S, (bx + kw * 0.2 + ox) * S, (y0 + 296) * S), fill=(46, 44, 46, 255))
    out = to_arr(c.done())
    out *= (0.93 + 0.1 * noise(81, 2.4, 1, 30))[..., None]
    return to_img(out)


def bluegrass():
    """Grass, but bright blue."""
    r = np.random.default_rng(91)
    soil = noise(92, 2.4, 1, 30)
    base = ramp(soil, [(0, (6, 22, 70)), (1, (14, 52, 128))])
    c = Canvas()
    S = c.ss
    for _ in range(15000):
        px, py = r.uniform(0, N), r.uniform(0, N)
        ln, lean, w = r.uniform(18, 46), r.uniform(-0.6, 0.6), r.uniform(1.6, 3.4)
        t = r.random()
        col = (int(20 + 60 * t), int(90 + 110 * t), int(190 + 65 * t), 255)

        def one(d, cx, cy, ln=ln, lean=lean, w=w, col=col):
            mx, my = cx + lean * ln * S * 0.4, cy - ln * S * 0.55
            tx, ty = cx + lean * ln * S, cy - ln * S
            d.line((cx, cy, mx, my, tx, ty), fill=col, width=int(w * S), joint="curve")

        c.each(px, py, 50, one)
    return to_img(over(base, c.done()))


def blob(d, cx, cy, a, b, ang, fill, bend=0.0):
    """An oval (bend: a kidney), turned."""
    pts = []
    ca, sa = math.cos(ang), math.sin(ang)
    for i in range(28):
        t = i / 28 * 2 * math.pi
        px, py = a * math.cos(t), b * math.sin(t) + bend * b * math.cos(t) ** 2
        pts.append((cx + px * ca - py * sa, cy + px * sa + py * ca))
    d.polygon(pts, fill=fill)


def beans():
    """Baked beans, in their sauce."""
    r = np.random.default_rng(101)
    sauce = noise(102, 2.6, 1, 24)
    diff, spec = light(sauce, 2.0, shine=0.5, gloss=30)
    base = ramp(0.3 + 0.6 * diff, [(0, (150, 44, 12)), (1, (214, 86, 26))]) + spec[..., None] * 160
    c = Canvas()
    S = c.ss
    for _ in range(1500):
        px, py, ang = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 2 * math.pi)
        a, b, t = r.uniform(19, 25), r.uniform(11, 14), r.uniform(0, 1)
        col = (int(226 + 20 * t), int(128 + 34 * t), int(58 + 26 * t))

        def one(d, cx, cy, ang=ang, a=a, b=b, col=col):
            blob(d, cx + 3 * S, cy + 4 * S, a * S, b * S, ang, (96, 26, 8, 150), 0.35)
            blob(d, cx, cy, a * S, b * S, ang, col + (255,), 0.35)
            blob(d, cx - math.sin(ang) * b * S * 0.2, cy + math.cos(ang) * b * S * 0.2, a * S * 0.82, b * S * 0.6, ang, tuple(int(v * 0.9) for v in col) + (255,), 0.35)
            blob(d, cx - a * S * 0.25, cy - b * S * 0.45, a * S * 0.3, b * S * 0.16, -0.5, (255, 232, 190, 200))

        c.each(px, py, 34, one)
    return to_img(over(base, c.done()))


def breadwall():
    """A brick wall, the bricks loaves of bread, butter for mortar."""
    c = Canvas((238, 214, 130, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    r = np.random.default_rng(111)
    for row in range(8):
        for k in range(-1, 5):
            x0, y0 = k * 256 + (128 if row % 2 else 0) + 7, row * 128 + 7
            crust = [(150, 86, 34), (166, 100, 42), (136, 76, 30)][r.integers(0, 3)]
            box = (x0 * S, y0 * S, (x0 + 242) * S, (y0 + 114) * S)
            d.rounded_rectangle(box, radius=34 * S, fill=crust + (255,))
            d.rounded_rectangle((box[0] + 9 * S, box[1] + 12 * S, box[2] - 9 * S, box[3] - 7 * S), radius=27 * S, fill=(226, 190, 128, 255))
            d.rounded_rectangle((box[0] + 16 * S, box[1] + 20 * S, box[2] - 16 * S, box[3] - 13 * S), radius=22 * S, fill=(240, 216, 164, 255))
    out = to_arr(wrap_blur(c.done().convert("RGB"), 1.2))
    crumb = noise(112, 1.2, 30)
    pores = np.clip((noise(113, 1.6, 24, 140) - 0.62) * 8, 0, 1)
    pale = (out[..., 2] > 120)[..., None]  # (the crumb, not the crust or the butter)
    out = np.where(pale, out * (0.9 + 0.14 * crumb[..., None]) * (1 - 0.3 * pores[..., None]), out * (0.84 + 0.3 * crumb[..., None]))
    return to_img(out)


def fishsky():
    """A sky full of fish."""
    r = np.random.default_rng(121)
    cloud = np.clip((noise(122, 3.0, 1, 12) - 0.5) * 3.2, 0, 1)
    base = ramp(cloud, [(0, (96, 168, 232)), (1, (246, 250, 255))])
    c = Canvas()
    S = c.ss
    spots = []
    for _ in range(3000):
        px, py, ln = r.uniform(0, N), r.uniform(0, N), r.uniform(46, 104)
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > (ln + ql) * 0.62 for qx, qy, ql in spots):
            spots.append((px, py, ln))
        if len(spots) >= 46:
            break
    cols = [((236, 120, 40), (255, 190, 110)), ((180, 190, 204), (236, 240, 244)), ((214, 60, 60), (255, 150, 130)), ((60, 120, 96), (150, 210, 170)), ((240, 190, 50), (255, 236, 150))]
    for (px, py, ln) in spots:
        ang = r.uniform(-0.35, 0.35) + (math.pi if r.random() < 0.5 else 0)
        dark, pale = cols[r.integers(0, len(cols))]

        def one(d, cx, cy, ln=ln, ang=ang, dark=dark, pale=pale):
            L = ln * S
            ca, sa = math.cos(ang), math.sin(ang)
            P = lambda u, v: (cx + u * L * ca - v * L * sa, cy + u * L * sa + v * L * ca)
            d.polygon([P(-0.42, 0), P(-0.82, -0.3), P(-0.7, 0), P(-0.82, 0.3)], fill=dark + (255,))
            d.polygon([P(-0.05, -0.2), P(0.1, -0.42), P(0.28, -0.2)], fill=dark + (255,))
            blob(d, cx, cy, L * 0.5, L * 0.24, ang, dark + (255,))
            blob(d, *P(0.02, 0.07), L * 0.42, L * 0.14, ang, pale + (255,))
            ex, ey = P(0.32, -0.07)
            d.ellipse((ex - L * 0.05, ey - L * 0.05, ex + L * 0.05, ey + L * 0.05), fill=(255, 255, 255, 255))
            d.ellipse((ex - L * 0.025, ey - L * 0.025, ex + L * 0.025, ey + L * 0.025), fill=(10, 10, 10, 255))

        c.each(px, py, ln, one)
    return to_img(over(base, c.done()))


def meat():
    """Raw meat, marbled with fat."""
    warp = noise(131, 3.0, 1, 8)
    n1 = noise(132, 2.2, 2, 60)
    x, y = grid()
    vein = 1 - np.abs(2 * ((n1 + warp * 1.5 + 0.12 * np.sin((x + y) * 2 * np.pi * 3 / N)) % 1) - 1)
    fat = np.clip((vein - 0.80) * 9, 0, 1) * np.clip(noise(133, 2.0, 2, 30) * 2 - 0.4, 0, 1)
    fat = np.maximum(fat, np.clip((noise(134, 2.8, 2, 16) - 0.74) * 10, 0, 1))
    flesh = ramp(noise(135, 2.4, 1, 40), [(0, (118, 14, 22)), (0.6, (176, 30, 36)), (1, (208, 62, 60))])
    grainy = 0.92 + 0.14 * noise(136, 1.2, 40)
    out = flesh * grainy[..., None] * (1 - fat[..., None]) + np.array([246, 226, 206.0]) * fat[..., None]
    _, spec = light(n1 * 0.3 + fat * 0.02, 2.0, shine=0.35, gloss=24)
    return to_img(out + spec[..., None] * 200)


def teeth():
    """Rows of teeth: two shut mouths, one above the other."""
    c = Canvas((206, 96, 110, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    r = np.random.default_rng(141)
    for row in range(2):
        mid = row * 512 + 256
        d.rectangle((0, (mid - 12) * S, N * S, (mid + 12) * S), fill=(72, 14, 24, 255))  # (the dark between them)
        for k in range(8):
            for up in (True, False):
                w, h = 114 + r.uniform(-5, 5), 168 + r.uniform(-14, 14)
                ivory = (int(244 - r.uniform(0, 12)), int(238 - r.uniform(0, 16)), int(216 - r.uniform(0, 24)))
                xa = (k * 128 + (128 - w) / 2) * S
                box = (xa, (mid - 5 - h) * S, xa + w * S, (mid - 5) * S) if up else (xa, (mid + 5) * S, xa + w * S, (mid + 5 + h) * S)
                d.rounded_rectangle(box, radius=38 * S, fill=tuple(int(v * 0.84) for v in ivory) + (255,))
                d.rounded_rectangle((box[0] + 8 * S, box[1] + 8 * S, box[2] - 14 * S, box[3] - 14 * S), radius=30 * S, fill=ivory + (255,))
                d.rounded_rectangle((box[0] + 22 * S, box[1] + 30 * S, box[0] + 38 * S, box[3] - 50 * S), radius=8 * S, fill=(255, 255, 250, 150))
    out = to_arr(wrap_blur(c.done().convert("RGB"), 0.8))
    out *= (0.92 + 0.12 * noise(142, 2.4, 1, 30))[..., None]
    return to_img(out)


def googly():
    """Googly eyes, on felt."""
    r = np.random.default_rng(151)
    felt = noise(152, 1.0, 30)
    base = np.array([108, 54, 150.0]) * (0.82 + 0.3 * felt)[..., None]
    c = Canvas()
    S = c.ss
    spots = []
    for _ in range(6000):
        px, py = r.uniform(0, N), r.uniform(0, N)
        rad = r.uniform(52, 92) if len(spots) < 14 else r.uniform(20, 48)
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > rad + qr + 5 for qx, qy, qr in spots):
            spots.append((px, py, rad))
    for (px, py, rad) in spots:
        a, off = r.uniform(0, 2 * math.pi), r.uniform(0.15, 0.42)

        def one(d, cx, cy, rad=rad, a=a, off=off):
            R = rad * S
            d.ellipse((cx - R + 4 * S, cy - R + 6 * S, cx + R + 4 * S, cy + R + 6 * S), fill=(30, 10, 50, 130))
            d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(24, 24, 28, 255))
            d.ellipse((cx - R * 0.93, cy - R * 0.93, cx + R * 0.93, cy + R * 0.93), fill=(250, 250, 250, 255))
            qx, qy, pr = cx + math.cos(a) * R * off, cy + math.sin(a) * R * off, R * 0.5
            d.ellipse((qx - pr, qy - pr, qx + pr, qy + pr), fill=(12, 12, 14, 255))
            d.ellipse((cx - R * 0.6, cy - R * 0.72, cx - R * 0.18, cy - R * 0.44), fill=(255, 255, 255, 190))

        c.each(px, py, rad + 8, one)
    return to_img(over(base, c.done()))


def melonrind():
    """Watermelon rind: dark jagged stripes on green."""
    x, y = grid()
    jag = noise(161, 1.8, 6, 80) - 0.5
    wob = noise(162, 3.0, 1, 5) - 0.5
    stripe = np.sin(x * 2 * np.pi * 7 / N + jag * 5.5 + wob * 3.0 + np.sin(y * 2 * np.pi * 9 / N) * 0.6)
    dark = np.clip(stripe * 3 + 0.4, 0, 1)
    mott = noise(163, 2.0, 4, 90)
    lightg = ramp(mott, [(0, (96, 160, 70)), (1, (150, 200, 104))])
    darkg = ramp(mott, [(0, (12, 58, 24)), (1, (34, 96, 40))])
    out = lightg * (1 - dark[..., None]) + darkg * dark[..., None]
    diff, spec = light(noise(164, 3.2, 1, 6), 0.6, shine=0.25, gloss=20)
    return to_img(out * (0.8 + 0.3 * diff[..., None]) + spec[..., None] * 160)


def bubblefilm():
    """Soap film: thin rainbows, swirling."""
    t = noise(171, 3.2, 1, 7) * 3.4 + noise(172, 2.6, 2, 20) * 0.5
    ph = t * 2 * np.pi
    out = np.dstack([0.5 + 0.5 * np.cos(ph), 0.5 + 0.5 * np.cos(ph + 2.1), 0.5 + 0.5 * np.cos(ph + 4.2)])
    out = 60 + out * 180
    _, spec = light(noise(173, 3.0, 1, 8), 1.2, shine=0.5, gloss=30)
    return to_img(out * 0.92 + spec[..., None] * 200)


def roses():
    """Roses for Her: a wall of red roses, leaf showing between."""
    r = np.random.default_rng(181)
    leaf = noise(182, 2.0, 4, 60)
    base = ramp(leaf, [(0, (10, 40, 18)), (1, (34, 86, 40))])
    c = Canvas()
    S = c.ss
    spots = []
    for _ in range(9000):
        px, py, rad = r.uniform(0, N), r.uniform(0, N), r.uniform(44, 78)
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > (rad + qr) * 0.74 for qx, qy, qr in spots):
            spots.append((px, py, rad))
    for (px, py, rad) in spots:
        turn = r.uniform(0, 2 * math.pi)
        hue = r.uniform(0, 1)

        def one(d, cx, cy, rad=rad, turn=turn, hue=hue):
            R = rad * S
            d.ellipse((cx - R + 3 * S, cy - R + 5 * S, cx + R + 3 * S, cy + R + 5 * S), fill=(6, 18, 8, 140))
            rings = 6
            for k in range(rings):  # (petals, ring inside ring, each ring turned a little and a shade lighter)
                f = 1 - k / rings
                n = 5 if k < 4 else 3
                col = (int(120 + 22 * k + 30 * hue), int(8 + 5 * k), int(18 + 5 * k), 255)
                dark = (int(86 + 14 * k), 4, 12, 255)
                for i in range(n):
                    a = turn + k * 0.7 + i / n * 2 * math.pi
                    qx, qy = cx + math.cos(a) * R * f * 0.42, cy + math.sin(a) * R * f * 0.42
                    blob(d, qx, qy, R * f * 0.60, R * f * 0.52, a, dark)
                    blob(d, qx, qy, R * f * 0.54, R * f * 0.45, a, col)
            d.ellipse((cx - R * 0.1, cy - R * 0.1, cx + R * 0.1, cy + R * 0.1), fill=(70, 2, 10, 255))

        c.each(px, py, rad + 8, one)
    out = over(base, wrap_blur(c.done(), 0.8))
    out *= (0.86 + 0.24 * noise(183, 2.2, 2, 40))[..., None]
    return to_img(out)


def masscards():
    """The Mass Games: a stadium crowd holding up coloured cards, the cards a picture of the city's mark."""
    r = np.random.default_rng(191)
    G_ = 32
    pic = Image.new("RGB", (G_ * 8, G_ * 8), (28, 43, 64))
    d = ImageDraw.Draw(pic)
    cx = cy = G_ * 4
    for i in range(24):  # (a sun of rust and cream rays, the navy round it)
        a0, a1 = i / 24 * 2 * math.pi, (i + 1) / 24 * 2 * math.pi
        d.polygon([(cx, cy), (cx + math.cos(a0) * 112, cy + math.sin(a0) * 112), (cx + math.cos(a1) * 112, cy + math.sin(a1) * 112)], fill=(184, 67, 44) if i % 2 else (233, 223, 198))
    d.ellipse((cx - 58, cy - 58, cx + 58, cy + 58), fill=(28, 43, 64))
    k = 2.0  # (the shield, as on the posters' foot)
    for poly in ([(0, 10), (17, 2), (17, 44), (0, 30)], [(23, 2), (40, 10), (40, 18), (23, 18)], [(23, 24), (40, 24), (40, 30), (23, 44)]):
        d.polygon([(cx - 20 * k + x * k, cy - 23 * k + y * k) for x, y in poly], fill=(233, 223, 198))
    small = np.asarray(pic.resize((G_, G_), Image.BOX), float)
    c = Canvas((18, 16, 20, 255))
    S = c.ss
    dd = ImageDraw.Draw(c.im, "RGBA")
    cell = N / G_
    for j in range(G_):
        for i in range(G_):
            col = small[j, i] * r.uniform(0.86, 1.08)
            x0, y0 = i * cell, j * cell
            skin = [(206, 170, 140), (160, 120, 92), (232, 200, 170), (120, 86, 64)][r.integers(0, 4)]
            hx = x0 + cell / 2 + r.uniform(-2, 2)
            dd.ellipse(((hx - 6) * S, (y0 + 1) * S, (hx + 6) * S, (y0 + 13) * S), fill=skin + (255,))
            tilt = r.uniform(-1.5, 1.5)
            dd.polygon([((x0 + 2) * S, (y0 + 9 + tilt) * S), ((x0 + cell - 2) * S, (y0 + 9 - tilt) * S), ((x0 + cell - 2) * S, (y0 + cell - 2 - tilt) * S), ((x0 + 2) * S, (y0 + cell - 2 + tilt) * S)],
                       fill=tuple(int(min(255, v)) for v in col) + (255,))
    return to_img(to_arr(c.done()))


TILES = {"bubblefilm": bubblefilm, "roses": roses, "masscards": masscards, "clocks": clocks, "canvas": canvas, "molasses": molasses, "exampaper": exampaper,
         "leopard": leopard, "static": static, "tartan": tartan, "piano": piano, "bluegrass": bluegrass,
         "beans": beans, "breadwall": breadwall, "fishsky": fishsky, "meat": meat, "teeth": teeth, "googly": googly,
         "melonrind": melonrind}


SMALL = {"static": 72}


def seam(im):
    """How well it repeats: the step across each edge, beside the usual step between neighbours."""
    a = np.asarray(im.convert("L"), float)
    usual = float(np.mean(np.abs(np.diff(a, axis=1))))
    return float(np.mean(np.abs(a[:, 0] - a[:, -1]))), float(np.mean(np.abs(a[0] - a[-1]))), usual


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for name in (sys.argv[2:] or list(TILES)):
        im = TILES[name]()
        path = os.path.join(out, name + ".jpg")
        if name in SMALL:  # (snow is all detail: half the size, a quarter the file)
            im = im.resize((512, 512), Image.LANCZOS)
        im.save(path, quality=SMALL.get(name, 86), optimize=True)
        lr, tb, usual = seam(im)
        print("%-10s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
