"""Room to walk (the owner, 22 November, after walking the canal ring: "MAKE A CHECK TO CHECK FOR PLAYER ROOM TO WALK":
a table on a gallery with no way past, a shack with no room before its door, stairs into walls).

Reads a VMF and lays every floor a player could stand on on a grid of 16: the top of every box brush of the world or of
a func_detail or func_brush, where a player's body (32 across, 72 high, or 36 crouched) fits over it among the brushes
and the solid props (each prop's real size, from map_assets, turned with it); the top of every sloped brush where it is
no steeper than a player can stand on; and displaced ground (a forest's floor, the canal's mud, a cave's rock) where its
skin really is, standing only where the skin's normal has a z of 0.7 or more (Source's limit), the steeper skin a wall.
Then it walks from the largest stretch of
floor the way a player can: a step of 18, a jump of 44, any drop, along ladders (func_useableladder) and on lifts (a
func_door platform that rides up or down: its foot's floor and the floor where it stops are joined). What it reports:

  - every place the map says people go that a player cannot reach: path nodes (info_node), the game's named spots
    (info_target named lc_...), both sides of every door that opens (prop_door_rotating), the front of every button;
  - every solid prop that cuts a walk in two: with the prop gone the floor round it is one, with it there it is two.

    python3 map_walk.py FILE.vmf [...]

map_build.py runs it on every piece it writes (a PROBLEM fails the build).
"""

import math
import re
import sys
from collections import deque

import map_stairs

CELL = 16
BODY, HIGH, CROUCH, STEP, JUMP = 16, 72, 36, 18, 44     # (half a body across; standing; crouched; a step; a jump)
SOLID_PROPS = ("prop_static", "prop_dynamic", "prop_dynamic_override", "prop_physics", "prop_physics_override", "prop_physics_multiplayer")
ARCHES = ("props_mining/struts_tunnel",)     # (Episode Two's timber sets: two posts and a cap round a mine tunnel; map_build's ways skip them too)


def ents_of(text):
    for m in re.finditer(r'\nentity\n\{\n(.*?)\n\}(?=\n)', text, re.S):
        e = m.group(1)
        head = e.split("\n\tsolid\n")[0].split("\n\tconnections\n")[0].split("\n\teditor\n")[0]
        kv = dict(re.findall(r'^\t"([^"]+)" "([^"]*)"$', head, re.M))
        yield kv, e


def num3(s):
    try:
        v = [float(c) for c in s.split()]
        return v if len(v) == 3 else None
    except (ValueError, AttributeError):
        return None


def prop_boxes(text):
    """The solid props as boxes: (box, model, origin)."""
    import map_assets
    out = []
    for kv, _ in ents_of(text):
        cls = kv.get("classname", "")
        if cls not in SOLID_PROPS or kv.get("solid", "6") == "0":
            continue
        if cls.startswith("prop_physics") and int(kv.get("spawnflags", "0") or 0) & 4:
            continue      # (debris: players walk through it)
        o, a, model = num3(kv.get("origin", "")), num3(kv.get("angles", "0 0 0")) or [0, 0, 0], kv.get("model", "")
        if any(k in model.lower() for k in ARCHES):
            continue      # (an arch over the way, its middle open: its box would shut the tunnel it stands in)
        bb = map_assets.size(model.lower()) if model else None
        if not o or not bb:
            continue
        if abs(a[0]) > 30 or abs(a[2]) > 30:
            continue      # (laid down or tipped: its box turned is not worth guessing)
        yaw = math.radians(a[1])
        cs, sn = math.cos(yaw), math.sin(yaw)
        xs, ys = [], []
        for x in (bb[0], bb[3]):
            for y in (bb[1], bb[4]):
                xs.append(o[0] + x * cs - y * sn)
                ys.append(o[1] + x * sn + y * cs)
        box = (min(xs), min(ys), o[2] + bb[2], max(xs), max(ys), o[2] + bb[5])
        if box[5] - box[2] < 12 or (box[3] - box[0] < 12 and box[4] - box[1] < 12):
            continue      # (small things are stepped over or pushed aside)
        out.append((box, model, o))
    return out


