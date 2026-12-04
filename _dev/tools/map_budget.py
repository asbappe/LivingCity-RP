#!/usr/bin/env python3
"""What a VMF spends of the compiler's limits (the owner's compile of the canal ring's test map, 23 November, stopped in
vbsp: "Too many detail brush faces, max = 65536"; and City 18 and every other piece still go into the same map).

    python3 map_budget.py FILE.vmf [MORE.vmf ...]      each file, then all of them added together, against the limits
    python3 map_budget.py FILE.vmf --by vis            ...and where its brushes and drawn faces go, by visgroup
    python3 map_budget.py FILE.vmf --by mat            ...by material (--by ent: by brush entity class; --top N)
    python3 map_budget.py FILE.vmf --line              one line (what every build prints)
    python3 map_budget.py --bsp FILE.bsp               a COMPILED map's own counts, exact (needs numpy and scipy)
    python3 map_budget.py FILE.vmf --bsp FILE.bsp      both, and how this tool's vertex count stood to that compile

What it counts, as vbsp will (read off the VMF, so a floor under what the compile reports):
  brushes      every solid: the world's, func_detail's, every brush entity's (triggers, clips and hints too)
  sides        brush sides as compiled: vbsp adds a bevel side for each of the 6 axis directions a brush has no face
               along, so a box is 6 and any brush is about 6 + one per sloped face
  faces        drawn faces: every side whose material is not a tool (nodraw, clip, trigger, hint, skip...) and is not
               on a brush with a displacement (vbsp drops a displaced brush's other sides); sky faces are drawn faces
               too and are shown apart. The compiler cuts more: a face wherever its lightmap would pass 31 luxels a
               side (496 units at the usual lightmap scale of 16; --deep estimates it, from the vertices_plus blocks),
               and the world's faces again wherever the BSP divides the world. Detail and the world share one limit.
  displacements, props (prop_static apart), entities (every entity block but the world), overlays, brush models
               (every brush entity but func_detail is a model of its own, func_areaportal too)
  vertices     vbsp's unique vertices (MAX_MAP_VERTS, 65,536), as a RANGE, because a VMF does not say how the
               compile will cut it. COUNTED: the corners of every drawn face and of every displacement's base, plus
               VERT_CUT_SHARE of the corners vbsp adds where it cuts a face every 31 luxels for its lightmap (a face's
               corners are worked out from its brush's planes, so it needs no vertices_plus). UP TO: what a compile's
               vertex lump may hold, VERT_LUMP_MOST times the counted, and of those what its faces may use,
               VERT_USED_MOST times. NEAR and OVER go by the lump's "up to". The compiles these come from:
                 the ring's test map, 24 November (ours, built by map_ring_walk.py): counted 50,570 corners and
                   34,045 cut corners, 70,997; vbsp stopped on "Too many unique verts, 70769/65536": 1.00 times
                 City 18, 28 to 30 November (the owner's, c18_lc_yours_1128 to 1130a): counted about 38,900; its
                   compile's vertex lump 60,020 (their vrad log; 59,882 by their vbsp++ run alone): 1.54 times; of
                   them 45,836 used by a face: 1.18 times. Until 4 December this tool printed 38,900 "of 65,536"
                   for it and no warning
               The lump is fuller than what the faces use (City 18 76%, the ring with the bunker 53,527 of 65,201,
               the cave 10,058 of 10,746): vbsp joins faces again and leaves their corners behind. vbsp++ drops
               those leftovers by itself when the lump is full (-cullverts or -cullall: always), so with it the
               "used" figure is the one that must fit; stock vbsp stops on the lump. A compiled map gives the real
               numbers: --bsp (map_viscluster.Bsp reads it). When a VMF and its own compile are both at hand, run
               both together and write the pair down here: two are not enough to do better than a range

The limits are Garry's Mod's (its own vbsp, as its changelists raised them: 19 February 2019, 9 June 2021, March 2024):
faces 65,536 (MAX_MAP_FACES, never raised: world, detail and brush entities share it; the one the ring hit), brush
sides about 163,840 (CS:GO's; 65,536 elsewhere), brushes 65,535 (16,384 in its 2019 notes; 8,192 elsewhere), planes
65,536 (each kept as a pair), displacements 16,384 (2,048 elsewhere), entities in the VMF 65,536 (8,192 networked at
a time in game), overlays 8,192, brush models 1,024. A face holds a lightmap of 31 luxels a side (127 in Garry's Mod,
by the Valve wiki, unconfirmed): --deep estimates the cuts with --luxels (31 by default, the worst case).
"""
import argparse
import math
import re
import sys

