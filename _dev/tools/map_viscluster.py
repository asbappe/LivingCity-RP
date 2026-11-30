#!/usr/bin/env python3
"""Merge a compiled map's leaves into func_viscluster entities so that vvis can finish: the leaves no player can ever be
in, the leaves of each room behind areaportals, and the walkable leaves by block (the owner's City 18, 30 November). Its
compiled map had 9,270 leaves; a player can be in about 3,100 of them. The rest are dead pockets (behind walls, over
the sky lids, under the streets, between roofs), all joined to one another and to the streets, and vvis worked out what
each one sees: six hours to 65% on the owner's machine.

    python3 map_viscluster.py IN.vmf IN.bsp OUT.vmf [--dead-block 0] [--live-block 512 256] [--no-rooms]
    python3 map_viscluster.py IN.vmf --strip OUT.vmf          take the cluster brushes out again

IN.bsp is IN.vmf compiled by vbsp (vbsp alone is enough: seconds; vvis and vrad need not have run). The pass reads the
compiled map's own tree. The leaves are sorted into groups: the dead ones by area (and by a square of --dead-block, if
given); the walkable ones of an area behind areaportals as one room; the other walkable ones by a block of
--live-block (across, up). Every node of the tree under which all leaves are of one group becomes one brush of exactly
that node's volume, and a group's brushes one func_viscluster: vbsp then gives its leaves one cluster number.
Nothing else changes: the same brushes, leaves, faces and vertices, the same look and light. A cluster only ever makes
vvis say "may be seen" more often, never less, so nothing can go missing in game; the price is that more is drawn at
once than a full vis of every leaf would allow (City 18, the default grouping: 904 clusters, a full vis in five minutes
on four cores, on average 45% of the map's faces in view from where a player stands).

Where a player can be: every bit of floor walked to from the map's own marks (nodes, starts, doors, items, props,
lights, cubemaps) on a grid of 16 (a gap of 32 is wide enough, a step or jump of 64, a drop of 384; doors and other
moving brushes are not in the way), at six heights from feet to head, and the marks themselves. A leaf holding none of
these is dead. One leaf wrongly counted dead costs a little drawing, no more.
Leaves with water, leaves of an areaportal and leaves too thin for a brush are left alone.

After the map changes: the old clusters stay harmless (they still only say "may be seen"), but what is built where a
dead pocket was is drawn with that pocket's whole cluster: compile with vbsp, run this again (it takes its own old
brushes out first). The brushes are in the visgroup "LC: vis clusters (map_viscluster.py)". IT MUST BE SHOWN WHEN THE
MAP IS SAVED FOR A COMPILE: vbsp does not compile what is hidden (tried with the owner's vbsp++, 30 November: the
entities saved as hidden, and the map was back at 9,270 clusters). The same goes for the sky box's visgroup.
vbsp++ prints "The func_viscluster entity is deprecated!": on a map built as it should be, yes; on City 18 it is the
difference between a vis that ends and one that does not. Needs numpy and scipy."""
import argparse
import collections
import re
import struct
import sys

import numpy as np
from scipy.optimize import linprog
from scipy.spatial import ConvexHull, HalfspaceIntersection

import map_fill as mf

VIS = "LC: vis clusters (map_viscluster.py)"
CONTENTS_WATER, CONTENTS_SLIME, CONTENTS_AREAPORTAL = 0x20, 0x10, 0x8000


