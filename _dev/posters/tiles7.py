#!/usr/bin/env python3
"""More nonsense for the strange dreams, an office gone wrong (the owner, 5 December: "add more nonsense
dream textures ... you can easily make a dozen batches"): seamless 1024 x 1024 tiles for
materials/livingcity/dreams/, picked at random by LC.DreamNonsense (LC.DreamNonsenseArt,
sv_livingcity_strangedreams.lua). The kit is tiles.py's.

Run: python3 _dev/posters/tiles7.py OUTDIR [name ...]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tiles import N, SANS, SERIF, Canvas, noise, over, seam, to_arr, to_img, wrap_blur  # noqa: E402

MONO = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"


def scatter(r, tries, radius, gap=1.0):
    """Places for things that must not touch, on a tile that wraps: [(x, y, r)]."""
    spots = []
    for _ in range(tries):
        px, py, rad = r.uniform(0, N), r.uniform(0, N), radius(len(spots))
        if all(math.hypot(min(abs(px - qx), N - abs(px - qx)), min(abs(py - qy), N - abs(py - qy))) > (rad + qr) * gap for qx, qy, qr in spots):
            spots.append((px, py, rad))
    return spots


def glyph(txt, font, col, rot=0, flip=False):
    """A letter as a small picture of its own, to turn or mirror."""
    l, t, rr, b = font.getbbox(txt)
    im = Image.new("RGBA", (rr - l + 8, b - t + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((4 - l, 4 - t), txt, font=font, fill=col)
    if flip:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    return im


def stick(c, g, x, y):
    """Paste a small picture centred at x, y (in tile units), coming back in on the other side."""
    S, W = c.ss, N * c.ss
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            px, py = math.floor((x + ox) * S - g.width / 2), math.floor((y + oy) * S - g.height / 2)
            x0, y0, x1, y1 = max(px, 0), max(py, 0), min(px + g.width, W), min(py + g.height, W)
            if x1 > x0 and y1 > y0:
                c.im.alpha_composite(g.crop((x0 - px, y0 - py, x1 - px, y1 - py)), (x0, y0))


def rules(d, S, step, w, col):
    """Ruled lines both ways, every step (the one on the edge is half on each side)."""
    for k in range(0, N + 1, step):
        d.rectangle((k * S - w // 2, 0, k * S + (w + 1) // 2 - 1, N * S), fill=col)
        d.rectangle((0, k * S - w // 2, N * S, k * S + (w + 1) // 2 - 1), fill=col)


def wob(r, pts, jit=1.6, step=14):
    """A hand's line through the points: never quite straight."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, y1 - y0) / step))
        for i in range(n):
            t = i / n
            out.append((x0 + (x1 - x0) * t + r.normal(0, jit), y0 + (y1 - y0) * t + r.normal(0, jit)))
    out.append(pts[-1])
    return out


def ring(r, cx, cy, rad, jit=1.2, turns=1.05):
    n = max(14, int(rad * 0.6))
    a0 = r.uniform(0, 2 * math.pi)
    return [(cx + math.cos(a0 + i / n * turns * 2 * math.pi) * rad + r.normal(0, jit), cy + math.sin(a0 + i / n * turns * 2 * math.pi) * rad + r.normal(0, jit)) for i in range(n + 1)]


# made-up letters: a few strokes each, in a box
STROKES = ["l", "r", "t", "m", "b", "/", "\\", "o", "c", "."]


def alien(r, n):
    """n letters of an alphabet nobody reads: for each, its strokes."""
    out = []
    for _ in range(n):
        k = int(r.integers(2, 5))
        out.append([STROKES[i] for i in r.choice(len(STROKES), k, replace=False)])
    return out


