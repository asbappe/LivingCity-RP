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


TILES = {"clocks": clocks, "canvas": canvas, "molasses": molasses, "exampaper": exampaper}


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
        im.save(path, quality=86, optimize=True)
        lr, tb, usual = seam(im)
        print("%-10s %4d KB   seam %.1f / %.1f (usual step %.1f)" % (name, os.path.getsize(path) // 1024, lr, tb, usual))