class Bsp:
    """What is needed of a compiled map: its leaves (cluster, area, box), nodes and planes."""
    def __init__(self, path):
        self.d = open(path, "rb").read()
        ident, self.version = struct.unpack_from("<4si", self.d, 0)
        if ident != b"VBSP":
            sys.exit("STOP: %s is not a Source map" % path)
        self.lumps = [struct.unpack_from("<iii4s", self.d, 8 + 16 * k) for k in range(64)]

    def lump(self, k):
        off, ln, _ver, _ = self.lumps[k]
        return self.d[off:off + ln]

    def leaves(self):
        raw = self.lump(10)
        size = 32 if self.version >= 20 and len(raw) % 32 == 0 else 56
        return np.frombuffer(raw, dtype=np.dtype([("contents", "<i4"), ("cluster", "<i2"), ("areaflags", "<u2"), ("mins", "<i2", 3), ("maxs", "<i2", 3),
                                                  ("flf", "<u2"), ("nlf", "<u2"), ("flb", "<u2"), ("nlb", "<u2"), ("water", "<i2"), ("pad", "V%d" % (size - 30))]))

    def planes(self):
        return np.frombuffer(self.lump(1), dtype=np.dtype([("n", "<f4", 3), ("d", "<f4"), ("type", "<i4")]))

    def nodes(self):
        return np.frombuffer(self.lump(5), dtype=np.dtype([("plane", "<i4"), ("children", "<i4", 2), ("mins", "<i2", 3), ("maxs", "<i2", 3),
                                                           ("ff", "<u2"), ("nf", "<u2"), ("area", "<i2"), ("pad", "<i2")]))

    def counts(self):
        return {"vertices": len(self.lump(3)) // 12, "faces": len(self.lump(7)) // 56, "brushes": len(self.lump(18)) // 12, "brush sides": len(self.lump(19)) // 8}

    def mapversion(self):
        m = re.search(rb'"mapversion" "(\d+)"', self.lump(0)[:4000])
        return m.group(1).decode() if m else None

    def locate(self, P):
        """The leaf of each point (N, 3)."""
        nodes, planes = self.nodes(), self.planes()
        pn, pd = planes["n"].astype(np.float64), planes["d"].astype(np.float64)
        cur = np.zeros(len(P), dtype=np.int64)
        out = np.full(len(P), -1, dtype=np.int64)
        live = np.arange(len(P))
        while len(live):
            nd = nodes[cur[live]]
            back = ((pn[nd["plane"]] * P[live]).sum(axis=1) - pd[nd["plane"]]) < 0
            nxt = np.where(back, nd["children"][:, 1], nd["children"][:, 0])
            leaf = nxt < 0
            out[live[leaf]] = -1 - nxt[leaf]
            cur[live[~leaf]] = nxt[~leaf]
            live = live[~leaf]
        return out


def player_points(vmf, C=16.0):
    """Every point a player's body can be at (the walk of map_fill.py on a grid of C: six heights, five across each cell
    of floor), and the map's own marks."""
    d = mf.read(vmf)
    box = [b for b in d["brushes"] if mf.is_box(b)]
    rest = [b for b in d["brushes"] if not mf.is_box(b)]
    if len(box) >= 6:
        lo, hi = np.array([-1e9] * 3), np.array([1e9] * 3)
        mid = np.mean([(b["lo"] + b["hi"]) / 2 for b in box], axis=0)
        for b in box:
            k = int(np.argmin(b["hi"] - b["lo"]))
            if (b["lo"][k] + b["hi"][k]) / 2 < mid[k]:
                lo[k] = max(lo[k], b["hi"][k])
            else:
                hi[k] = min(hi[k], b["lo"][k])
    else:
        lo = np.min([b["lo"] for b in rest], axis=0) - 64
        hi = np.max([b["hi"] for b in rest], axis=0) + 64
    n = np.ceil((hi - lo) / C).astype(int)
    psolid = np.zeros(tuple(int(v) for v in n), dtype=bool)
    for b in rest:
        if b["skin"]:
            for S in b["skin"]:
                P = mf.skin_points(S, C / 3.0)
                ix = np.floor((P - lo) / C).astype(int)
                ix = ix[((ix >= 0) & (ix < n)).all(axis=1)]
                for dz in (0, -1):
                    psolid[ix[:, 0], ix[:, 1], np.maximum(ix[:, 2] + dz, 0)] = True
            continue
        if b["cls"] not in ("worldspawn", "func_detail", "func_brush", "func_wall", "func_lod"):
            continue        # (doors, lifts and breakables move or break: neither floor nor wall for the walk)
        unseen = all(any(t in q for t in mf.INVISIBLE) for q in b["mats"])
        if unseen and not any(t in q for q in b["mats"] for t in ("toolsclip", "toolsplayerclip", "toolsinvisible")):
            continue
        sl, ins = mf.cells_of(b["lo"], b["hi"], b["planes"], lo, n, C)
        if sl is not None:
            psolid[sl] |= ins
    marks = np.array([kv["_o"] for cls, kv in d["points"] if cls.startswith(mf.EYES) and not cls.startswith("info_node_air")])
    seeds = np.floor((marks + [0, 0, 8] - lo) / C).astype(int)
    seeds = seeds[((seeds >= 0) & (seeds < n)).all(axis=1)]
    W = mf.walk(psolid, seeds, drop=int(384 / C), climb=int(64 / C))
    base = (W + [0.5, 0.5, 0.0]) * C + lo
    q = C / 2 - 1
    pts = [base + [dx, dy, h] for h in (2.0, 18.0, 36.0, 54.0, 64.0, 72.0) for dx, dy in ((0, 0), (-q, -q), (q, q), (-q, q), (q, -q))]
    return np.concatenate(pts + [marks, marks + [0, 0, 16], marks + [0, 0, 48], marks + [0, 0, 64]]), len(W), d


class Tree:
    """The compiled map's tree: every node's own volume, and the highest nodes that hold only leaves of one set."""
    def __init__(self, b, bounds):
        self.bounds = bounds
        self.nodes, self.planes, self.L = b.nodes(), b.planes(), b.leaves()
        self.empty = self.L["cluster"] >= 0
        self.parent, self.under, self.order, self.cache = {}, {}, [], {}
        stack = [0]
        while stack:
            k = stack.pop()
            self.order.append(k)
            for side, c in enumerate(self.nodes["children"][k]):
                self.parent[int(c)] = (k, side)
                if c >= 0:
                    stack.append(int(c))
        for k in reversed(self.order):
            lv = []
            for c in self.nodes["children"][k]:
                c = int(c)
                lv += self.under[c] if c >= 0 else ([-1 - c] if self.empty[-1 - c] else [])
            self.under[k] = lv

    def volume(self, ref):
        """ref: a node's number, or -1 - leaf."""
        if ref not in self.cache:
            hp, r = [], ref
            while r in self.parent:
                k, side = self.parent[r]
                pl = self.planes[self.nodes["plane"][k]]
                hp.append((pl["n"].astype(float), float(pl["d"]), 1 if side == 0 else -1))
                r = k
            self.cache[ref] = volume(hp, self.bounds)
        return self.cache[ref]

    def cover(self, X):
        """The highest nodes (or leaves) all of whose empty leaves are in X."""
        out, stack = [], [0]
        while stack:
            k = stack.pop()
            for c in self.nodes["children"][k]:
                c = int(c)
                if c < 0:
                    if (-1 - c) in X:
                        out.append(c)
                    continue
                lv = self.under[c]
                if not lv:
                    continue
                inx = sum(1 for li in lv if li in X)
                if inx == len(lv):
                    out.append(c)
                elif inx:
                    stack.append(c)
        return out


def volume(hp, bounds, minr=0.26):
    """A node's volume as faces [(outward normal, dist, its corner points)], its size and a point inside; None if too thin
    for a brush."""
    A, bb = [], []
    for nn, d, sign in hp:        # (sign +1: n.x - d >= 0, written as -n.x + d <= 0)
        A.append(-sign * nn)
        bb.append(sign * d)
    for k in range(3):
        e = np.zeros(3)
        e[k] = 1
        A.append(e.copy())
        bb.append(-bounds[1][k])
        A.append(-e)
        bb.append(bounds[0][k])
    A, bb = np.array(A), np.array(bb)
    _, idx = np.unique(np.round(np.hstack([A, bb[:, None]]), 4), axis=0, return_index=True)
    A, bb = A[np.sort(idx)], bb[np.sort(idx)]
    res = linprog([0, 0, 0, -1], A_ub=np.hstack([A, np.linalg.norm(A, axis=1)[:, None]]), b_ub=-bb, bounds=[(None, None)] * 3 + [(0, None)], method="highs")
    if not res.success or res.x[3] < minr:
        return None
    try:
        V = HalfspaceIntersection(np.hstack([A, bb[:, None]]), res.x[:3]).intersections
        hull = ConvexHull(V[np.isfinite(V).all(axis=1)])
    except Exception:      # (qhull's own errors, of several kinds: a volume it cannot build is left unmerged)
        return None
    faces = []
    for eq, simplex in zip(hull.equations, hull.simplices):
        tri = hull.points[simplex]
        ar = 0.5 * np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0]))
        for f in faces:
            if eq[:3].dot(f[0][:3]) > 0.99999 and abs(eq[3] - f[0][3]) < 0.02:
                f[1].update(simplex.tolist())
                f[2] += ar
                break
        else:
            faces.append([eq, set(simplex.tolist()), ar])
    out = [(eq[:3], -eq[3], hull.points[sorted(vs)]) for eq, vs, ar in faces if ar >= 0.5]
    if len(out) < 4:
        return None
    return out, float(hull.volume), res.x[:3]