def alien_draw(d, letters, x, y, w, h, gap, th, col):
    for i, strokes in enumerate(letters):
        x0, x1, y0, y1 = x + i * (w + gap), x + i * (w + gap) + w, y, y + h
        for s in strokes:
            if s == "l":
                d.rectangle((x0, y0, x0 + th, y1), fill=col)
            elif s == "r":
                d.rectangle((x1 - th, y0, x1, y1), fill=col)
            elif s == "t":
                d.rectangle((x0, y0, x1, y0 + th), fill=col)
            elif s == "m":
                d.rectangle((x0, (y0 + y1 - th) / 2, x1, (y0 + y1 + th) / 2), fill=col)
            elif s == "b":
                d.rectangle((x0, y1 - th, x1, y1), fill=col)
            elif s == "/":
                d.line((x0 + th / 2, y1, x1 - th / 2, y0), fill=col, width=int(th))
            elif s == "\\":
                d.line((x0 + th / 2, y0, x1 - th / 2, y1), fill=col, width=int(th))
            elif s == "o":
                d.ellipse((x0, y0, x1, y0 + (x1 - x0)), outline=col, width=int(th))
            elif s == "c":
                d.arc((x0, y1 - (x1 - x0), x1, y1), 30, 330, fill=col, width=int(th))
            elif s == ".":
                d.ellipse(((x0 + x1) / 2 - th, (y0 + y1) / 2 - th, (x0 + x1) / 2 + th, (y0 + y1) / 2 + th), fill=col)


# ---- batch 7: an office gone wrong ----------------------------------------------------------------

def graphpaper():
    """Blue squared paper, doodled on in pencil through a long meeting."""
    r = np.random.default_rng(701)
    paper = noise(702, 1.6, 2, 50)
    base = np.array([238, 243, 246.0]) * (0.93 + 0.1 * paper)[..., None]
    c = Canvas()
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    rules(d, S, 32, 2 * S, (126, 176, 226, 235))
    rules(d, S, 128, 5 * S, (74, 134, 210, 255))

    def doodle(kind, R):
        if kind == "spiral":
            return [[(math.cos(t * 7 * math.pi) * R * t + r.normal(0, 1.2), math.sin(t * 7 * math.pi) * R * t + r.normal(0, 1.2)) for t in np.linspace(0.04, 1, 90)]]
        if kind == "oxo":
            g = R * 0.3
            ls = [wob(r, [(sx * g, -R * 0.88), (sx * g, R * 0.88)]) for sx in (-1, 1)] + [wob(r, [(-R * 0.88, sy * g), (R * 0.88, sy * g)]) for sy in (-1, 1)]
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k, mx, my = r.random(), i * 2 * g, j * 2 * g
                    if k < 0.4:
                        ls.append(ring(r, mx, my, g * 0.62))
                    elif k < 0.8:
                        ls += [wob(r, [(mx - g * 0.6, my - g * 0.6), (mx + g * 0.6, my + g * 0.6)]), wob(r, [(mx + g * 0.6, my - g * 0.6), (mx - g * 0.6, my + g * 0.6)])]
            return ls
        if kind == "man":
            return [ring(r, 0, -R * 0.62, R * 0.24), wob(r, [(0, -R * 0.38), (0, R * 0.25)]), wob(r, [(-R * 0.5, -R * 0.34), (0, -R * 0.12), (R * 0.5, -R * 0.4)]),
                    wob(r, [(-R * 0.38, R * 0.9), (0, R * 0.25), (R * 0.38, R * 0.9)])]
        if kind == "star":
            return [wob(r, [(math.sin(i * 0.8 * math.pi) * R, -math.cos(i * 0.8 * math.pi) * R) for i in range(6)])]
        if kind == "house":
            return [wob(r, [(-R * 0.62, R * 0.8), (-R * 0.62, -R * 0.05), (R * 0.62, -R * 0.05), (R * 0.62, R * 0.8), (-R * 0.62, R * 0.8)]),
                    wob(r, [(-R * 0.8, -R * 0.02), (0, -R * 0.8), (R * 0.8, -R * 0.02)]), wob(r, [(-R * 0.14, R * 0.8), (-R * 0.14, R * 0.3), (R * 0.14, R * 0.3), (R * 0.14, R * 0.8)])]
        if kind == "cube":
            a, o = R * 0.52, R * 0.36
            sq = lambda ox, oy: wob(r, [(ox - a, oy - a), (ox + a, oy - a), (ox + a, oy + a), (ox - a, oy + a), (ox - a, oy - a)])
            return [sq(-o / 2, o / 2), sq(o / 2, -o / 2)] + [wob(r, [(sx * a - o / 2, sy * a + o / 2), (sx * a + o / 2, sy * a - o / 2)]) for sx in (-1, 1) for sy in (-1, 1)]
        # the sun
        return [ring(r, 0, 0, R * 0.42)] + [wob(r, [(math.cos(a) * R * 0.58, math.sin(a) * R * 0.58), (math.cos(a) * R * 0.95, math.sin(a) * R * 0.95)]) for a in np.arange(0, 2 * math.pi, math.pi / 4)]

    kinds = ["spiral", "oxo", "man", "star", "house", "cube", "sun"]
    spots = scatter(r, 4000, lambda n: r.uniform(86, 122), 1.04)
    for i, (px, py, rad) in enumerate(spots):
        kind = kinds[i % len(kinds)]
        lines, a = doodle(kind, rad * 0.92), (r.uniform(-0.3, 0.3) if kind != "spiral" else 0)
        ca, sa = math.cos(a), math.sin(a)
        lines = [[(x * ca - y * sa, x * sa + y * ca) for x, y in ln] for ln in lines]
        col = (196, 52, 48, 235) if i % 6 == 4 else (54, 56, 66, 235)

        def one(dd, cx, cy, lines=lines, col=col):
            for ln in lines:
                q = [(cx + x * S, cy + y * S) for x, y in ln]
                dd.line(q, fill=col, width=int(5.5 * S), joint="curve")
                for ex, ey in (q[0], q[-1]):
                    dd.ellipse((ex - 2.6 * S, ey - 2.6 * S, ex + 2.6 * S, ey + 2.6 * S), fill=col)

        c.each(px, py, rad + 16, one)
    return to_img(over(base, wrap_blur(c.done(), 0.5)))


