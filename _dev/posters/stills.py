"""The evidence photographs, drawn by code (the owner, 4 December: "Yes to all of these"; from the list in
IMAGE_PROMPTS.md): grainy black and white camera stills, a corridor from high up, one blurred figure, the
camera's own label and clock burnt in. 512 x 384, for materials/livingcity/ui/evidence1.jpg to evidence4.jpg
(the records terminal and a scanner report show one: cl_livingcity_cp.lua).
Run: python3 _dev/posters/stills.py OUTDIR [n]"""
import io, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 512, 384
FONT = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf"

def lerp(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)

def corridor(d, vp, far, tones, doors, rng):
    """A corridor seen from a camera high in a corner: the far wall is the box `far` round the vanishing point."""
    fx0, fy0, fx1, fy1 = far
    TL, TR, BL, BR = (-40, -30), (W + 40, -30), (-40, H + 30), (W + 40, H + 30)
    d.polygon([TL, TR, (fx1, fy0), (fx0, fy0)], fill=tones["ceil"])
    d.polygon([BL, BR, (fx1, fy1), (fx0, fy1)], fill=tones["floor"])
    d.polygon([TL, (fx0, fy0), (fx0, fy1), BL], fill=tones["left"])
    d.polygon([TR, (fx1, fy0), (fx1, fy1), BR], fill=tones["right"])
    d.rectangle([fx0, fy0, fx1, fy1], fill=tones["far"])
    # floor tiles, running away
    for i in range(1, 9):
        t = i / 9
        d.line([lerp(BL, BR, t), lerp((fx0, fy1), (fx1, fy1), t)], fill=tones["floor"] - 14, width=1)
    for i in range(1, 12):
        t = 1 - (1 - i / 12) ** 2.2
        d.line([lerp(BL, (fx0, fy1), t), lerp(BR, (fx1, fy1), t)], fill=tones["floor"] - 14, width=1)
    # doors down each wall, and a skirting line
    for side, t0, t1 in doors:
        top = (TL, (fx0, fy0)) if side < 0 else (TR, (fx1, fy0))
        bot = (BL, (fx0, fy1)) if side < 0 else (BR, (fx1, fy1))
        quad = []
        for t in (t0, t1):
            a, b = lerp(*top, t), lerp(*bot, t)
            quad.append((lerp(a, b, 0.42), b))
        d.polygon([quad[0][0], quad[1][0], quad[1][1], quad[0][1]], fill=tones["door"], outline=tones["door"] + 22)
    # a strip light on the ceiling
    a, b = lerp(lerp(TL, TR, 0.5), ((fx0 + fx1) / 2, fy0), 0.35), lerp(lerp(TL, TR, 0.5), ((fx0 + fx1) / 2, fy0), 0.7)
    d.line([a, b], fill=235, width=7)

def figure(img, x, y, h, lean, blur, rng):
    """Someone mid-step, feet at (x, y), h tall, smeared by how fast they went."""
    lay = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(lay)
    s = h / 100.0
    P = lambda dx, dy: (x + dx * s + lean * s * (-dy) / 100.0, y + dy * s)
    d.ellipse([P(-7, -100)[0], P(0, -100)[1], P(7, -100)[0] + 0, P(0, -84)[1]], fill=255)                 # head
    d.polygon([P(-12, -82), P(12, -82), P(10, -44), P(-10, -44)], fill=255)                               # coat
    d.line([P(-5, -46), P(-13, -22), P(-17, 0)], fill=255, width=max(2, int(7 * s)))                      # back leg
    d.line([P(5, -46), P(12, -24), P(18, -2)], fill=255, width=max(2, int(7 * s)))                        # front leg
    d.line([P(-11, -78), P(-17, -52)], fill=255, width=max(2, int(5 * s)))                                # arms
    d.line([P(11, -78), P(18, -56)], fill=255, width=max(2, int(5 * s)))
    lay = lay.filter(ImageFilter.GaussianBlur(1.2 + s))
    k = max(3, int(blur * s) | 1)                                                                          # the smear, sideways
    a = np.asarray(lay, dtype=np.float32)
    ker = np.ones(k, dtype=np.float32) / k
    a = np.apply_along_axis(lambda r: np.convolve(r, ker, mode="same"), 1, a)
    # their shadow on the floor
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).ellipse([x - 26 * s, y - 5 * s, x + 44 * s, y + 9 * s], fill=150)
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(4 * s + 1)), dtype=np.float32)
    base = np.asarray(img, dtype=np.float32)
    base = base * (1 - sh / 255.0 * 0.6)
    base = base * (1 - a / 255.0) + 14 * (a / 255.0)
    return Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