LIMITS = {      # Garry's Mod's vbsp and engine (its changelists 2798, 3905 and the March 2024 update; the Valve wiki)
    "brushes": 65535,
    "sides": 163840,
    "faces": 65536,
    "displacements": 16384,
    "entities": 65536,
    "overlays": 8192,
    "models": 1024,
    "planes": 65536,
    "verts": 65536,
}
OTHER_SOURCE = {"brushes": 8192, "sides": 65536, "displacements": 2048, "entities": 8192, "overlays": 512}

SKY = ("tools/toolsskybox", "tools/toolsskybox2d", "tools/toolsskyfog")
NUM = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")


def is_sky(mat):
    return mat in SKY


def drawn(mat):
    """A material vbsp makes a face for: anything but a tool (the sky is a tool texture that is drawn)."""
    return not mat.startswith("tools/") or is_sky(mat)


def plane_normal(text):
    p = [float(v) for v in NUM.findall(text)]
    if len(p) < 9:
        return None, 0.0
    a, b, c = p[0:3], p[3:6], p[6:9]
    u = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    v = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    ln = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    if ln < 1e-9:
        return None, 0.0
    n = (n[0] / ln, n[1] / ln, n[2] / ln)
    return n, n[0] * a[0] + n[1] * a[1] + n[2] * a[2]


def axial(n):
    for k in range(3):
        if abs(n[k]) > 0.9999:
            return k * 2 + (0 if n[k] > 0 else 1)
    return None


VERT_CUT_SHARE = 0.6     # (of the cut corners counted, vbsp's own count had about 59%: cuts that line up are shared)
VERT_NEAR = 58000        # (warn this far below the limit; measured against the lump's "up to")
VERT_LUMP_MOST = 1.55    # (a compile's vertex lump over the counted: City 18, 60,020 over about 38,900; the ring's test map 1.00)
VERT_USED_MOST = 1.18    # (of the lump, what the faces use, over the counted: City 18, 45,836 over about 38,900)


def vert_range(c):
    """Fill in the vertex range from what was counted: verts_counted (the floor), verts_used (the most a compile's faces
    are likely to use) and verts (the most its vertex lump is likely to hold: what NEAR and OVER go by)."""
    c["verts_counted"] = c["vert_corners"] + int(VERT_CUT_SHARE * c["vert_cuts"])
    c["verts_used"] = int(math.ceil(VERT_USED_MOST * c["verts_counted"]))
    c["verts"] = int(math.ceil(VERT_LUMP_MOST * c["verts_counted"]))
    return c


def vert_flag(c):
    """" OVER", " NEAR" or "" for the vertices, by the most the lump may hold."""
    return over(c, "verts") or (" NEAR" if c["verts"] > VERT_NEAR else "")


def plane3(text):
    """A side's plane as Hammer writes it (three points) -> (unit normal pointing out of the brush, distance)."""
    p = [float(v) for v in NUM.findall(text)]
    if len(p) < 9:
        return None
    a, b, c = p[0:3], p[3:6], p[6:9]
    u = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    v = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    ln = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    if ln < 1e-9:
        return None
    n = (n[0] / ln, n[1] / ln, n[2] / ln)
    return n, n[0] * a[0] + n[1] * a[1] + n[2] * a[2]