class Floors:
    def __init__(self, boxes, props, mud=(), slopes=(), skins=None):
        self.skins = skins or {}     # (i, j) -> [(lowest z, highest z)] of the displaced skin over that square
        self.boxes = boxes
        self.props = [p[0] for p in props]
        self.solid = boxes + self.props
        self.grid = map_stairs.Grid(self.solid, 128)
        self.cells = {}     # (i, j) -> sorted list of (floor z, headroom kind 'stand' or 'crouch')
        for b in list(boxes) + [(m[0], m[1], m[2], m[3], m[4], m[5] - 3) for m in mud]:
            if b[3] - b[0] < 8 or b[4] - b[1] < 8:
                continue      # (too thin to stand on: a rail, a bar)
            z = b[5]
            for i in range(int(math.floor(b[0] / CELL)), int(math.ceil(b[3] / CELL))):
                for j in range(int(math.floor(b[1] / CELL)), int(math.ceil(b[4] / CELL))):
                    cx, cy = (i + 0.5) * CELL, (j + 0.5) * CELL
                    if not (b[0] <= cx <= b[3] and b[1] <= cy <= b[4]):
                        continue
                    self.cells.setdefault((i, j), set()).add(z)
        for c, z in slopes:
            self.cells.setdefault(c, set()).add(z)
        self.room = {}
        for c, zs in self.cells.items():
            ok = []
            for z in sorted(zs):
                k = self.fits(c, z)
                if k:
                    ok.append((z, k))
            if ok:
                self.room[c] = ok

    def fits(self, c, z, skip=None):
        """Does a body stand ('stand') or crouch ('crouch') on floor z at cell c? None if not."""
        cx, cy = (c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL
        r = (cx - BODY, cy - BODY, z, cx + BODY, cy + BODY, z + HIGH)
        low = HIGH
        for i in self.grid.near(r):
            b = self.solid[i]
            if skip is not None and b == skip:
                continue
            if b[5] <= z + STEP or b[2] >= z + HIGH:
                continue
            if b[0] < r[3] - 0.5 and b[3] > r[0] + 0.5 and b[1] < r[4] - 0.5 and b[4] > r[1] + 0.5:
                if b[2] <= z + 1:
                    return None      # (something standing here, taller than a step)
                low = min(low, b[2] - z)
        for lo, hi in self.skins.get(c, ()):
            if hi <= z + STEP or lo >= z + HIGH:
                continue
            if lo <= z + STEP:
                return None      # (displaced ground rising here, taller than a step: a bank, a rock face, or this floor is under it)
            low = min(low, lo - z)
        return "stand" if low >= HIGH else "crouch" if low >= CROUCH else None

    def moves(self, c, z):
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di or dj:
                    n = (c[0] + di, c[1] + dj)
                    for z2, _ in self.room.get(n, ()):
                        if z2 - z <= JUMP and z - z2 <= 2048:
                            yield n, z2


def walk(fl, starts, ladders):
    seen = set(starts)
    todo = deque(starts)
    lad = {}
    for a, b in ladders:
        lad.setdefault(a, []).append(b)
        lad.setdefault(b, []).append(a)
    while todo:
        c, z = todo.popleft()
        for n in list(fl.moves(c, z)) + lad.get((c, z), []):
            if n not in seen:
                seen.add(n)
                todo.append(n)
    return seen


def biggest(fl, ladders):
    """The biggest stretch a player can walk round from any one place (all it can reach from there). Every place is
    walked once: a walk stops where an earlier one went and notes which, and what a place reaches is its own walk and
    every earlier one it ran into, so a high place that drops into the whole map (a roof, a sky's top: the canal ring's
    backdrop has many) does not walk the whole map again. Exact, whatever order the places come in."""
    lad = {}
    for a, b in ladders:
        lad.setdefault(a, []).append(b)
        lad.setdefault(b, []).append(a)
    part_of, parts, into = {}, [], []
    for s in sorted(((c, z) for c, zs in fl.room.items() for z, _ in zs), key=lambda st: (-st[1], st[0])):
        if s in part_of:
            continue
        k = len(parts)
        own, hit, todo = {s}, set(), deque([s])
        part_of[s] = k
        while todo:
            c, z = todo.popleft()
            for n in list(fl.moves(c, z)) + lad.get((c, z), []):
                j = part_of.get(n)
                if j is None:
                    part_of[n] = k
                    own.add(n)
                    todo.append(n)
                elif j != k:
                    hit.add(j)
        parts.append(own)
        into.append(hit)
    best, size = (), -1
    for k in range(len(parts)):
        reach, stack = {k}, [k]
        while stack:
            for j in into[stack.pop()]:
                if j not in reach:
                    reach.add(j)
                    stack.append(j)
        n = sum(len(parts[i]) for i in reach)
        if n > size:
            best, size = reach, n
    return set().union(*(parts[i] for i in best))


def nearest(fl, p, reach=40, up=24, down=96):
    """The floor states (cell, z) a point stands over: within `reach` across, its floor between `down` under and `up` over."""
    out = []
    i0, j0 = int(math.floor(p[0] / CELL)), int(math.floor(p[1] / CELL))
    r = int(math.ceil(reach / CELL))
    for i in range(i0 - r, i0 + r + 1):
        for j in range(j0 - r, j0 + r + 1):
            for z, _ in fl.room.get((i, j), ()):
                if p[2] - down <= z <= p[2] + up:
                    out.append(((i, j), z))
    return out


STAND_Z = 0.70      # (Source: a surface whose normal's z is under this cannot be stood on; a player slides off it)


def _tri_ground(t, out_n, floors, skins):
    """One triangle of a displaced skin: where it can be stood on, the floor under each 16 square's middle; where it is
    too steep (or a wall, or a roof), the heights it spans over every square it crosses."""
    a, b, c = t
    u, w = (b[0] - a[0], b[1] - a[1], b[2] - a[2]), (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
    ln = (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** 0.5
    if ln < 1e-9:
        return
    if out_n is not None:      # (the way the flat face looks is the skin's outside)
        if n[0] * out_n[0] + n[1] * out_n[1] + n[2] * out_n[2] < 0:
            n = (-n[0], -n[1], -n[2])
    elif n[2] < 0:
        n = (-n[0], -n[1], -n[2])
    if n[2] / ln >= STAND_Z:
        x1, x2 = min(a[0], b[0], c[0]), max(a[0], b[0], c[0])
        y1, y2 = min(a[1], b[1], c[1]), max(a[1], b[1], c[1])
        den = u[0] * w[1] - u[1] * w[0]
        for i in range(int(math.floor(x1 / CELL)), int(math.ceil(x2 / CELL))):
            for j in range(int(math.floor(y1 / CELL)), int(math.ceil(y2 / CELL))):
                px, py = (i + 0.5) * CELL - a[0], (j + 0.5) * CELL - a[1]
                s = (px * w[1] - py * w[0]) / den
                r = (u[0] * py - u[1] * px) / den
                if s < -1e-6 or r < -1e-6 or s + r > 1 + 1e-6:
                    continue
                z = round(a[2] + u[2] * s + w[2] * r, 1)
                floors.append(((i, j), z))
                skins.setdefault((i, j), []).append((z, z))
        return
    m = max(1, int(math.ceil(max(max(abs(v) for v in u), max(abs(v) for v in w), max(abs(u[k] - w[k]) for k in range(3))) / 8.0)))
    seen = {}
    for i in range(m + 1):
        for j in range(m + 1 - i):
            x, y, z = (a[k] + u[k] * i / m + w[k] * j / m for k in range(3))
            cell = (int(math.floor(x / CELL)), int(math.floor(y / CELL)))
            lo, hi = seen.get(cell, (z, z))
            seen[cell] = (min(lo, z), max(hi, z))
    for cell, span in seen.items():
        skins.setdefault(cell, []).append(span)


def disp_ground(text):
    """The displaced ground (world brushes with a dispinfo: the canal's mud, a forest's floor, a cave's rock), where its
    skin really is (map_stairs.disp_sides, which needs map_view and so numpy): (floors, skins, boxes). floors:
    [(cell, z)] where the skin can be stood on. skins: cell -> [(lowest, highest)] of all the skin over that square, a
    wall to a body where it rises past a step. boxes: the base brush's box for a skin that could not be worked out,
    as the walk took every displaced brush before 5 December (its top a floor, never a wall)."""
    floors, skins, boxes = [], {}, []
    w0 = text.find("\nworld\n")
    if w0 < 0:
        return floors, skins, boxes
    try:
        import map_view as view
    except ImportError:
        view = None
    w1 = text.find("\nentity\n", w0)
    for m in map_stairs.SOLID.finditer(text[w0:w1 if w1 > 0 else len(text)]):
        body = m.group(3)
        if "dispinfo" not in body:
            continue
        sides = map_stairs.disp_sides(view, m.group(0)) if view else None
        if not sides:
            pts = [tuple(float(c) for c in g.split()) for pm in map_stairs.PLANE.finditer(body) for g in pm.groups()]
            if pts:
                boxes.append(tuple(min(p[k] for p in pts) for k in range(3)) + tuple(max(p[k] for p in pts) for k in range(3)))
            continue
        for quads, out_n in sides:
            n = max(1, int(round(len(quads) ** 0.5)))
            for k, q in enumerate(quads):
                # (the game cuts each square of the grid in two along a diagonal that turns from one square to the next)
                if (k // n + k % n) % 2 == 0:
                    tris = ((q[0], q[1], q[2]), (q[0], q[2], q[3]))
                else:
                    tris = ((q[0], q[1], q[3]), (q[1], q[2], q[3]))
                for t in tris:
                    _tri_ground(t, out_n, floors, skins)
    for cell, spans in skins.items():      # (one span where they meet or lie within a step of each other)
        spans.sort()
        merged = [spans[0]]
        for lo, hi in spans[1:]:
            if lo <= merged[-1][1] + STEP:
                merged[-1] = (merged[-1][0], max(merged[-1][1], hi))
            else:
                merged.append((lo, hi))
        skins[cell] = merged
    return floors, skins, boxes


def slope_floors(text):
    """Floors on brushes that are not boxes (the canal's banks, ramps, slabs): for each 16 square under one, the height of
    its top there, if that top is no steeper than a player can walk (45 degrees). [(cell, z)]."""
    def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
    def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    out = []
    chunks = []
    w0 = text.find("\nworld\n")
    w1 = text.find("\nentity\n", w0)
    chunks.append(text[w0:w1 if w1 > 0 else len(text)])
    for kv, e in ents_of(text):
        if kv.get("classname") in map_stairs.BLOCKING_ENTITIES:
            chunks.append("\n" + e)
    for chunk in chunks:
        for m in map_stairs.SOLID.finditer(chunk):
            body = m.group(3)
            if "dispinfo" in body:
                continue
            mats = [x.lower() for x in re.findall(r'"material" "([^"]+)"', body)]
            if any(any(w in x for w in map_stairs.NOT_SOLID) for x in mats):
                continue
            planes, pts = [], []
            for pm in map_stairs.PLANE.finditer(body):
                a, b, c = [tuple(float(x) for x in g.split()) for g in pm.groups()]
                pts += [a, b, c]
                n = cross(sub(c, a), sub(b, a))
                ln = (n[0] ** 2 + n[1] ** 2 + n[2] ** 2) ** 0.5
                if ln < 1e-9:
                    break
                n = (n[0] / ln, n[1] / ln, n[2] / ln)
                planes.append((n, n[0] * a[0] + n[1] * a[1] + n[2] * a[2]))
            ups = [(n, d) for n, d in planes if n[2] > 0.05]
            if not ups or all(abs(n[2]) > 0.999 or abs(n[2]) < 0.001 for n, d in planes):
                continue      # (a box: its top is counted already)
            if not any(0.05 < n[2] < 0.999 for n, d in ups):
                continue
            vs = [tuple(float(c) for c in v.split()) for v in re.findall(r'"v" "([-\d.e ]+)"', body)] or pts
            x1, y1, x2, y2 = min(v[0] for v in vs), min(v[1] for v in vs), max(v[0] for v in vs), max(v[1] for v in vs)
            for i in range(int(math.floor(x1 / CELL)), int(math.ceil(x2 / CELL))):
                for j in range(int(math.floor(y1 / CELL)), int(math.ceil(y2 / CELL))):
                    cx, cy = (i + 0.5) * CELL, (j + 0.5) * CELL
                    if any(n[0] * cx + n[1] * cy + n[2] * 0 > d + 1e6 for n, d in planes):
                        continue
                    best = None
                    for n, d in ups:
                        z = (d - n[0] * cx - n[1] * cy) / n[2]
                        if best is None or z < best[0]:
                            best = (z, n)
                    if best is None or best[1][2] < 0.70:
                        continue
                    z = best[0]
                    # inside the solid's outline at that height? every side plane must hold the point
                    if all(n[0] * cx + n[1] * cy + n[2] * (z - 0.5) <= d + 0.5 for n, d in planes):
                        out.append(((i, j), round(z, 1)))
    return out


NOT_SOLID = ("tools/toolstrigger", "tools/toolshint", "tools/toolsskip", "tools/toolsareaportal", "tools/toolsskybox",
             "tools/toolsfog", "tools/toolsblocklight", "tools/toolsoccluder", "tools/toolsinvisibleladder", "tools/toolsblack")


def ladder_feet(text, ents):
    """A ladder whose ends a player cannot stand at: the game says "funcladder with blocked bottom point ... stuck in"
    (the owner's log, 25 November: a canal bank buried two ladders' feet). A player's box (32 across, 72 tall) at each
    end must be clear of every brush. Gives [((x, y, z), message)]."""
    import map_propkit
    ends = []
    for kv, _ in ents:
        if kv.get("classname") == "func_useableladder":
            for key in ("point0", "point1"):
                p = num3(kv.get(key, ""))
                if p:
                    ends.append((key, p))
    if not ends:
        return []
    solids = []
    for faces, cls in map_propkit.read_solids(text, ("worldspawn", "func_detail", "func_brush")):
        if all(m in NOT_SOLID for _, m in faces):
            continue
        solids.append(map_propkit.Solid(faces))
    out = []
    for key, p in ends:
        pts = [(p[0] + dx, p[1] + dy, p[2] + dz) for dx in (-16, 0, 16) for dy in (-16, 0, 16) for dz in (0, 36, 72)]      # (touching counts: Source calls a box that touches a brush stuck)
        for sd in solids:
            if sd.lo[0] > p[0] + 16 or sd.hi[0] < p[0] - 16 or sd.lo[1] > p[1] + 16 or sd.hi[1] < p[1] - 16 or sd.lo[2] > p[2] + 72 or sd.hi[2] < p[2]:
                continue
            if any(sd.inside(q, -0.05) for q in pts):
                out.append((p, "a ladder's %s at (%d %d %d) is inside a brush: no room for a player there" % (
                    "foot" if key == "point0" else "top", p[0], p[1], p[2])))
                break
    return out


def check_text(text, limit=12, where=None, start=None, also=()):
    boxes = map_stairs.boxes_of(text)
    props = prop_boxes(text)
    ground, skins, mud = disp_ground(text)
    fl = Floors(boxes, props, mud, slope_floors(text) + ground, skins)
    if not fl.room:
        return []
    ents = list(ents_of(text))
    ladders = []
    for kv, _ in ents:
        if kv.get("classname") == "func_useableladder":
            p0, p1 = num3(kv.get("point0", "")), num3(kv.get("point1", ""))
            if p0 and p1:
                lo, hi = (p0, p1) if p0[2] < p1[2] else (p1, p0)
                a = nearest(fl, lo, reach=48, up=40, down=64)
                b = nearest(fl, (hi[0], hi[1], hi[2] + 24), reach=64, up=64, down=96)
                for x in a[:4]:
                    for y in b[:6]:
                        ladders.append((x, y))
    problems_ladders = ladder_feet(text, ents)
    # lifts: a func_door that rides up or down (a flat platform moving at least 64, more than twice its own height) joins
    # the floor round its foot to the floor round where it stops, as a ladder does (the freight lift's dock)
    for kv, e in ents:
        if kv.get("classname") != "func_door" or "\tsolid\n" not in e:
            continue
        md = num3(kv.get("movedir", ""))
        if not md or abs(abs(md[0]) - 90) > 1:
            continue
        pts = [tuple(float(c) for c in g.split()) for pm in map_stairs.PLANE.finditer(e) for g in pm.groups()]
        if not pts:
            continue
        x1, y1, z1 = (min(p[k] for p in pts) for k in range(3))
        x2, y2, z2 = (max(p[k] for p in pts) for k in range(3))
        try:
            travel = (z2 - z1) - float(kv.get("lip", "0") or 0)
        except ValueError:
            continue
        if travel < 64 or z2 - z1 > travel / 2 or x2 - x1 < 64 or y2 - y1 < 64:
            continue
        lo = z1 if md[0] < 0 else z1 - travel          # (movedir -90: up from where it is drawn; 90: down)
        mid, reach = ((x1 + x2) / 2, (y1 + y2) / 2), max(x2 - x1, y2 - y1) / 2 + 48
        a = nearest(fl, (mid[0], mid[1], lo + 8), reach=reach, up=24, down=32)
        b = nearest(fl, (mid[0], mid[1], lo + travel + 8), reach=reach, up=24, down=32)
        for x in a[:8]:
            for y in b[:8]:
                ladders.append((x, y))
    # where people go
    targets = []
    for kv, _ in ents:
        cls, name = kv.get("classname", ""), kv.get("targetname", "")
        o = num3(kv.get("origin", ""))
        if not o:
            continue
        if cls == "info_player_start" and not start:
            start = o
        elif cls == "info_target" and name.startswith("lc_"):
            targets.append(("the game's spot %s" % name, (o[0], o[1], o[2]), "spot"))
        elif cls == "prop_door_rotating":
            yaw = math.radians((num3(kv.get("angles", "0 0 0")) or [0, 0, 0])[1])
            ax, ay = math.cos(yaw), math.sin(yaw)          # (the leaf runs to its left: its middle is 24 along that)
            mx, my = o[0] - ay * 24, o[1] + ax * 24
            for s in (1, -1):
                targets.append(("a side of the door%s" % (" " + name if name else ""), (mx + s * ax * 40, my + s * ay * 40, o[2] - 55), "door"))
        elif cls == "prop_dynamic" and "button" in kv.get("model", "").lower():
            yaw = math.radians((num3(kv.get("angles", "0 0 0")) or [0, 0, 0])[1])
            targets.append(("the front of the button %s" % (name or kv.get("model")), (o[0] + math.cos(yaw) * 36, o[1] + math.sin(yaw) * 36, o[2] - 30), "button"))
    # the start: the spawn or one given; else the biggest stretch of floor a player can walk round
    starts = nearest(fl, start, reach=48, down=128) if start else []
    for p in also:      # (more places to walk from: the far side of ground this walk cannot read, as a forest's displaced ground)
        starts = starts + nearest(fl, p, reach=48, down=128) if starts else starts
    if starts:
        seen = walk(fl, starts, ladders)
    else:
        seen = biggest(fl, ladders)
    movers = []      # (lifts, platforms, doors that slide: a spot beside one is reached by riding it, which this walk cannot)
    for kv, e in ents:
        if kv.get("classname") in ("func_door", "func_movelinear", "func_tracktrain", "func_train") and "\tsolid\n" in e:
            pts = [tuple(float(c) for c in g.split()) for pm in map_stairs.PLANE.finditer(e) for g in pm.groups()]
            if pts:
                movers.append((min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts)))
    problems = ["walk: " + ((where(p[0], p[1]) + ": ") if where else "") + msg for p, msg in problems_ladders][:limit]
    for label, p, kind in targets:
        if any(r[0] - 160 <= p[0] <= r[2] + 160 and r[1] - 160 <= p[1] <= r[3] + 160 for r in movers):
            continue
        at = nearest(fl, p, up=8 if kind == "spot" else 24, down=24 if kind == "spot" else 96)
        if not at:
            if kind == "spot":
                continue      # (a spot not standing on a floor: a light's aim, a thing on a table)
            msg = "%s at (%d %d %d) has no floor a player fits on before it" % (label, p[0], p[1], p[2])
        elif not any(s in seen for s in at):
            msg = "%s at (%d %d %d) cannot be walked to (no way in a player fits through)" % (label, p[0], p[1], p[2])
        else:
            continue
        problems.append("walk: " + ((where(p[0], p[1]) + ": ") if where else "") + msg)
        if len(problems) >= limit:
            return problems
    # props that cut a walk in two
    for box, model, o in props:
        z = box[2]
        c0 = (int(math.floor(o[0] / CELL)), int(math.floor(o[1] / CELL)))
        win = 12
        local = {}
        for i in range(c0[0] - win, c0[0] + win + 1):
            for j in range(c0[1] - win, c0[1] + win + 1):
                for fz, _ in fl.room.get((i, j), ()):
                    if abs(fz - z) <= 4:
                        local[(i, j)] = fz
        if len(local) < 20:
            continue
        free = {}
        for c, fz in local.items():
            if fl.fits(c, fz, skip=box):
                free[c] = fz

        def parts(cells):
            left, n = set(cells), 0
            sizes = []
            while left:
                q = [left.pop()]
                size = 1
                while q:
                    a = q.pop()
                    for di in (-1, 0, 1):
                        for dj in (-1, 0, 1):
                            b = (a[0] + di, a[1] + dj)
                            if b in left:
                                left.discard(b)
                                q.append(b)
                                size += 1
                sizes.append(size)
            return [s for s in sizes if s >= 6]
        with_it = [c for c in free if c in fl.room and any(abs(z2 - free[c]) <= 4 for z2, _ in fl.room[c])]
        a, b = len(parts(free)), len(parts(with_it))
        if b > a:
            problems.append("walk: " + ((where(o[0], o[1]) + ": ") if where else "") + "%s at (%d %d %d) cuts a walk in two: no room for a player past it" % (
                model.rsplit("/", 1)[-1], o[0], o[1], o[2]))
            if len(problems) >= limit:
                break
    return problems


def _check_map(brushes, spawn=(8, 8, 8)):
    """A made-up VMF for the check: box brushes (x1 y1 z1 x2 y2 z2), each with nothing more or with its top face
    displaced: (power, the height added at grid point i j, each point's offset up, the face's elevation)."""
    out = ['versioninfo\n{\n}\nworld\n{\n\t"id" "1"\n\t"classname" "worldspawn"']
    for k, (box, disp) in enumerate(brushes):
        x1, y1, z1, x2, y2, z2 = box
        planes = ["(%d %d %d) (%d %d %d) (%d %d %d)" % v for v in (
            (x1, y2, z2, x2, y2, z2, x2, y1, z2), (x1, y1, z1, x2, y1, z1, x2, y2, z1), (x1, y2, z2, x1, y1, z2, x1, y1, z1),
            (x2, y2, z1, x2, y1, z1, x2, y1, z2), (x2, y2, z2, x1, y2, z2, x1, y2, z1), (x2, y1, z1, x1, y1, z1, x1, y1, z2))]
        out.append('\tsolid\n\t{\n\t\t"id" "%d"' % (k + 2))
        for n, pl in enumerate(planes):
            out.append('\t\tside\n\t\t{\n\t\t\t"id" "%d"\n\t\t\t"plane" "%s"\n\t\t\t"material" "DEV/DEV_MEASUREGENERIC01"' % (k * 6 + n + 1, pl))
            if n == 0 and disp:
                power, high, off, elev = disp
                g = 2 ** power + 1
                out.append('\t\t\tdispinfo\n\t\t\t{\n\t\t\t\t"power" "%d"\n\t\t\t\t"startposition" "[%d %d %d]"\n\t\t\t\t"elevation" "%g"' % (power, x1, y1, z2, elev))
                for name, cell in (("normals", lambda i, j: "0 0 1"), ("distances", lambda i, j: "%g" % high(i, j)), ("offsets", lambda i, j: "0 0 %g" % off)):
                    out.append("\t\t\t\t%s\n\t\t\t\t{" % name)
                    out += ['\t\t\t\t\t"row%d" "%s"' % (i, " ".join(cell(i, j) for j in range(g))) for i in range(g)]
                    out.append("\t\t\t\t}")
                out.append("\t\t\t}")
            out.append("\t\t}")
        out.append("\t}")
    out.append('}\nentity\n{\n\t"id" "900"\n\t"classname" "info_player_start"\n\t"origin" "%d %d %d"\n}\n' % spawn)
    return "\n".join(out)


def self_check():
    """Proves the walk on made-up floors of known shape (no map needed): a flat brush as ever, displaced ground stood on
    where its skin really is, a displaced bank too steep to stand on a wall. Gives the list of what failed."""
    bad = []

    def ok(cond, what, got=None):
        if not cond:
            bad.append(what + ("" if got is None else " (got %s)" % (got,)))

    def floors(text):
        ground, skins, mud = disp_ground(text)
        return Floors(map_stairs.boxes_of(text), prop_boxes(text), mud, slope_floors(text) + ground, skins), ground, skins, mud

    def reach(fl, p):
        return walk(fl, nearest(fl, p, reach=24, up=8, down=24), [])

    def at(fl, x, y):
        return fl.room.get((int(math.floor(x / CELL)), int(math.floor(y / CELL))), [])

    flat = ((0, 0, -16, 256, 256, 0), None)
    # 1. a flat brush with no dispinfo: as ever
    fl, ground, skins, mud = floors(_check_map([flat]))
    ok(not ground and not skins and not mud, "a map with no displacement has no displaced ground", (len(ground), len(skins), len(mud)))
    ok(at(fl, 120, 120) == [(0, "stand")] and len(fl.room) == 256, "a flat brush is a floor at its top, every 16 square of it", (at(fl, 120, 120), len(fl.room)))
    ok(len(reach(fl, (8, 8, 8))) == 256, "and all of it is walked", len(reach(fl, (8, 8, 8))))
    # 2. beside it, ground displaced into a gentle ramp across its diagonal: 1 up for every 4 along x and along y
    ramp = ((256, 0, -16, 512, 256, 0), (3, lambda i, j: 8.0 * (i + j), 0, 0))
    fl, ground, skins, mud = floors(_check_map([flat, ramp]))
    want = lambda x, y: 0.25 * ((x - 256) + y)
    off = max([abs(z - want((c[0] + 0.5) * CELL, (c[1] + 0.5) * CELL)) for c, z in ground] or [99])
    ok(len(set(c for c, _ in ground)) == 256 and off <= 0.06, "displaced ground is a floor where its skin really is, on every square under it", (len(ground), off))
    ok(not mud, "(and its base brush's box is no longer taken for the floor)", len(mud))
    got = at(fl, 392, 136)
    ok(len(got) == 1 and abs(got[0][0] - 68.0) <= 0.06 and got[0][1] == "stand", "a player stands on the skin (68 up, not on the flat face under it)", got)
    seen = reach(fl, (8, 8, 8))
    top = [z for c, z in seen if c == (31, 15)]
    ok(len(top) == 1 and abs(top[0] - 124.0) <= 0.06, "and walks up it from the flat floor to its top corner, 124 up", top)
    ok(at(fl, 120, 120) == [(0, "stand")], "(the flat brush beside it is as it was)", at(fl, 120, 120))
    # 3. offsets and elevation move the skin too
    lifted = ((256, 0, -16, 512, 256, 0), (2, lambda i, j: 0.0, 5, 7))
    fl, ground, skins, mud = floors(_check_map([flat, lifted]))
    ok(ground and set(z for _, z in ground) == {12.0}, "a skin's offsets (5) and its face's elevation (7) are added: 12 up", sorted(set(z for _, z in ground))[:4])
    # 4. a displaced ridge between two flat floors, too steep to stand on (3 up for every 2 along): a wall
    west, east = ((-256, 0, -16, 0, 128, 0), None), ((128, 0, -16, 384, 128, 0), None)
    ridge = lambda k: ((0, 0, -16, 128, 128, 0), (2, lambda i, j: k * 32.0 * (4 - abs(i + j - 4)), 0, 0))
    fl, ground, skins, mud = floors(_check_map([west, east, ridge(1.5)], spawn=(-128, 64, 8)))
    over = [c for c in fl.room if 0 <= c[0] < 8 and 0 <= c[1] < 8]
    ok(not ground and not over and skins, "a skin steeper than Source lets a player stand on (normal z under 0.7) is no floor", (len(ground), len(over)))
    seen = reach(fl, (-128, 64, 8))
    ok(seen and not any(c[0] >= 8 for c, _ in seen), "and the floor beyond it is not reached", len(seen))
    fl, ground, skins, mud = floors(_check_map([west, east, ridge(0.25)], spawn=(-128, 64, 8)))
    seen = reach(fl, (-128, 64, 8))
    ok(any(c[0] >= 8 for c, _ in seen), "(the same ridge at a slope a player can walk is crossed)", len(seen))
    # 5. steep skin over a floor: a wall to a body where it rises past a step, a roof where it hangs over
    fl = Floors([(0, 0, -16, 64, 64, 0)], [], skins={(0, 0): [(0, 60)], (1, 0): [(0, 10)], (2, 0): [(40, 90)], (3, 0): [(80, 120)]})
    got = [fl.fits((i, 0), 0) for i in range(4)]
    ok(got == [None, "stand", "crouch", "stand"], "skin rising past a step is a wall, a lip is stepped over, a low overhang is crouched under", got)
    # 6. a skin that cannot be worked out: its base brush's box, as before
    keep = map_stairs.disp_sides
    map_stairs.disp_sides = lambda view, text: None
    try:
        fl, ground, skins, mud = floors(_check_map([flat, ramp]))
    finally:
        map_stairs.disp_sides = keep
    ok(not ground and len(mud) == 1 and at(fl, 392, 136) == [(-3, "stand")], "a skin that cannot be read is taken as its base brush's top, as before", (len(mud), at(fl, 392, 136)))
    return bad


def main():
    """map_walk.py FILE.vmf ... [--also X Y Z]...: each --also is one more place the walk starts from (beside the spawn):
    for a part of the map that can only be reached from the inside (a door that only opens from within) or over ground
    this walk cannot read. Displaced ground it reads since 5 December (a forest's floor, the canal's mud).
    map_walk.py --check: proves the walk on made-up floors (flat, displaced, displaced too steep)."""
    bad = 0
    args, also = sys.argv[1:], []
    if "--check" in args:
        failed = self_check()
        for f in failed:
            print("  FAIL: " + f)
        print("map_walk check: " + ("%d failed" % len(failed) if failed else "passed"))
        sys.exit(1 if failed else 0)
    while "--also" in args:
        i = args.index("--also")
        also.append(tuple(float(v) for v in args[i + 1:i + 4]))
        del args[i:i + 4]
    for path in args:
        text = open(path, errors="replace").read()
        found = check_text(text, limit=300, also=also)
        print("%s: %d problems" % (path, len(found)))
        for p in found:
            print("  " + p)
        bad += len(found)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