def camera(img, label, clock, seed):
    """What the camera does to it: a pool of light, dark corners, grain, scan lines, a torn line, and its label."""
    rng = np.random.default_rng(seed)
    a = np.asarray(img.filter(ImageFilter.GaussianBlur(1.1)), dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((xx - W * 0.5) / (W * 0.62), (yy - H * 0.5) / (H * 0.62))
    a *= np.clip(1.12 - r ** 2 * 0.75, 0.2, 1.2)
    a = (a - 110) * 1.25 + 104                                              # a cheap camera's contrast
    a += rng.normal(0, 15, (H, W))                                          # grain
    a += np.repeat(rng.normal(0, 7, (H // 4, W // 4)), 4, 0).repeat(4, 1)   # and its blocks
    a[1::2] *= 0.8                                                           # scan lines
    y0 = int(rng.integers(60, H - 80))                                      # one band torn sideways
    a[y0:y0 + 5] = np.roll(a[y0:y0 + 5], int(rng.integers(8, 30)), axis=1) * 1.25 + 12
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 15)
    for (x, y, t) in ((12, 10, label), (12, H - 28, clock), (W - 62, 10, "REC")):
        d.text((x + 1, y + 1), t, fill=0, font=f)
        d.text((x, y), t, fill=232, font=f)
    d.ellipse([W - 76, 14, W - 67, 23], fill=232)
    buf = io.BytesIO()                                                       # saved badly once, as these are
    img.save(buf, "JPEG", quality=22)
    return Image.open(io.BytesIO(buf.getvalue())).convert("L")

STILLS = {
    # a block's corridor at night: one figure halfway down it
    1: dict(far=(250, 40, 330, 120), tones=dict(ceil=58, floor=118, left=84, right=70, far=40, door=44),
            doors=[(-1, 0.38, 0.52), (-1, 0.68, 0.76), (1, 0.3, 0.46), (1, 0.62, 0.72), (1, 0.82, 0.87)],
            figs=[(292, 250, 120, 10, 22)], label="CAM 04  BLOCK C  FL 2", clock="02:14:37"),
    # the same kind of corridor from its other corner: someone at a door
    2: dict(far=(150, 54, 226, 128), tones=dict(ceil=50, floor=104, left=66, right=88, far=34, door=40),
            doors=[(-1, 0.3, 0.47), (-1, 0.64, 0.74), (1, 0.4, 0.55), (1, 0.7, 0.78)],
            figs=[(360, 300, 150, -14, 18)], label="CAM 11  BLOCK A  FL 4", clock="23:51:09"),
    # two of them, one well ahead of the other
    3: dict(far=(226, 30, 300, 100), tones=dict(ceil=64, floor=126, left=78, right=78, far=46, door=48),
            doors=[(-1, 0.34, 0.5), (-1, 0.7, 0.78), (1, 0.34, 0.5), (1, 0.7, 0.78)],
            figs=[(250, 176, 62, 6, 14), (318, 300, 150, 12, 34)], label="CAM 07  TERMINAL  EAST", clock="04:40:52"),
    # a long way off, almost at the far door
    4: dict(far=(300, 60, 392, 150), tones=dict(ceil=46, floor=96, left=74, right=58, far=120, door=38),
            doors=[(-1, 0.42, 0.56), (-1, 0.74, 0.8), (1, 0.36, 0.5), (1, 0.66, 0.75)],
            figs=[(338, 196, 66, -8, 12)], label="CAM 02  STORES  LOWER", clock="01:07:23"),
}

def still(n):
    s = STILLS[n]
    rng = np.random.default_rng(n * 101)
    img = Image.new("L", (W, H), 0)
    corridor(ImageDraw.Draw(img), None, s["far"], s["tones"], s["doors"], rng)
    for (x, y, h, lean, blur) in s["figs"]:
        img = figure(img, x, y, h, lean, blur, rng)
    return camera(img, s["label"], s["clock"], n * 7 + 3)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    for n in STILLS:
        if len(sys.argv) > 2 and str(n) != sys.argv[2]: continue
        still(n).convert("RGB").save(os.path.join(out, "evidence%d.jpg" % n), quality=80, optimize=True)
        print("evidence%d.jpg" % n)