def solid_text(faces, ids, eol, vg):
    def fmt(p):
        return "(%s)" % " ".join("%d" % round(v) if abs(v - round(v)) < 1e-4 else ("%.4f" % v).rstrip("0").rstrip(".") for v in p)
    s = "\tsolid" + eol + "\t{" + eol + '\t\t"id" "%d"' % ids[0] + eol
    ids[0] += 1
    for nn, _d, P in faces:
        nn = nn / np.linalg.norm(nn)
        c = P.mean(axis=0)
        c = c - nn * (nn.dot(c) - nn.dot(P[0]))
        u = np.cross(nn, [0, 0, 1.0] if abs(nn[2]) < 0.9 else [1.0, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(nn, u)
        # (a VMF face's three points: cross(p1 - p0, p2 - p0) points INTO the brush)
        p0, p1, p2 = c, c + v * 128.0, c + u * 128.0
        ax = int(np.argmax(np.abs(nn)))
        ua, va = ("[1 0 0 0]", "[0 -1 0 0]") if ax == 2 else (("[0 1 0 0]", "[0 0 -1 0]") if ax == 0 else ("[1 0 0 0]", "[0 0 -1 0]"))
        s += "\t\tside" + eol + "\t\t{" + eol + '\t\t\t"id" "%d"' % ids[0] + eol
        ids[0] += 1
        s += '\t\t\t"plane" "%s %s %s"' % (fmt(p0), fmt(p1), fmt(p2)) + eol + '\t\t\t"material" "TOOLS/TOOLSTRIGGER"' + eol
        s += '\t\t\t"uaxis" "%s 0.25"' % ua + eol + '\t\t\t"vaxis" "%s 0.25"' % va + eol + '\t\t\t"rotation" "0"' + eol
        s += '\t\t\t"lightmapscale" "16"' + eol + '\t\t\t"smoothing_groups" "0"' + eol + "\t\t}" + eol
    s += "\t\teditor" + eol + "\t\t{" + eol + '\t\t\t"color" "220 30 220"' + eol + '\t\t\t"visgroupid" "%s"' % vg + eol
    s += '\t\t\t"visgroupshown" "1"' + eol + '\t\t\t"visgroupautoshown" "1"' + eol + "\t\t}" + eol + "\t}" + eol
    return s


def strip(text, eol):
    """The text without this pass's own entities; how many went."""
    vg = dict(re.findall(r'"name" "([^"]*)"\s*"visgroupid" "(\d+)"', text)).get(VIS)
    if not vg:
        return text, 0, None
    pat = re.compile(r"(?<=" + re.escape(eol) + r")entity" + re.escape(eol) + r"\{" + re.escape(eol) + r".*?" + re.escape(eol) + r"\}" + re.escape(eol), re.S)
    out, pos, n = [], 0, 0
    for m in pat.finditer(text):
        if '"classname" "func_viscluster"' in m.group(0) and '"visgroupid" "%s"' % vg in m.group(0):
            out.append(text[pos:m.start()])
            pos = m.end()
            n += 1
    out.append(text[pos:])
    return "".join(out), n, vg


def main():
    ap = argparse.ArgumentParser(description="Merge the leaves no player can be in into func_viscluster entities.")
    ap.add_argument("vmf")
    ap.add_argument("bsp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--dead-block", type=float, default=0.0, help="dead leaves: one cluster for each area in each square of this size (0: one for each area)")
    ap.add_argument("--live-block", type=float, nargs=2, default=[512.0, 256.0], metavar=("ACROSS", "UP"), help="walkable leaves outside the rooms: one cluster for each block (0 0: each leaf alone)")
    ap.add_argument("--no-rooms", action="store_true", help="do not merge the walkable leaves of an area behind areaportals into one")
    ap.add_argument("--strip", action="store_true")
    a = ap.parse_args()
    text = open(a.vmf, encoding="utf-8", errors="surrogateescape", newline="").read()
    eol = "\r\n" if "\r\n" in text[:2000] else "\n"
    text, gone, vg = strip(text, eol)
    if a.strip:
        out = a.out or a.bsp
        if not out:
            sys.exit("give OUT.vmf")
        open(out, "w", encoding="utf-8", errors="surrogateescape", newline="").write(text)
        print("%d cluster entities taken out; written: %s" % (gone, out))
        return
    if not a.bsp or not a.out:
        sys.exit("give IN.vmf IN.bsp OUT.vmf")
    b = Bsp(a.bsp)
    mv = re.search(r'"mapversion" "(\d+)"', text)
    if mv and b.mapversion() and mv.group(1) != b.mapversion():
        sys.exit("STOP: %s was compiled from another save of the map (mapversion %s, the VMF has %s): compile this VMF with vbsp first" % (a.bsp, b.mapversion(), mv.group(1)))
    L = b.leaves()
    P, floor, d = player_points(a.vmf)
    alive = set()
    for k in range(0, len(P), 2000000):
        alive |= set(b.locate(P[k:k + 2000000].astype(np.float64)).tolist())
    allp = np.array([q for br in d["brushes"] for q in (br["lo"], br["hi"])])
    T = Tree(b, (allp.min(axis=0) - 64.0, allp.max(axis=0) + 64.0))
    area = (L["areaflags"] & 0x1FF).astype(int)
    empty = [int(i) for i in np.flatnonzero(T.empty)]
    key, alone = {}, 0
    for li in empty:
        r = T.volume(-1 - li)
        if r is None or L["contents"][li] & (CONTENTS_AREAPORTAL | CONTENTS_WATER | CONTENTS_SLIME):
            alone += 1
            continue
        cen, ar = r[2], int(area[li])
        if li not in alive:
            key[li] = ("dead", ar) + (tuple(np.floor(cen[:2] / a.dead_block).astype(int)) if a.dead_block else ())
        elif ar != 1 and not a.no_rooms:
            key[li] = ("room", ar)
        elif a.live_block[0]:
            key[li] = ("live", ar) + tuple(np.floor(cen[:2] / a.live_block[0]).astype(int)) + ((int(np.floor(cen[2] / a.live_block[1])),) if a.live_block[1] else ())
    sets = collections.defaultdict(set)
    for li, k in key.items():
        sets[k].add(li)
    groups, brushes, sides, merged = [], 0, 0, 0
    for k, leaves in sets.items():
        if len(leaves) < 2:
            continue
        faces = [T.volume(r)[0] for r in T.cover(leaves) if T.volume(r) is not None]
        groups.append(faces)
        brushes += len(faces)
        sides += sum(len(f) for f in faces)
        merged += len(leaves)
    dead = sum(1 for li in empty if li not in alive)
    print("%d leaves; a player can be in %d (%d cells of floor walked on a grid of 16); dead: %d" % (len(empty), len(empty) - dead, floor, dead))
    print("%d leaves merged into %d clusters by %d brushes (%d sides); left alone (water, areaportals, too thin): %d" % (merged, len(groups), brushes, sides, alone))
    print("clusters for vvis: about %d (were %d)" % (len(empty) - merged + len(groups), int(L["cluster"].max()) + 1))
    ids = [max(int(x) for x in re.findall(r'"id" "(\d+)"', text)) + 1]
    if not vg:
        vg = str(max([int(x) for x in re.findall(r'"visgroupid" "(\d+)"', text)] + [0]) + 1)
        i = text.index(eol + "}" + eol, text.index("visgroups" + eol))
        text = text[:i + len(eol)] + "\tvisgroup" + eol + "\t{" + eol + '\t\t"name" "%s"' % VIS + eol + '\t\t"visgroupid" "%s"' % vg + eol + '\t\t"color" "220 30 220"' + eol + "\t}" + eol + text[i + len(eol):]
    ents = ""
    for g in groups:
        ents += "entity" + eol + "{" + eol + '\t"id" "%d"' % ids[0] + eol + '\t"classname" "func_viscluster"' + eol
        ids[0] += 1
        ents += "".join(solid_text(faces, ids, eol, vg) for faces in g)
        ents += "\teditor" + eol + "\t{" + eol + '\t\t"color" "220 30 220"' + eol + '\t\t"visgroupid" "%s"' % vg + eol + '\t\t"visgroupshown" "1"' + eol + '\t\t"visgroupautoshown" "1"' + eol + "\t}" + eol + "}" + eol
    i = max(text.rfind(eol + "cameras" + eol), text.rfind(eol + "cordon" + eol), text.rfind(eol + "cordons" + eol))
    i = i + len(eol) if i >= 0 else len(text)
    open(a.out, "w", encoding="utf-8", errors="surrogateescape", newline="").write(text[:i] + ents + text[i:])
    print("written: " + a.out)


if __name__ == "__main__":
    main()