def crossword():
    """A crossword half done: the answers spell nothing."""
    r = np.random.default_rng(711)
    G, C = 8, 128
    black = [[r.random() < 0.26 for _j in range(G)] for _i in range(G)]
    c = Canvas(bg=(246, 242, 230, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    for i in range(G):
        for j in range(G):
            if black[i][j]:
                d.rectangle((i * C * S, j * C * S, (i + 1) * C * S, (j + 1) * C * S), fill=(26, 24, 30, 255))
    rules(d, S, C, 7 * S, (26, 24, 30, 255))
    small, big = ImageFont.truetype(SANS, 27 * S), ImageFont.truetype(SANS, 86 * S)
    num = 0
    for j in range(G):
        for i in range(G):
            if black[i][j]:
                continue
            across = black[(i - 1) % G][j] and not black[(i + 1) % G][j]
            down = black[i][(j - 1) % G] and not black[i][(j + 1) % G]
            if across or down:
                num += 1
                d.text(((i * C + 11) * S, (j * C + 8) * S), str(num), font=small, fill=(26, 24, 30, 255))
            if r.random() < 0.46:
                ch = "QXZJKVWYBGHMFP"[int(r.integers(14))]
                stick(c, glyph(ch, big, (36, 60, 150, 240), rot=float(r.uniform(-9, 9))), i * C + C / 2 + r.uniform(-4, 4), j * C + C / 2 + 10 + r.uniform(-4, 4))
    out = to_arr(c.done())
    # a cup stood on it
    ringc = Canvas()
    cupx, cupy = r.uniform(0, N), r.uniform(0, N)

    def cup(dd, cx, cy):
        dd.ellipse((cx - 150 * S, cy - 150 * S, cx + 150 * S, cy + 150 * S), outline=(120, 76, 30, 96), width=14 * S)
        dd.ellipse((cx - 141 * S, cy - 146 * S, cx + 147 * S, cy + 142 * S), outline=(120, 76, 30, 50), width=8 * S)

    ringc.each(cupx, cupy, 170, cup)
    out = over(out, wrap_blur(ringc.done(), 1.6))
    paper = noise(712, 1.4, 2, 40)
    return to_img(out * (0.9 + 0.16 * paper)[..., None])


def newsprint():
    """A newspaper nobody can read: grey blocks for words, headlines in an alphabet that is not one."""
    r = np.random.default_rng(721)
    COLS, CW, PAD = 4, 256, 16
    INK, GREY = (34, 32, 30, 255), (74, 72, 68, 255)
    tone = noise(722, 3.0, 1, 5)
    c = Canvas()
    S = c.ss
    for col in range(COLS):
        im = Image.new("RGBA", (CW * S, N * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im, "RGBA")
        x0, x1, y = PAD, CW - PAD, 0

        def text(lines, y):
            for k in range(lines):
                x = x0
                end = x1 if k < lines - 1 else x0 + (x1 - x0) * r.uniform(0.3, 0.8)
                while x < end - 14:
                    w = min(r.uniform(14, 58), end - x)
                    d.rectangle((x * S, (y + 5) * S, (x + w) * S, (y + 14) * S), fill=GREY)
                    x += w + 8
                y += 20
            return y

        def headline(y, rows, h):
            for _ in range(rows):
                w = h * 0.62
                n = int((x1 - x0 + 8) // (w + 8))
                alien_draw(d, alien(r, n), x0 * S, (y + 10) * S, w * S, h * S, 8 * S, max(3, h * 0.17) * S, INK)
                y += h + 18
            d.rectangle((x0 * S, (y + 4) * S, x1 * S, (y + 7) * S), fill=INK)
            return y + 16

        def photo(y, h):
            d.rectangle((x0 * S, (y + 6) * S, x1 * S, (y + 6 + h) * S), outline=INK, width=2 * S)
            step, hx, hy = 11, (x0 + x1) / 2 + r.uniform(-30, 30), y + 6 + h * 0.46
            for gy in np.arange(y + 6 + step / 2 + 2, y + 6 + h - 2, step):
                for gx in np.arange(x0 + step / 2 + 2 + (int(gy / step) % 2) * step / 2, x1 - 4, step):
                    dark = 0.16 + 0.5 * tone[int(gy) % N, int(gx + col * CW) % N]
                    head = ((gx - hx) / (h * 0.21)) ** 2 + ((gy - hy) / (h * 0.27)) ** 2 < 1
                    body = ((gx - hx) / (h * 0.46)) ** 2 + ((gy - (y + 6 + h * 1.08)) / (h * 0.36)) ** 2 < 1
                    if head or body:
                        dark = 0.94
                    rad = step * 0.62 * math.sqrt(dark)
                    d.ellipse(((gx - rad) * S, (gy - rad) * S, (gx + rad) * S, (gy + rad) * S), fill=INK)
            return text(2, y + h + 14) + 12

        plan = [("head", 2, 50), ("text", 9), ("photo", 176), ("text", 6), ("head", 1, 34), ("text", 10)] if col % 2 == 0 else \
               [("text", 7), ("head", 1, 40), ("text", 11), ("head", 2, 30), ("text", 5), ("photo", 150), ("text", 4)]
        for item in plan:
            if item[0] == "head":
                y = headline(y, item[1], item[2])
            elif item[0] == "photo":
                y = photo(y, item[1])
            else:
                y = text(item[1], y) + 12
        y = text(max(0, int((N - y - 6) // 20)), y)  # (and words to the foot of the column)
        a = np.roll(np.asarray(im), int(r.integers(0, N)) * S, axis=0)
        c.im.alpha_composite(Image.fromarray(a, "RGBA"), (col * CW * S, 0))
    d = ImageDraw.Draw(c.im, "RGBA")
    for k in range(COLS + 1):
        d.rectangle((k * CW * S - S, 0, k * CW * S + S - 1, N * S), fill=(90, 86, 80, 255))
    paper = noise(723, 1.5, 2, 40)
    base = np.array([216, 208, 188.0]) * (0.9 + 0.18 * paper)[..., None]
    return to_img(over(base, c.done()))


def sheetmusic():
    """Sheet music: the notes start on the lines, then wander off and fall over."""
    r = np.random.default_rng(731)
    paper = noise(732, 1.5, 2, 40)
    base = np.array([244, 238, 218.0]) * (0.91 + 0.14 * paper)[..., None]
    INK = (24, 22, 26, 255)
    c = Canvas()
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    PITCH, GAP = 256, 22
    for s in range(N // PITCH):
        top = s * PITCH + 84
        for k in range(5):
            d.rectangle((0, (top + k * GAP) * S - S, N * S, (top + k * GAP) * S + 2 * S - 1), fill=INK)
        for bx in range(N // 256):
            d.rectangle(((bx * 256 + 232) * S, top * S, (bx * 256 + 236) * S, (top + 4 * GAP) * S + S), fill=INK)
        # a clef of a kind
        clef = [(46 + math.cos(t * 5 * math.pi) * 30 * t, top + 2.6 * GAP + math.sin(t * 5 * math.pi) * 34 * t) for t in np.linspace(0.05, 1, 60)] + [(52, top - 34), (40, top + 4 * GAP + 40)]
        d.line([(x * S, y * S) for x, y in clef], fill=INK, width=7 * S, joint="curve")
        d.ellipse((30 * S, (top + 4 * GAP + 30) * S, 50 * S, (top + 4 * GAP + 50) * S), fill=INK)
        walk, prev = r.uniform(-GAP, GAP), None
        for i in range(13):
            nx = 124 + i * 68 + r.uniform(-6, 6)
            walk += r.normal(0, 16) + (walk * 0.16 if i > 3 else 0)  # (once off the lines, further off)
            walk = float(np.clip(walk, -176, 176))
            off = max(0.0, abs(walk) - 2 * GAP)
            ny = top + 2 * GAP + (round(walk / (GAP / 2)) * (GAP / 2) if off == 0 else walk)
            tilt = (off / 110) * (1 if r.random() < 0.5 else -1) * r.uniform(0.6, 1.5)
            hollow, up = r.random() < 0.25, r.random() < 0.6

            def one(dd, cx, cy, tilt=tilt, hollow=hollow, up=up):
                ca, sa = math.cos(tilt - 0.35), math.sin(tilt - 0.35)
                pts = [(cx + (math.cos(t) * 17 * ca - math.sin(t) * 12 * sa) * S, cy + (math.cos(t) * 17 * sa + math.sin(t) * 12 * ca) * S) for t in np.linspace(0, 2 * math.pi, 28)]
                dd.polygon(pts, fill=INK)
                if hollow:
                    dd.polygon([(cx + (math.cos(t) * 11 * ca - math.sin(t) * 6 * sa) * S, cy + (math.cos(t) * 11 * sa + math.sin(t) * 6 * ca) * S) for t in np.linspace(0, 2 * math.pi, 24)], fill=(244, 238, 218, 255))
                sgn = -1 if up else 1
                sx, sy = cx - sgn * 15 * S * math.cos(tilt), cy - sgn * 15 * S * math.sin(tilt)
                ex, ey = sx - sgn * math.sin(-tilt) * 84 * S, sy + sgn * math.cos(tilt) * 84 * S
                dd.line((sx, sy, ex, ey), fill=INK, width=5 * S)
                return ex, ey

            c.each(nx, ny, 130, one)
            # two quavers in a row, still on the lines: a beam between their stems
            if prev and prev[2] and up and off == 0 and prev[3] == 0 and r.random() < 0.7:
                c.each((prev[0] + nx) / 2, (prev[1] + ny) / 2, 140, lambda dd, cx, cy, p=prev, nx=nx, ny=ny: dd.line(
                    (cx + ((p[0] - nx) / 2 + 15) * S, cy + ((p[1] - ny) / 2 - 84) * S, cx + ((nx - p[0]) / 2 + 15) * S, cy + ((ny - p[1]) / 2 - 84) * S), fill=INK, width=11 * S))
            prev = (nx, ny, up and not hollow, off)
    return to_img(over(base, c.done()))


def barcodes():
    """Barcodes, shelf after shelf of them, and the scanner's red line."""
    r = np.random.default_rng(741)
    c = Canvas(bg=(248, 247, 240, 255))
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    font = ImageFont.truetype(MONO, 25 * S)
    INK = (18, 18, 22, 255)
    rows, y = [150, 96, 214, 120, 176, 104, 164], 0
    for ri, h in enumerate(rows):
        x = r.uniform(14, 40)
        while x < N - 150:
            w = min(r.uniform(190, 400), N - 22 - x)
            if N - 22 - (x + w) < 150:
                w = N - 22 - x
            bh = (h - 52) * r.uniform(0.56, 1.0)
            bx, unit = x, int(r.choice([5, 6, 8]))
            ink = True
            while bx < x + w - unit:
                bw = min(unit * int(r.integers(1, 5)), x + w - bx)
                if ink:
                    d.rectangle((bx * S, (y + h - 40 - bh) * S, (bx + bw) * S - 1, (y + h - 40) * S), fill=INK)
                bx, ink = bx + bw, not ink
            # the guard bars run a little lower, as on a tin
            for gx in (x, x + w - unit):
                d.rectangle((gx * S, (y + h - 40 - bh) * S, (gx + unit) * S - 1, (y + h - 26) * S), fill=INK)
            digits = "".join(str(int(v)) for v in r.integers(0, 10, max(4, int(w // 19) - 2)))
            tw = d.textlength(digits, font=font)
            d.rectangle(((x + w / 2) * S - tw / 2 - 6 * S, (y + h - 38) * S, (x + w / 2) * S + tw / 2 + 6 * S, (y + h - 8) * S), fill=(248, 247, 240, 255))
            d.text(((x + w / 2) * S - tw / 2, (y + h - 36) * S), digits, font=font, fill=INK)
            x += w + r.uniform(34, 70)
        y += h
    out = to_arr(c.done())
    card = noise(742, 1.4, 2, 30)
    out = out * (0.92 + 0.12 * card)[..., None]
    # the scanner's line, and its glow
    yy = np.arange(N, dtype=float)[:, None]
    for ly in (386.0,):
        dy = np.abs(yy - ly)
        core, glow = np.exp(-(dy / 3.2) ** 2), 0.42 * np.exp(-(dy / 20.0) ** 2)
        a = np.clip(core + glow, 0, 1)[..., None] * np.ones((1, N, 1))
        out = out * (1 - a) + np.array([255, 36, 28.0]) * a + (core[..., None] * np.ones((1, N, 1))) * np.array([0, 150, 140.0])
    return to_img(out)


def stamps():
    """A sheet of postage stamps from a country that is not there: an eye, a melon, a chair."""
    r = np.random.default_rng(751)
    G, C = 4, 256
    CREAM, HOLE = (236, 228, 206, 255), (46, 40, 38, 255)
    inks = [(176, 92, 88), (100, 138, 110), (92, 122, 164), (192, 150, 78), (140, 102, 142), (82, 140, 142), (176, 118, 76)]
    c = Canvas(bg=CREAM)
    S = c.ss
    d = ImageDraw.Draw(c.im, "RGBA")
    val = ImageFont.truetype(SERIF, 46 * S)
    for j in range(G):
        for i in range(G):
            col = inks[(i * 2 + j * 3 + int(r.integers(2))) % len(inks)]
            dark = tuple(int(v * 0.5) for v in col) + (255,)
            x0, y0 = i * C + 26, j * C + 26
            d.rectangle((x0 * S, y0 * S, (x0 + 204) * S, (y0 + 204) * S), fill=col + (255,))
            d.rectangle(((x0 + 9) * S, (y0 + 9) * S, (x0 + 195) * S, (y0 + 195) * S), outline=CREAM, width=3 * S)
            cx, cy = (x0 + 102) * S, (y0 + 96) * S
            what = (i + j * 2 + (j // 2)) % 3
            if what == 0:  # the eye
                d.chord((cx - 70 * S, cy - 84 * S, cx + 70 * S, cy + 40 * S), 25, 155, fill=CREAM)
                d.chord((cx - 70 * S, cy - 40 * S, cx + 70 * S, cy + 84 * S), 205, 335, fill=CREAM)
                d.ellipse((cx - 25 * S, cy - 25 * S, cx + 25 * S, cy + 25 * S), fill=dark)
                d.ellipse((cx - 11 * S, cy - 11 * S, cx + 11 * S, cy + 11 * S), fill=(16, 14, 16, 255))
                d.ellipse((cx - 16 * S, cy - 17 * S, cx - 7 * S, cy - 8 * S), fill=CREAM)
            elif what == 1:  # the melon
                d.pieslice((cx - 72 * S, cy - 92 * S, cx + 72 * S, cy + 52 * S), 0, 180, fill=(52, 104, 58, 255))
                d.pieslice((cx - 63 * S, cy - 83 * S, cx + 63 * S, cy + 43 * S), 0, 180, fill=CREAM)
                d.pieslice((cx - 56 * S, cy - 76 * S, cx + 56 * S, cy + 36 * S), 0, 180, fill=(206, 70, 66, 255))
                for sx, sy in ((-32, 0), (-10, 14), (14, 2), (34, -4), (2, -8)):
                    d.ellipse((cx + (sx - 4) * S, cy + (sy - 10 - 6) * S + 4 * S, cx + (sx + 4) * S, cy + (sy - 10 + 6) * S + 4 * S), fill=(24, 20, 20, 255))
            else:  # the chair
                # (from the front: two posts and three rails for its back, the seat, four legs)
                parts = ((-38, -72, -27, 4), (27, -72, 38, 4), (-38, -72, 38, -60), (-38, -48, 38, -39), (-38, -27, 38, -18), (-48, 2, 48, 17), (-44, 17, -32, 64), (32, 17, 44, 64))
                for box in ((-24, 17, -15, 50), (15, 17, 24, 50)):
                    d.rectangle((cx + box[0] * S, cy + box[1] * S, cx + box[2] * S, cy + box[3] * S), fill=dark)
                for box in parts:
                    d.rectangle((cx + (box[0] - 3) * S, cy + (box[1] - 3) * S, cx + (box[2] + 3) * S, cy + (box[3] + 3) * S), fill=dark)
                for box in parts:
                    d.rectangle((cx + box[0] * S, cy + box[1] * S, cx + box[2] * S, cy + box[3] * S), fill=CREAM)
            v = ["3", "7", "12", "½", "40", "1"][int(r.integers(6))]
            d.text(((x0 + 18) * S, (y0 + 12) * S), v, font=val, fill=CREAM)
            word = alien(r, 6)
            alien_draw(d, word, (x0 + 46) * S, (y0 + 168) * S, 14 * S, 18 * S, 6 * S, 3.4 * S, CREAM)
    # the perforations, along every edge
    for k in range(G):
        for t in range(0, N, 32):
            for (hx, hy) in ((k * C, t + 16), (t + 16, k * C)):
                c.each(hx, hy, 12, lambda dd, cx, cy: dd.ellipse((cx - 9 * S, cy - 9 * S, cx + 9 * S, cy + 9 * S), fill=HOLE))
    # two of them franked
    for _ in range(2):
        px, py, a = r.uniform(0, N), r.uniform(0, N), r.uniform(-0.4, 0.4)

        def frank(dd, cx, cy, a=a):
            dd.ellipse((cx - 74 * S, cy - 74 * S, cx + 74 * S, cy + 74 * S), outline=(24, 22, 26, 170), width=6 * S)
            dd.ellipse((cx - 52 * S, cy - 52 * S, cx + 52 * S, cy + 52 * S), outline=(24, 22, 26, 170), width=4 * S)
            for k in range(-2, 3):
                pts = [(cx + (80 + t) * S * math.cos(a) - (k * 22 + math.sin(t / 16) * 7) * S * math.sin(a), cy + (80 + t) * S * math.sin(a) + (k * 22 + math.sin(t / 16) * 7) * S * math.cos(a)) for t in range(0, 190, 6)]
                dd.line(pts, fill=(24, 22, 26, 170), width=5 * S, joint="curve")

        c.each(px, py, 290, frank)
    out = to_arr(c.done())
    paper = noise(752, 1.3, 2, 44)
    return to_img(out * (0.88 + 0.2 * paper)[..., None])


def keycaps():
    """A keyboard with the wrong things on its keys."""
    r = np.random.default_rng(761)
    U = 128
    BEIGE, GREY, RED = (226, 218, 196), (150, 150, 146), (204, 62, 50)
    c = Canvas(bg=(34, 34, 40, 255))
    S = c.ss
    f1, f2 = ImageFont.truetype(SANS, 62 * S), ImageFont.truetype(SANS, 40 * S)
    wrong = [("R", 0, True), ("Q", 180, False), ("?", 180, False), ("7", 0, True), ("Ж", 0, False), ("Ω", 0, False), ("§", 0, False), ("¶", 0, False), ("Þ", 0, False),
             ("ß", 0, False), ("&", 90, False), ("%", 0, False), ("E", 0, True), ("G", 90, False), ("4", 180, False), ("K", 0, True), ("Ψ", 0, False), ("Я", 0, False),
             ("!!", 0, False), ("¿", 0, False), ("@", 0, False), ("5", 0, True), ("A", 180, False), ("N", 0, True), ("S", 90, False), ("=", 45, False), ("Σ", 0, False),
             ("2", 0, True), ("P", 0, True), ("F", 180, False), ("+", 45, False), ("¤", 0, False), ("B", 0, True), ("J", 0, True), ("L", 180, False), ("µ", 0, False)]
    order = list(r.permutation(len(wrong)))
    offs = [0, 48, 80, 24, 0, 48, 80, 24]
    wide = {(2, 3): (2, "ANY", BEIGE), (5, 6): (2, "NO", RED), (7, 2): (4, "", BEIGE), (0, 5): (2, "?", GREY)}
    n = 0
    for j in range(8):
        i = 0
        while i < 8:
            units, label, col = wide.get((j, i), (1, None, GREY if (i * 3 + j * 5) % 11 == 0 else BEIGE))
            x, y, w = offs[j] + (i + units / 2) * U, j * U + U / 2, units * U
            dark, top = tuple(int(v * 0.58) for v in col) + (255,), tuple(min(255, int(v * 1.06)) for v in col) + (255,)

            def key(dd, cx, cy, w=w, col=col, dark=dark, top=top):
                dd.rounded_rectangle((cx - (w / 2 - 5) * S, cy - 58 * S, cx + (w / 2 - 5) * S, cy + 58 * S), radius=14 * S, fill=dark)
                dd.rounded_rectangle((cx - (w / 2 - 17) * S, cy - 53 * S, cx + (w / 2 - 17) * S, cy + 39 * S), radius=12 * S, fill=col + (255,))
                dd.rounded_rectangle((cx - (w / 2 - 22) * S, cy - 50 * S, cx + (w / 2 - 22) * S, cy - 44 * S), radius=3 * S, fill=top)

            c.each(x, y, w / 2 + 8, key)
            ink = (250, 246, 236, 255) if col == RED else (44, 40, 40, 255)
            if label is None:
                ch, rot, flip = wrong[order[n % len(order)]]
                n += 1
                stick(c, glyph(ch, f1, ink, rot=rot, flip=flip), x, y - 7)
            elif label:
                stick(c, glyph(label, f2 if len(label) > 1 else f1, ink), x, y - 7)
            i += units
    out = to_arr(c.done())
    dust = noise(762, 1.4, 2, 40)
    return to_img(out * (0.9 + 0.16 * dust)[..., None])


TILES = {"graphpaper": graphpaper, "crossword": crossword, "newsprint": newsprint, "sheetmusic": sheetmusic, "barcodes": barcodes, "stamps": stamps, "keycaps": keycaps}
SMALL = {}
QUALITY = {"graphpaper": 78, "newsprint": 82, "stamps": 82}  # (the busy ones, to keep each under about 230 KB)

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