def face_poly(planes, k):
    """The corners of side k of a brush (planes: plane3 of each side): a big square on its plane, cut by the others."""
    n, d = planes[k]
    ax = max(range(3), key=lambda i: abs(n[i]))
    up = (0.0, 0.0, 1.0) if ax != 2 else (1.0, 0.0, 0.0)
    r = (up[1] * n[2] - up[2] * n[1], up[2] * n[0] - up[0] * n[2], up[0] * n[1] - up[1] * n[0])
    ln = math.sqrt(sum(x * x for x in r))
    r = tuple(x / ln for x in r)
    w = (n[1] * r[2] - n[2] * r[1], n[2] * r[0] - n[0] * r[2], n[0] * r[1] - n[1] * r[0])
    big = 131072.0
    poly = [tuple(n[i] * d + big * (a * r[i] + b * w[i]) for i in range(3)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for j, o in enumerate(planes):
        if j == k or o is None:
            continue
        on, od = o
        out = []
        for q in range(len(poly)):
            p1, p2 = poly[q], poly[(q + 1) % len(poly)]
            d1 = on[0] * p1[0] + on[1] * p1[1] + on[2] * p1[2] - od
            d2 = on[0] * p2[0] + on[1] * p2[1] + on[2] * p2[2] - od
            if d1 <= 0.01:
                out.append(p1)
            if (d1 < -0.01 and d2 > 0.01) or (d1 > 0.01 and d2 < -0.01):
                t = d1 / (d1 - d2)
                out.append(tuple(p1[i] + t * (p2[i] - p1[i]) for i in range(3)))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def lightmap_cut_corners(poly, uaxis, vaxis, scale, luxels=31):
    """The corners vbsp adds cutting this face into pieces of at most `luxels` a side: 2 for each cut each way, and one
    where two cuts cross."""
    cuts = []
    for a in (uaxis, vaxis):
        v = [float(x) for x in NUM.findall(a)[:3]]
        ln = math.sqrt(sum(x * x for x in v)) or 1.0
        vals = [sum(v[i] * p[i] for i in range(3)) / ln for p in poly]
        cuts.append(max(0, math.ceil((max(vals) - min(vals)) / (luxels * scale) - 1e-6) - 1))
    return 2 * cuts[0] + 2 * cuts[1] + cuts[0] * cuts[1]


def parse(path):
    """Every solid as (owner, visgroup id, sides) with sides [(material, plane, displaced, uaxis, vaxis, lightmapscale,
    corners)], every entity's classname, and the visgroups' names. A plain line reader: fast on a 50 MB file."""
    solids, ents, visnames = [], [], {}
    stack = []           # block names
    side = None
    sol = None
    ent = None           # [classname, [solids]]
    vis_block = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        pending = None
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line == "{":
                name = pending or ""
                stack.append(name)
                depth = len(stack)
                if name == "entity" and depth == 1:
                    ent = ["", [], 0]
                elif name == "solid" and depth == 2:
                    sol = [ent if stack[0] == "entity" else None, 0, []]
                elif name == "side" and sol is not None:
                    side = ["", "", False, "", "", 16.0, []]
                elif name == "visgroup":
                    vis_block = {}
                elif name == "dispinfo" and side is not None:
                    side[2] = True
                pending = None
                continue
            if line == "}":
                name = stack.pop() if stack else ""
                if name == "side" and side is not None and sol is not None:
                    sol[2].append(tuple(side))
                    side = None
                elif name == "solid" and sol is not None and len(stack) == 1:
                    if sol[0] is None:
                        solids.append(sol)
                    else:
                        sol[0][1].append(sol)
                    sol = None
                elif name == "entity" and ent is not None and not stack:
                    ents.append(ent)
                    ent = None
                elif name == "visgroup" and vis_block is not None:
                    if "visgroupid" in vis_block:
                        visnames[vis_block["visgroupid"]] = vis_block.get("name", "")
                    vis_block = None
                continue
            if line[0] != '"':
                pending = line
                continue
            q = line.split('"')
            if len(q) < 4:
                continue
            key, val = q[1], q[3]
            top = stack[-1] if stack else ""
            if top == "side" and side is not None:
                if key == "material":
                    side[0] = val.lower()
                elif key == "plane":
                    side[1] = val
                elif key == "uaxis":
                    side[3] = val
                elif key == "vaxis":
                    side[4] = val
                elif key == "lightmapscale":
                    try:
                        side[5] = float(val.lstrip("@")) or 16.0
                    except ValueError:
                        pass
            elif top == "vertices_plus" and side is not None and key == "v":
                side[6].append(tuple(float(x) for x in val.split()))
            elif top == "editor" and sol is not None and len(stack) >= 2 and stack[-2] == "solid" and key == "visgroupid":
                sol[1] = val
            elif top == "editor" and ent is not None and len(stack) == 2 and key == "visgroupid":
                ent[2] = val
            elif top == "entity" and ent is not None and len(stack) == 1 and key == "classname":
                ent[0] = val
            elif top == "visgroup" and vis_block is not None and key in ("name", "visgroupid"):
                vis_block[key] = val
    return solids, ents, visnames


def lightmap_pieces(corners, uaxis, vaxis, scale, luxels=31):
    """How many faces vbsp cuts one into so that no lightmap passes its luxels a side (an estimate: along the texture's
    own axes, as vbsp measures it). luxels: the most a face may hold a side."""
    if len(corners) < 3:
        return 1
    out = []
    for ax in (uaxis, vaxis):
        v = [float(x) for x in NUM.findall(ax)[:3]]
        ln = math.sqrt(sum(c * c for c in v)) or 1.0
        v = [c / ln for c in v]
        d = [sum(p[k] * v[k] for k in range(3)) for p in corners]
        out.append(max(1, int(math.ceil((max(d) - min(d)) / (luxels * scale) - 1e-6))))
    return out[0] * out[1]


def count(path, deep=False, by=None, luxels=31):
    solids, ents, visnames = parse(path)
    c = {"file": path, "brushes": 0, "disp_brushes": 0, "sides": 0, "world": 0, "sky": 0, "detail": 0, "detail_sky": 0, "brush_ents": 0,
         "displacements": 0, "props": 0, "static_props": 0, "entities": 0, "overlays": 0, "models": 0, "planes": 0, "lightmap_cuts": 0, "vert_cuts": 0}
    planes = set()
    groups = {}

    vset = set()

    def take(sol, owner, cls):
        sides = sol[2]
        c["brushes"] += 1
        disp = any(s[2] for s in sides)
        pls = [plane3(s[1]) for s in sides]
        for k, sd in enumerate(sides):
            if pls[k] is None or (sd[2] if disp else not drawn(sd[0])):
                continue
            poly = face_poly(pls, k)
            for p in poly:
                vset.add((round(p[0]), round(p[1]), round(p[2])))
            if poly and not disp and not is_sky(sd[0]):
                c["vert_cuts"] += lightmap_cut_corners(poly, sd[3], sd[4], sd[5])
        c["disp_brushes"] += disp
        angled, drawn_here = 0, 0
        for mat, pl, dsp, ua, va, lms, corners in sides:
            n, d = plane_normal(pl)
            if n is not None:
                angled += axial(n) is None
                key = (round(n[0], 4) + 0.0, round(n[1], 4) + 0.0, round(n[2], 4) + 0.0, round(d, 2) + 0.0)
                planes.add(key if key > tuple(-x + 0.0 for x in key) else tuple(-x + 0.0 for x in key))
            if dsp:
                c["displacements"] += 1
                drawn_here += 1
                c["world" if owner == "world" else "detail" if owner == "detail" else "brush_ents"] += 1
                continue
            if disp or not drawn(mat):
                continue
            drawn_here += 1
            if owner == "world":
                c["sky" if is_sky(mat) else "world"] += 1
            elif owner == "detail":
                c["detail_sky" if is_sky(mat) else "detail"] += 1
            else:
                c["brush_ents"] += 1
            if deep and not is_sky(mat):
                c["lightmap_cuts"] += lightmap_pieces(corners, ua, va, lms, luxels) - 1
        c["sides"] += 6 + angled       # (the faces it has along the 6 axis directions, a bevel for each it lacks, its sloped faces)
        if by:
            if by == "vis":
                k = visnames.get(sol[1], sol[1] or "(none)")
            elif by == "ent":
                k = cls
            else:
                ms = sorted(set(s[0] for s in sides if drawn(s[0]) and not disp))
                k = ms[0] if len(ms) == 1 else (max(ms, key=lambda m: sum(1 for s in sides if s[0] == m)) if ms else "(no drawn face)")
            g = groups.setdefault(k, [0, 0, 0])
            g[0] += 1
            g[1] += drawn_here
            g[2] += sum(1 for s in sides if is_sky(s[0]))
    for sol in solids:
        take(sol, "world", "worldspawn")
    for cls, sols, _vis in ents:
        c["entities"] += 1
        if cls.startswith("prop_"):
            c["props"] += 1
            c["static_props"] += cls == "prop_static"
        if cls == "info_overlay":
            c["overlays"] += 1
        if sols and cls != "func_detail":
            c["models"] += 1
        for sol in sols:
            take(sol, "detail" if cls == "func_detail" else "ent", cls)
    c["planes"] = 2 * len(planes)
    c["vert_corners"] = len(vset)
    vert_range(c)
    c["faces"] = c["world"] + c["sky"] + c["detail"] + c["detail_sky"] + c["brush_ents"]
    c["groups"] = groups
    return c


def add(counts):
    t = {"file": "together"}
    for c in counts:
        for k, v in c.items():
            if isinstance(v, int):
                t[k] = t.get(k, 0) + v
    t["groups"] = {}
    t["planes_note"] = "planes added together count shared ones twice"
    if "verts_counted" in t:                   # (the range again from the summed count, not three rounded sums)
        t["verts_used"] = int(math.ceil(VERT_USED_MOST * t["verts_counted"]))
        t["verts"] = int(math.ceil(VERT_LUMP_MOST * t["verts_counted"]))
    return t


def over(c, key):
    lim = LIMITS[key]
    v = c[key] + (c.get("lightmap_cuts", 0) if key == "faces" else 0)
    return " OVER" if v > lim else ""


def line(c):
    """One line, for a build's output."""
    deep = " (+%s lightmap cuts)" % format(c["lightmap_cuts"], ",") if c.get("lightmap_cuts") else ""
    return ("budget: %s brushes, %s sides, faces %s world (+%s sky) + %s detail + %s brush entities = %s of 65,536%s%s, "
            "vertices %s counted, a compile up to about %s of 65,536%s, %s displacements, %s props, %s entities" % (
                format(c["brushes"], ","), format(c["sides"], ","), format(c["world"], ","), format(c["sky"] + c["detail_sky"], ","),
                format(c["detail"], ","), format(c["brush_ents"], ","), format(c["faces"], ","), deep, over(c, "faces"),
                format(c["verts_counted"], ","), format(c["verts"], ","), vert_flag(c),
                format(c["displacements"], ","), format(c["props"], ","), format(c["entities"], ",")))


def text_count(text, deep=False):
    """Count a VMF given as text (a build that has not written its file yet)."""
    import os
    import tempfile
    fd, tmp = tempfile.mkstemp(suffix=".vmf")
    try:
        with os.fdopen(fd, "w") as fh:
            fh.write(text)
        return count(tmp, deep=deep)
    finally:
        os.remove(tmp)


def report(c):
    def row(name, v, key=None, note=""):
        lim = LIMITS.get(key) if key else None
        tail = ""
        if lim:
            tail = "   of %s (%d%%)%s" % (format(lim, ","), round(100.0 * v / lim), " OVER" if v > lim else "")
            if key in OTHER_SOURCE and v > OTHER_SOURCE[key]:
                tail += "  (over other Source games' %s)" % format(OTHER_SOURCE[key], ",")
        print("  %-30s %9s%s%s" % (name, format(v, ","), tail, note))
    print(c["file"])
    row("brushes", c["brushes"], "brushes", "  (%s with a displaced face)" % format(c["disp_brushes"], ",") if c["disp_brushes"] else "")
    row("brush sides (as compiled)", c["sides"], "sides")
    row("planes (about)", c["planes"], "planes", "  (" + c["planes_note"] + ")" if c.get("planes_note") else "")
    row("drawn faces, all", c["faces"], "faces")
    row("  world (not sky)", c["world"])
    row("  world sky", c["sky"])
    row("  detail", c["detail"] + c["detail_sky"], note="  (%s sky)" % format(c["detail_sky"], ",") if c["detail_sky"] else "")
    row("  brush entities", c["brush_ents"])
    if c.get("lightmap_cuts"):
        row("  + lightmap cuts (about)", c["lightmap_cuts"], note="  -> %s" % format(c["faces"] + c["lightmap_cuts"], ","))
    row("vertices, counted in the VMF", c["verts_counted"], note="   (%s corners + %d%% of %s lightmap cut corners: the floor)" % (
        format(c["vert_corners"], ","), round(VERT_CUT_SHARE * 100), format(c["vert_cuts"], ",")))
    row("  a compile's lump, up to", c["verts"], "verts", "%s  (an estimate, x%.2f: City 18's compile; ours have come to x1.00)" % (
        " NEAR" if vert_flag(c) == " NEAR" else "", VERT_LUMP_MOST))
    row("  used by its faces, up to", c["verts_used"], note="   (an estimate, x%.2f: what must fit with vbsp++, which drops the rest; --bsp reads a real compile)" % VERT_USED_MOST)
    row("displacements", c["displacements"], "displacements")
    row("brush models", c["models"], "models")
    row("entities", c["entities"], "entities", "  (%s props, %s of them prop_static)" % (format(c["props"], ","), format(c["static_props"], ",")))
    row("overlays", c["overlays"], "overlays")


# a compiled map's lumps, as this report names them (the lump numbers, sizes and limits are map_compile.LIMITS: Garry's
# Mod's, as the owner's vrad++ prints them)
BSP_NAMES = {"vertexes": "vertices (the vertex lump)", "faces": "faces", "planes": "planes", "nodes": "nodes", "leaves": "leaves",
             "leaffaces": "leaf faces", "leafbrushes": "leaf brushes", "primindices": "t-junction list (primindices)",
             "brushes": "brushes", "brushsides": "brush sides", "texinfos": "texture infos", "dispinfos": "displacements",
             "overlays": "overlays", "edges": "edges", "surfedges": "surfedges", "entdata": "entity text, bytes"}


def bsp_count(path):
    """A COMPILED map's own counts: nothing here is an estimate. Each is the size of a lump of the file, read by
    map_viscluster.Bsp, and "used by a face" is counted from the face, surfedge and edge lumps (every vertex some face's
    edge names: what vbsp++ keeps when it drops the rest). Returns {"file", "version", "rows": [(name, count, limit)],
    "verts", "verts_used", "faces", "models", "entities"}."""
    import os
    import struct
    if not os.path.isfile(path):
        sys.exit("STOP: no such file: %s" % path)
    try:
        import map_compile
        import map_viscluster
    except ImportError as e:
        sys.exit("STOP: --bsp reads the map with map_viscluster.py, which needs numpy and scipy (pip install numpy scipy): %s" % e)
    b = map_viscluster.Bsp(path)
    c = {"file": path, "version": b.version, "rows": [(name, len(b.lump(k)) // size, lim) for name, k, size, lim in map_compile.LIMITS]}
    got = {name: v for name, v, _lim in c["rows"]}
    faces, edges, surf = b.lump(7), b.lump(12), b.lump(13)
    ev = struct.unpack("<%dH" % (len(edges) // 2), edges[:len(edges) // 2 * 2])
    se = struct.unpack("<%di" % (len(surf) // 4), surf[:len(surf) // 4 * 4])
    used = set()
    for k in range(got["faces"]):
        first, n = struct.unpack_from("<ih", faces, 56 * k + 4)
        for e in se[first:first + n]:
            used.add(ev[2 * e] if e >= 0 else ev[-2 * e + 1])
    c["verts"], c["verts_used"], c["faces"] = got["vertexes"], len(used), got["faces"]
    c["models"] = len(b.lump(14)) // 48
    c["entities"] = len(re.findall(rb"(?m)^\{", b.lump(0)))
    return c


def bsp_report(c):
    def row(name, v, lim=None, note=""):
        tail = "   of %s (%d%%)%s" % (format(lim, ","), round(100.0 * v / lim), " OVER" if v > lim else "") if lim else ""
        print("  %-30s %9s%s%s" % (name, format(v, ","), tail, note))
    print("%s   (a compiled map, BSP version %d: every count below is EXACT, read from its lumps)" % (c["file"], c["version"]))
    for name, v, lim in c["rows"]:
        row(BSP_NAMES.get(name, name), v, lim, "  NEAR" if name == "vertexes" and VERT_NEAR < v <= lim else "")
        if name == "vertexes":
            left = v - c["verts_used"]
            row("  used by a face", c["verts_used"], lim, "   (what must fit with vbsp++: it drops the rest when the lump is full, or always with -cullverts)")
            row("  left over", left, note="   (%d%% of the lump: corners no face uses any more)" % round(100.0 * left / v) if v else "")
    row("brush models", c["models"], LIMITS["models"])
    row("entities", c["entities"], note="   (as compiled: static props, details and overlays are no longer entities)")


def pair_report(v, b):
    """A VMF's count beside its own compile: the figures to write down in this file's notes."""
    n = max(v["verts_counted"], 1)
    print("this pair (when the BSP is this VMF's own compile, write it in map_budget.py's notes on the vertices):")
    print("  counted in the VMF %s (%s corners, %s lightmap cut corners); the compile's vertex lump %s: %.2f times; used by a face %s: %.2f times" % (
        format(v["verts_counted"], ","), format(v["vert_corners"], ","), format(v["vert_cuts"], ","),
        format(b["verts"], ","), b["verts"] / float(n), format(b["verts_used"], ","), b["verts_used"] / float(n)))
    out = [name for name, est, real in (("the lump", v["verts"], b["verts"]), ("the faces' use", v["verts_used"], b["verts_used"])) if real > est]
    low = b["verts_used"] < v["verts_counted"]
    print("  the range said: lump up to %s, used up to %s: %s" % (
        format(v["verts"], ","), format(v["verts_used"], ","),
        ("ABOVE the range on %s: raise VERT_LUMP_MOST or VERT_USED_MOST" % " and ".join(out)) if out else
        ("inside it" + (", though the faces use fewer than were counted" if low else ""))))


def synthetic_bsp(path, verts=10, faces=((0, 1, 2, 3), (2, 3, 4, 5, 6)), brushes=3, sides=20, planes=5, disps=1, overlays=2, models=1,
                  prims=4, entities=2):
    """Write a small made-up compiled map: a real header (VBSP, version 20, 64 lump entries, a revision) and lumps of
    known sizes. Its faces' edges name the given vertex numbers, so "used by a face" is known too. For the check."""
    import struct
    lumps = {k: b"" for k in range(64)}
    lumps[3] = b"".join(struct.pack("<3f", k, 0, 0) for k in range(verts))
    edges, surf, frec = [(0, 0)], [], b""                  # (edge 0 is never used: a surfedge of 0 has no sign)
    for n, ring in enumerate(faces):
        first = len(surf)
        for i, a in enumerate(ring):
            nxt = ring[(i + 1) % len(ring)]
            edges.append((a, nxt) if n % 2 == 0 else (nxt, a))
            surf.append(len(edges) - 1 if n % 2 == 0 else -(len(edges) - 1))   # (every other face names its edges backwards)
        frec += struct.pack("<HBBihhhh4BifiiiiiHHI", 0, 0, 1, first, len(ring), 0, -1, -1, 0, 0, 0, 0, -1, 0.0, 0, 0, 0, 0, n, 0, 0, 0)
    lumps[12] = b"".join(struct.pack("<2H", *e) for e in edges)
    lumps[13] = b"".join(struct.pack("<i", e) for e in surf)
    lumps[7] = frec
    for k, size, n in ((18, 12, brushes), (19, 8, sides), (1, 20, planes), (26, 176, disps), (45, 352, overlays), (14, 48, models), (39, 2, prims)):
        lumps[k] = b"\0" * (size * n)
    lumps[0] = ("".join('{\n"classname" "%s"\n}\n' % ("worldspawn" if k == 0 else "info_player_start") for k in range(entities))).encode() + b"\0"
    head, body, at = b"", b"", 8 + 16 * 64 + 4
    for k in range(64):
        head += struct.pack("<iii4s", at + len(body) if lumps[k] else 0, len(lumps[k]), 0, b"\0\0\0\0")
        body += lumps[k] + b"\0" * (-len(lumps[k]) % 4)
    with open(path, "wb") as fh:
        fh.write(struct.pack("<4si", b"VBSP", 20) + head + struct.pack("<i", 1) + body)


CHECK_VMF = """versioninfo
{
}
world
{
\t"id" "1"
\t"classname" "worldspawn"
\tsolid
\t{
\t\t"id" "2"
%s\t}
}
"""


def self_check():
    """The tool's own check (no compiler needed): --bsp against a made-up compiled map whose counts are known, and the
    vertex range and its warnings against the two compiles it comes from. Returns the problems found."""
    import contextlib
    import io
    import os
    import shutil
    import tempfile
    bad = []

    def want(what, got, exp):
        if got != exp:
            bad.append("%s: %r, expected %r" % (what, got, exp))

    def printed(fn, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            fn(*args)
        return out.getvalue()
    tmp = tempfile.mkdtemp()
    try:
        # 1. a compiled map of known sizes: 10 vertices of which two faces name 7, and so on
        path = os.path.join(tmp, "made_up.bsp")
        synthetic_bsp(path)
        b = bsp_count(path)
        got = {name: v for name, v, _lim in b["rows"]}
        for name, exp in (("vertexes", 10), ("faces", 2), ("brushes", 3), ("brushsides", 20), ("planes", 5), ("dispinfos", 1),
                          ("overlays", 2), ("primindices", 4), ("edges", 10), ("surfedges", 9)):
            want("--bsp " + name, got[name], exp)
        for key, exp in (("version", 20), ("verts", 10), ("verts_used", 7), ("faces", 2), ("models", 1), ("entities", 2)):
            want("--bsp " + key, b[key], exp)
        lines = printed(bsp_report, b).split("\n")
        want("--bsp says its counts are exact", "EXACT" in lines[0], True)
        want("--bsp vertices line, the first", " ".join(lines[1].split()[:8]), "vertices (the vertex lump) 10 of 65,536 (0%)")
        want("--bsp used line", " ".join(lines[2].split()[:8]), "used by a face 7 of 65,536 (0%)")
        want("--bsp left over line", " ".join(lines[3].split()[:3]), "left over 3")
        # a lump as full as City 18's is said to be near the limit
        synthetic_bsp(path, verts=60020, faces=((0, 1, 2),))
        want("--bsp marks a lump of 60,020 NEAR", "(92%)  NEAR" in printed(bsp_report, bsp_count(path)).split("\n")[1], True)
        # what is not a compiled map is refused
        with open(path, "wb") as fh:
            fh.write(b"nope" + b"\0" * 2000)
        try:
            bsp_count(path)
            bad.append("--bsp read a file that is not a Source map")
        except SystemExit as e:
            want("--bsp refuses what is not a Source map", "not a Source map" in str(e), True)
        # 2. the range. A cube: 8 corners counted
        cube = "".join('\t\tside\n\t\t{\n\t\t\t"id" "%d"\n\t\t\t"plane" "%s"\n\t\t\t"material" "CONCRETE/CONCRETEFLOOR001A"\n'
                       '\t\t\t"uaxis" "[%s 0] 0.25"\n\t\t\t"vaxis" "[%s 0] 0.25"\n\t\t\t"lightmapscale" "16"\n\t\t}\n' % (k + 3, pl, u, v)
                       for k, (pl, u, v) in enumerate((
                           ("(0 64 64) (64 64 64) (64 0 64)", "1 0 0", "0 -1 0"), ("(0 0 0) (64 0 0) (64 64 0)", "1 0 0", "0 -1 0"),
                           ("(0 64 64) (0 0 64) (0 0 0)", "0 1 0", "0 0 -1"), ("(64 64 0) (64 0 0) (64 0 64)", "0 1 0", "0 0 -1"),
                           ("(64 64 64) (0 64 64) (0 64 0)", "1 0 0", "0 0 -1"), ("(64 0 0) (0 0 0) (0 0 64)", "1 0 0", "0 0 -1"))))
        c = text_count(CHECK_VMF % cube)
        want("a cube's corners", c["vert_corners"], 8)
        want("a cube's counted vertices", c["verts_counted"], 8 + int(VERT_CUT_SHARE * c["vert_cuts"]))
        want("a cube's range", (c["verts_used"], c["verts"]),
             (int(math.ceil(VERT_USED_MOST * c["verts_counted"])), int(math.ceil(VERT_LUMP_MOST * c["verts_counted"]))))
        want("a cube is not flagged", vert_flag(c), "")
        want("a cube's line names both figures", "vertices %d counted, a compile up to about %d of 65,536," % (c["verts_counted"], c["verts"]) in line(c), True)
        want("a cube's report marks the estimates", printed(report, c).count("(an estimate"), 2)
        # City 18 as this tool counted it (about 38,900: 37,600 corners) compiled to a lump of 60,020 with 45,836 used
        city = vert_range(dict(c, vert_corners=37600, vert_cuts=2166))
        want("City 18's count", city["verts_counted"], 38899)
        want("City 18's lump (60,020) is inside the range", city["verts_counted"] <= 60020 <= city["verts"], True)
        want("City 18's used vertices (45,836) are inside the range", city["verts_counted"] <= 45836 <= city["verts_used"], True)
        want("City 18 is flagged", vert_flag(city), " NEAR")
        want("City 18's line says so", "of 65,536 NEAR," in line(city), True)
        # the ring's test map (50,570 corners, 34,045 cut corners) stopped vbsp at 70,769
        ring = vert_range(dict(c, vert_corners=50570, vert_cuts=34045))
        want("the ring's test map is inside the range", ring["verts_counted"] * 0.99 <= 70769 <= ring["verts"], True)
        want("the ring's test map is flagged", vert_flag(ring), " OVER")
        # a map past the limit by the upper figure is OVER, though its count alone would fit
        edge = vert_range(dict(c, vert_corners=42300, vert_cuts=0))
        want("42,300 counted is OVER", (edge["verts_counted"] < LIMITS["verts"], vert_flag(edge), over(edge, "verts")), (True, " OVER", " OVER"))
        # several files together: the range of the sum
        both = add([city, city])
        want("two files together", (both["verts_counted"], both["verts"]), (2 * 38899, int(math.ceil(VERT_LUMP_MOST * 2 * 38899))))
        # a VMF beside its compile
        synthetic_bsp(path, verts=60020, faces=((0, 1, 2),))
        said = printed(pair_report, city, dict(bsp_count(path), verts_used=45836))
        want("the pair line", "vertex lump 60,020: 1.54 times; used by a face 45,836: 1.18 times" in said and "inside it" in said, True)
        said = printed(pair_report, city, dict(bsp_count(path), verts=64000, verts_used=45836))
        want("a compile above the range is said to be", "ABOVE the range on the lump" in said, True)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("vmf", nargs="*")
    ap.add_argument("--bsp", action="append", default=[], metavar="FILE.bsp",
                    help="a COMPILED map: print its own counts against the limits (exact, vertices first); with one VMF, also how the count stood to it")
    ap.add_argument("--check", action="store_true", help="the tool's own check: --bsp on a made-up compiled map, and the vertex range")
    ap.add_argument("--line", action="store_true", help="one line a file")
    ap.add_argument("--deep", action="store_true", help="also estimate the faces vbsp cuts for lightmaps (needs the vertices_plus blocks)")
    ap.add_argument("--luxels", type=int, default=31, help="with --deep: the most luxels a face's lightmap may have a side (31; Garry's Mod's may be 127)")
    ap.add_argument("--by", choices=["vis", "mat", "ent"], help="where the brushes and drawn faces go")
    ap.add_argument("--top", type=int, default=25)
    a = ap.parse_args()
    if a.check:
        bad = self_check()
        for b in bad:
            print("  FAIL " + b)
        print("map_budget check: %s" % ("%d problems" % len(bad) if bad else "passed"))
        sys.exit(1 if bad else 0)
    if not a.vmf and not a.bsp:
        ap.error("give a VMF, --bsp FILE.bsp, or both")
    counts = []
    for p in a.vmf:
        c = count(p, deep=a.deep, by=a.by, luxels=a.luxels)
        counts.append(c)
        if a.line:
            print("%s: %s" % (p, line(c)))
            continue
        report(c)
        if a.by:
            print("  %-60s %8s %8s %8s" % ("by " + {"vis": "visgroup", "mat": "material", "ent": "class"}[a.by], "brushes", "faces", "sky"))
            for k, (b, f, s) in sorted(c["groups"].items(), key=lambda x: -x[1][1])[:a.top]:
                print("  %-60s %8s %8s %8s" % (k[:60], format(b, ","), format(f, ","), format(s, ",")))
    if len(counts) > 1:
        t = add(counts)
        if a.line:
            print("together: " + line(t))
        else:
            report(t)
    bsps = [bsp_count(p) for p in a.bsp]
    for b in bsps:
        if a.line:
            print("%s: compiled (exact): vertices %s of 65,536 (%s used by a face), faces %s of 65,536" % (
                b["file"], format(b["verts"], ","), format(b["verts_used"], ","), format(b["faces"], ",")))
        else:
            bsp_report(b)
    if len(counts) == 1 and len(bsps) == 1:
        pair_report(counts[0], bsps[0])


if __name__ == "__main__":
    main()
