#!/usr/bin/env python3
"""NOT FOR CITY 18, AND NOT A WAY TO SPEED VIS (the owner's compile of 1129c, 29 November): each free-standing block turns
one leaf of empty air into several round it. 200 blocks added 806 leaves and 3,319 portals, and the map passed vvis's
limit of 32,768 portals. Kept for what it measures (the air the outside reaches, where a player can walk, what they
can see): do not send its blocks to a compile without counting the portals first.

Fill the dead space inside a map's sky box with solid sky blocks, so vvis has far less to work through (the owner's
City 18, 29 November: a full vis ran six hours to 65%, and a try at more world brushes passed vvis's limit of 32,768
portals). Measured: 94% of the space inside City 18's sky box is empty air outside the city, joined to its streets:
vbsp cuts all of it into leaves, and vvis works out what each of them sees.

    python3 map_fill.py IN.vmf OUT.vmf [--dry] [--list] [--check]
    python3 map_fill.py IN.vmf OUT.vmf --strip          take the blocks out again (after building beyond the city's edge)

Where a block may stand (on a grid of --cell 32 over the inside of the sky box; a cell counts as taken if anything
touches it):
  - only in air the outside reaches (flooded in from the sky box's faces, stopped by every brush one can see and every
    displacement's skin): never in a room or any shut space;
  - nothing near: 128 beside and below, 256 above every brush (triggers, clips and areaportals too), displacement,
    prop (by its model's own size), node, light, rope or other point entity (--side, --above). Sky and nodraw brushes
    are the one exception: a block may stand right on a sky lid or against the sky box;
  - never in air that looks straight up at a sky lid (a street's own sky);
  - never on a line of sight from where people are (nodes, starts, doors, items, props, lights, cubemaps, the 3D sky's
    camera, and every bit of floor a player can walk to from them: a step or a jump of 64, a drop of 384; an eye every
    64; --rays directions from each, out to --far 5800, the fog's end) to anything real: such a line may only pass
    through blocks if it ends on sky, and there the block's own sky face shows the same sky. So nothing looks different;
  - never on a line from a surface toward the sun that ends on something real (a shadow stays a shadow).
Every block face that meets air is sky (toolsskybox): the sun and the sky light come through as they did from the sky
box (a face flat against the sky box or another block is nodraw: it is never drawn). The blocks
go in the visgroup "LC: dead space filled (map_fill.py)"; brushes are only added. Build beyond the city's edge later:
run --strip first (or delete that visgroup's brushes there), then fill again.
--check casts a second, different set of lines over the result (other bits of floor, a crouched eye, other
directions), clears what they find, and counts with a third set; then each block against every brush's and entity's own
box. A few cells in 20 million may still graze a line from some spot nobody sampled: sky where a sliver of a far roof was.
Needs numpy and scipy."""
import argparse
import math
import os
import re
import subprocess
import sys
import tempfile
from multiprocessing import Pool

import numpy as np
from scipy import ndimage

import map_budget as mb
import map_leak as ml

VIS = "LC: dead space filled (map_fill.py)"
NUM = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?")
INVISIBLE = ("toolstrigger", "toolsclip", "toolsplayerclip", "toolsnpcclip", "toolsareaportal", "toolshint", "toolsskip", "toolsoccluder", "toolsorigin",
             "toolsinvisible", "toolsinvisibleladder", "toolsblockbullets", "toolsblock_los", "toolsfog", "toolsblocklight", "toolsnolight")
NOTHING = ("tools/toolsskybox", "tools/toolsskybox2d", "tools/toolsnodraw")
EYES = ("info_node", "info_player", "prop_door_rotating", "item_", "weapon_", "npc_", "prop_physics", "prop_dynamic", "info_teleport_destination", "info_hint",
        "light", "env_cubemap", "env_soundscape", "info_ladder_dismount", "sky_camera", "info_target", "ambient_generic")
AIRSPACE = ("info_node_air", "path_track", "path_corner")
TALL = ("env_smokestack", "info_particle_system", "env_steam", "env_fire", "env_smoketrail", "env_citadel_energy_core")
G = {}      # (the grids, shared with the ray workers by fork)


def read(path):
    """Every brush (its entity's class, materials, planes, box, displacement skins) and every point entity."""
    text = open(path, encoding="utf-8", errors="replace").read().replace("\r\n", "\n")
    out = {"brushes": [], "points": []}
    for m in re.finditer(r'^(world|entity)\n\{\n(.*?)\n\}$', text, re.S | re.M):
        body = m.group(2)
        head = body.split("\n\tsolid\n", 1)[0]
        kv = dict(re.findall(r'^\t"([^"]+)" "([^"]*)"$', head, re.M))
        cls = "worldspawn" if m.group(1) == "world" else kv.get("classname", "")
        solids = re.findall(r'^\tsolid\n\t\{\n(.*?)\n\t\}$', body, re.S | re.M)
        if not solids:
            if "origin" in kv:
                try:
                    kv["_o"] = [float(v) for v in kv["origin"].split()[:3]]
                    out["points"].append((cls, kv))
                except ValueError:
                    pass
            continue
        for sb in solids:
            sides = re.findall(r'^\t\tside\n\t\t\{\n(.*?)\n\t\t\}$', sb, re.S | re.M)
            mats, pls, disps = [], [], []
            for k, sd in enumerate(sides):
                mm = re.search(r'"material" "([^"]+)"', sd)
                pp = re.search(r'"plane" "([^"]+)"', sd)
                mats.append(mm.group(1).lower() if mm else "")
                pls.append(pp.group(1) if pp else "")
                if "dispinfo" in sd:
                    disps.append((k, sd))
            P3 = [np.array([float(x) for x in NUM.findall(p)][:9]).reshape(3, 3) for p in pls]
            allp = np.array([q for pl in P3 for q in pl])
            cen = allp.mean(axis=0)
            planes = []
            for pl in P3:
                nn = np.cross(pl[1] - pl[0], pl[2] - pl[0])
                L = np.linalg.norm(nn)
                if L == 0:
                    continue
                nn = nn / L
                dd = nn.dot(pl[0])
                if nn.dot(cen) - dd > 0:
                    nn, dd = -nn, -dd
                planes.append((nn, dd))
            vg = re.search(r'"visgroupid" "(\d+)"', sb)
            b = {"cls": cls, "mats": mats, "planes": planes, "lo": allp.min(axis=0), "hi": allp.max(axis=0), "skin": None, "vg": vg.group(1) if vg else ""}
            if disps:
                b["skin"] = [s for s in (skin(sd, mb.face_poly([mb.plane3(p) for p in pls], k), cen) for k, sd in disps) if s is not None]
            out["brushes"].append(b)
    out["visgroups"] = dict(re.findall(r'"name" "([^"]*)"\s*"visgroupid" "(\d+)"', text))
    return out


def skin(sd, poly, cen):
    """A displaced face's points, (n+1, n+1, 3)."""
    if not poly or len(poly) != 4:
        return None
    n = 2 ** int(re.search(r'"power" "(\d+)"', sd).group(1))
    start = [float(v) for v in NUM.findall(re.search(r'"startposition" "([^"]+)"', sd).group(1))][:3]
    el = re.search(r'"elevation" "([^"]+)"', sd)
    elev = float(el.group(1)) if el else 0.0

    def rows(name, per):
        blk = re.search(r'\n\t+' + name + r'\n\t+\{\n(.*?)\n\t+\}', sd, re.S)
        if not blk:
            return None
        A = np.zeros((n + 1, n + 1, per))
        for ri, vals in re.findall(r'"row(\d+)" "([^"]*)"', blk.group(1)):
            v = [float(x) for x in vals.split()]
            if len(v) == (n + 1) * per and int(ri) <= n:
                A[int(ri)] = np.array(v).reshape(n + 1, per)
        return A
    nr, ds, of = rows("normals", 3), rows("distances", 1), rows("offsets", 3)
    V = [np.array(p, dtype=float) for p in poly]
    k0 = min(range(4), key=lambda q: ((V[q] - start) ** 2).sum())
    p0, p1, p2, p3 = V[k0], V[(k0 + 1) % 4], V[(k0 + 2) % 4], V[(k0 + 3) % 4]
    fn = np.cross(p1 - p0, p3 - p0)
    fn = fn / (np.linalg.norm(fn) or 1)
    if fn.dot(cen - p0) > 0:
        fn = -fn
    ii, jj = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n, indexing="ij")
    S = (p0 * ((1 - ii) * (1 - jj))[..., None] + p1 * (ii * (1 - jj))[..., None] + p3 * ((1 - ii) * jj)[..., None] + p2 * (ii * jj)[..., None]) + fn * elev
    if nr is not None and ds is not None:
        S = S + nr * ds
    if of is not None:
        S = S + of
    return S


def skin_points(S, step):
    n = S.shape[0] - 1
    span = max(np.linalg.norm(S[1:] - S[:-1], axis=2).max(), np.linalg.norm(S[:, 1:] - S[:, :-1], axis=2).max())
    f = max(1, int(math.ceil(span / step)))
    t = np.linspace(0, n, n * f + 1)
    i0 = np.minimum(t.astype(int), n - 1)
    fr = t - i0
    A = S[i0] * (1 - fr)[:, None, None] + S[i0 + 1] * fr[:, None, None]
    B = A[:, i0] * (1 - fr)[None, :, None] + A[:, i0 + 1] * fr[None, :, None]
    return B.reshape(-1, 3)


def cells_of(lo_b, hi_b, planes, lo, n, C):
    """The grid cells a brush touches: (slices, mask)."""
    i0 = np.maximum(np.floor((lo_b - lo) / C).astype(int), 0)
    i1 = np.minimum(np.ceil((hi_b - lo) / C).astype(int), n)
    if (i1 <= i0).any():
        return None, None
    g = [lo[k] + (np.arange(i0[k], i1[k]) + 0.5) * C for k in range(3)]
    X, Y, Z = np.meshgrid(*g, indexing="ij")
    ins = np.ones(X.shape, dtype=bool)
    for nn, d in planes:
        ins &= (nn[0] * X + nn[1] * Y + nn[2] * Z - d) <= (abs(nn[0]) + abs(nn[1]) + abs(nn[2])) * C / 2.0 - 0.01
    return (slice(i0[0], i1[0]), slice(i0[1], i1[1]), slice(i0[2], i1[2])), ins


def is_box(b):
    return b["cls"] == "worldspawn" and sorted(b["hi"] - b["lo"])[1] > 5000


def sphere(n, turn=0.0):
    k = np.arange(n) + 0.5
    ph = np.arccos(1 - 2 * k / n)
    th = math.pi * (1 + 5 ** 0.5) * k + turn
    return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], axis=1)


def march(job):
    """Lines from some eyes in some directions through the grid. Returns the flat cells (of 'cand') seen at all, and those on
    a line to something real."""
    eyes, dirs, step, far = job
    lo, n, C = G["lo"], G["n"], G["C"]
    opaque, real, cand = G["opaque"], G["real"], G["cand"]
    E, D = len(eyes), len(dirs)
    p = np.repeat(eyes, D, axis=0).astype(np.float32)
    dv = (np.tile(dirs, (E, 1)) * step).astype(np.float32)
    R = len(p)
    ids = np.arange(R)
    hit_step = np.zeros(R, dtype=np.int32)
    last_real = np.zeros(R, dtype=np.int32)
    in_cand = np.zeros(R, dtype=bool)
    steps = int(far / step)
    seen = []
    pa, da = p.copy(), dv
    for s in range(1, steps + 1):
        pa = pa + da
        ix = np.floor((pa - lo) / C).astype(np.int32)
        inb = ((ix >= 0) & (ix < n)).all(axis=1)
        if not inb.all():
            hit_step[ids[~inb]] = -s          # (out of the grid: the sky box: nothing real)
            pa, da, ids, ix = pa[inb], da[inb], ids[inb], ix[inb]
        if not len(ids):
            break
        flat = (ix[:, 0].astype(np.int64) * n[1] + ix[:, 1]) * n[2] + ix[:, 2]
        op, rl, cd = opaque[flat], real[flat], cand[flat]
        if cd.any():
            in_cand[ids[cd]] = True
            seen.append(flat[cd])
        if rl.any():
            last_real[ids[rl]] = s
        if op.any():
            hit_step[ids[op]] = np.where(rl[op], s, -s)
            keep = ~op
            pa, da, ids = pa[keep], da[keep], ids[keep]
        if not len(ids):
            break
    hit_step[ids] = -steps
    plen = np.where(hit_step > 0, hit_step, last_real)
    todo = np.flatnonzero(in_cand & (plen > 0))
    prot = []
    if len(todo):
        pa, da, pl = p[todo].copy(), dv[todo], plen[todo]
        for s in range(1, int(pl.max()) + 1):
            pa = pa + da
            live = pl >= s
            if not live.all():
                pa, da, pl = pa[live], da[live], pl[live]
            if not len(pl):
                break
            ix = np.floor((pa - lo) / C).astype(np.int32)
            ix = np.clip(ix, 0, n - 1)
            flat = (ix[:, 0].astype(np.int64) * n[1] + ix[:, 1]) * n[2] + ix[:, 2]
            cd = cand[flat]
            if cd.any():
                prot.append(flat[cd])
    u = lambda L: np.unique(np.concatenate(L)) if L else np.zeros(0, dtype=np.int64)
    return u(seen), u(prot)


def cast(eyes, dirs, step, far, workers, per=24):
    jobs = [(eyes[k:k + per], dirs, step, far) for k in range(0, len(eyes), per)]
    seen = np.zeros(G["cand"].shape, dtype=bool)
    prot = np.zeros(G["cand"].shape, dtype=bool)
    with Pool(workers) as pool:
        for s, p in pool.imap_unordered(march, jobs):
            seen[s] = True
            prot[p] = True
    return seen, prot


def walk(psolid, seeds, drop=12, climb=2):
    """Everywhere a player's feet can be, walked from the seeds on the grid: a step or a jump of 'climb' cells up, a drop of
    up to 'drop' cells, never onto the sky box's own floor. Returns the cells stood on, (N, 3)."""
    n = np.array(psolid.shape)
    seen = np.zeros(psolid.shape, dtype=bool)

    def air(c):
        ok = ((c >= 0) & (c < n)).all(axis=1)
        out = np.zeros(len(c), dtype=bool)
        cc = c[ok]
        out[ok] = ~psolid[cc[:, 0], cc[:, 1], cc[:, 2]]
        return out

    def stands(c):
        ok = (c[:, 2] >= 1)
        out = np.zeros(len(c), dtype=bool)
        cc = c[ok]
        out[ok] = psolid[cc[:, 0], cc[:, 1], cc[:, 2] - 1]
        return out

    def land(c):
        """Fall till standing; those that do not land within the drop are lost."""
        c = c.copy()
        done = np.zeros(len(c), dtype=bool)
        alive = air(c) & air(c + [0, 0, 1])
        for _ in range(drop + 1):
            st = alive & ~done & stands(c)
            done |= st
            mv = alive & ~done
            if not mv.any():
                break
            c[mv, 2] -= 1
            alive &= ~mv | air(c)
        return c[done]
    front = land(np.array(seeds, dtype=np.int64))
    up = np.array([0, 0, 1])
    while len(front):
        front = np.unique(front, axis=0)
        front = front[~seen[front[:, 0], front[:, 1], front[:, 2]]]
        if not len(front):
            break
        seen[front[:, 0], front[:, 1], front[:, 2]] = True
        nxt = []
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dk in range(climb + 1):
                src = front
                if dk:
                    src = src[air(src + up * (dk + 1))]
                if len(src):
                    nxt.append(land(src + [dx, dy, dk]))
        front = np.concatenate(nxt) if nxt else np.zeros((0, 3), dtype=np.int64)
    return np.argwhere(seen)


def grow(free, box):
    """A box of cells (i0 j0 k0 i1 j1 k1, ends not in it) grown a layer at a time on every side while the whole layer is free."""
    b = list(box)
    n = free.shape
    moved = True
    while moved:
        moved = False
        for ax in range(3):
            sl = [slice(b[0], b[3]), slice(b[1], b[4]), slice(b[2], b[5])]
            if b[ax] > 0:
                sl[ax] = slice(b[ax] - 1, b[ax])
                if free[tuple(sl)].all():
                    b[ax] -= 1
                    moved = True
            sl = [slice(b[0], b[3]), slice(b[1], b[4]), slice(b[2], b[5])]
            if b[ax + 3] < n[ax]:
                sl[ax] = slice(b[ax + 3], b[ax + 3] + 1)
                if free[tuple(sl)].all():
                    b[ax + 3] += 1
                    moved = True
    return tuple(b)


def boxes_of(fill, sizes, most):
    """The fill cut into few big boxes: seeds from a coarse lattice (the middle of the biggest clear cube first), each then
    grown on the fine grid as far as it goes."""
    free = fill.copy()
    out = []
    for L in sizes:
        while len(out) < most:
            m = [free.shape[k] // L for k in range(3)]
            co = free[:m[0] * L, :m[1] * L, :m[2] * L].reshape(m[0], L, m[1], L, m[2], L).all(axis=(1, 3, 5))
            if not co.any():
                break
            dist = ndimage.distance_transform_cdt(np.pad(co, 1), metric="chessboard")[1:-1, 1:-1, 1:-1]
            done = 0
            # (take the best seed, then every other seed of this round that the boxes made so far have not touched)
            order = np.argsort(dist, axis=None)[::-1]
            for o in order[:4000]:
                if len(out) >= most:
                    break
                i, j, k = np.unravel_index(o, co.shape)
                if dist[i, j, k] == 0:
                    break
                sl = (slice(i * L, i * L + L), slice(j * L, j * L + L), slice(k * L, k * L + L))
                if not free[sl].all():
                    continue
                b = grow(free, (i * L, j * L, k * L, i * L + L, j * L + L, k * L + L))
                free[b[0]:b[3], b[1]:b[4], b[2]:b[5]] = False
                out.append(b)
                done += 1
            if not done:
                break
    return out


def strip(path, out):
    text = open(path, encoding="utf-8", errors="surrogateescape", newline="").read()
    eol = "\r\n" if "\r\n" in text[:2000] else "\n"
    vg = dict(re.findall(r'"name" "([^"]*)"\s*"visgroupid" "(\d+)"', text)).get(VIS)
    if not vg:
        sys.exit("no blocks of map_fill.py in this file")
    pat = re.compile(r'\tsolid' + re.escape(eol) + r'\t\{' + re.escape(eol) + r'.*?' + re.escape(eol) + r'\t\}' + re.escape(eol), re.S)
    w = text.index(eol + "world" + eol)
    we = text.index(eol + "}" + eol, w)
    gone = [(m.start(), m.end()) for m in pat.finditer(text, w, we + len(eol)) if '"visgroupid" "%s"' % vg in m.group(0)]
    for s, e in reversed(gone):
        text = text[:s] + text[e:]
    open(out, "w", encoding="utf-8", errors="surrogateescape", newline="").write(text)
    print("%d blocks taken out; written: %s" % (len(gone), out))


def main():
    ap = argparse.ArgumentParser(description="Fill the dead space inside a map's sky box with solid sky blocks.")
    ap.add_argument("vmf")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--cell", type=float, default=32.0)
    ap.add_argument("--side", type=float, default=128.0)
    ap.add_argument("--above", type=float, default=256.0)
    ap.add_argument("--rays", type=int, default=20000)
    ap.add_argument("--far", type=float, default=5800.0)
    ap.add_argument("--sizes", default="16,8,4", help="the seeds' sizes in cells, biggest first")
    ap.add_argument("--most", type=int, default=200, help="keep this many blocks, the biggest (every face of a block is one more plane for vbsp to cut by)")
    ap.add_argument("--grow", type=int, default=4, help="cells kept clear round every line of sight to something real")
    ap.add_argument("--workers", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--strip", action="store_true")
    ap.add_argument("--save", help="save the grids here (for looking into a result)")
    ap.add_argument("--load", help="the lines of sight of an earlier --save of this same file, not cast again")
    a = ap.parse_args()
    if a.strip:
        return strip(a.vmf, a.out)
    import map_assets
    C = a.cell
    d = read(a.vmf)
    mine = d["visgroups"].get(VIS)
    box = [b for b in d["brushes"] if is_box(b)]
    if len(box) < 6:
        sys.exit("STOP: no sky box round this map (six big world brushes): this pass is for a map sealed by its box")
    rest = [b for b in d["brushes"] if not is_box(b)]
    lo, hi = np.array([-1e9] * 3), np.array([1e9] * 3)
    mid = np.mean([(b["lo"] + b["hi"]) / 2 for b in box], axis=0)
    for b in box:
        k = int(np.argmin(b["hi"] - b["lo"]))
        if (b["lo"][k] + b["hi"][k]) / 2 < mid[k]:
            lo[k] = max(lo[k], b["hi"][k])
        else:
            hi[k] = min(hi[k], b["lo"][k])
    n = np.ceil((hi - lo) / C).astype(int)
    shape = tuple(int(v) for v in n)
    block = np.zeros(shape, dtype=bool)      # stops the outside's flood: every brush one can see, every skin
    opaque = np.zeros(shape, dtype=bool)     # stops a line of sight
    real = np.zeros(shape, dtype=bool)       # something real to the eye
    hard = np.zeros(shape, dtype=bool)       # keeps the blocks at a distance
    lid = np.zeros(shape, dtype=bool)        # a sky brush (not the box)
    psolid = np.zeros(shape, dtype=bool)     # solid to a player's feet (clips too)
    for b in rest:
        if b["skin"]:
            for S in b["skin"]:
                P = skin_points(S, C / 3.0)
                ix = np.floor((P - lo) / C).astype(int)
                ix = ix[((ix >= 0) & (ix < n)).all(axis=1)]
                for dz in (0, -1):
                    z = np.maximum(ix[:, 2] + dz, 0)
                    for A in (block, opaque, real, hard, psolid):
                        A[ix[:, 0], ix[:, 1], z] = True
            continue
        sl, ins = cells_of(b["lo"], b["hi"], b["planes"], lo, n, C)
        if sl is None:
            continue
        unseen = all(any(t in q for t in INVISIBLE) for q in b["mats"])
        nothing = all(q in NOTHING for q in b["mats"])
        if not nothing:
            hard[sl] |= ins
        if unseen:
            if any(t in q for q in b["mats"] for t in ("toolsclip", "toolsplayerclip", "toolsinvisible")):
                psolid[sl] |= ins
            continue
        block[sl] |= ins
        psolid[sl] |= ins
        if nothing:
            if any("skybox" in q for q in b["mats"]):
                lid[sl] |= ins
            opaque[sl] |= ins
            continue
        real[sl] |= ins
        if ml.seals(b["mats"]) and not any(q in ml.SEE_FACT for q in b["mats"]):
            opaque[sl] |= ins

    def put(A, blo, bhi):
        i0 = np.maximum(np.floor((np.array(blo) - lo) / C).astype(int), 0)
        i1 = np.minimum(np.ceil((np.array(bhi) - lo) / C).astype(int), n)
        if (i1 > i0).all():
            A[i0[0]:i1[0], i0[1]:i1[1], i0[2]:i1[2]] = True
    eyes, sun = [], None
    byname = {kv.get("targetname", ""): kv["_o"] for cls, kv in d["points"] if kv.get("targetname")}
    for cls, kv in d["points"]:
        o = np.array(kv["_o"])
        model = kv.get("model", "")
        if model.endswith(".mdl"):
            bb = map_assets.size(model)
            r = max(abs(v) for v in bb) if bb else 128.0
            put(hard, o - r, o + r)
            put(real, o - r, o + r)
        elif cls.startswith(AIRSPACE):
            put(hard, o - 160, o + 160)
        elif cls.startswith(TALL):
            put(hard, o - [128, 128, 64], o + [128, 128, 768])
            put(real, o - [128, 128, 64], o + [128, 128, 768])
        else:
            put(hard, o - 48, o + 48)
        if cls in ("move_rope", "keyframe_rope") and kv.get("NextKey") in byname:
            q = np.array(byname[kv["NextKey"]])
            sag = min(float(kv.get("Slack", "25") or 25), 256.0)
            for t in np.linspace(0, 1, max(2, int(np.linalg.norm(q - o) / C) + 2)):
                m = o + (q - o) * t
                put(hard, m - [32, 32, 32 + sag], m + 32)
                put(real, m - [32, 32, 32 + sag], m + 32)
        if cls.startswith(EYES) and not cls.startswith("info_node_air"):
            eyes.append(o + [0, 0, 0 if cls == "sky_camera" else 64])
        if cls == "light_environment":
            yaw = math.radians(float((kv.get("angles", "0 0 0").split() + ["0", "0"])[1]))
            pitch = math.radians(float(kv.get("pitch", "-90")))
            sun = -np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    lab, nl = ndimage.label(~block)
    edge = set()
    for f in (lab[0], lab[-1], lab[:, 0], lab[:, -1], lab[:, :, 0], lab[:, :, -1]):
        edge |= set(int(v) for v in np.unique(f))
    edge.discard(0)
    void = np.isin(lab, list(edge))
    del lab
    # the air that looks straight up at a sky lid
    under = np.zeros(shape, dtype=bool)
    st = np.zeros(shape[:2], dtype=np.int8)
    for z in range(shape[2] - 1, -1, -1):
        bz = block[:, :, z]
        under[:, :, z] = ~bz & (st == 1)
        st = np.where(bz, np.where(lid[:, :, z], 1, 2), st).astype(np.int8)
    # the distances kept from everything
    hs, hu = int(round(a.side / C)), int(round(a.above / C))
    near = ndimage.maximum_filter(hard, size=(2 * hs + 1, 2 * hs + 1, 1))
    grown = near.copy()
    for dz in range(1, hu + 1):
        grown[:, :, dz:] |= near[:, :, :-dz]
    for dz in range(1, hs + 1):
        grown[:, :, :-dz] |= near[:, :, dz:]
    cand = void & ~grown & ~under
    print("inside the sky box: %d x %d x %d; %.1f M cells of %d: %.0f%% air the outside reaches, of it %.0f%% clear of everything" % (
        hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], block.size / 1e6, C, 100.0 * void.sum() / block.size, 100.0 * cand.sum() / max(1, void.sum())))
    # lines of sight
    G.update(lo=lo.astype(np.float32), n=n.astype(np.int32), C=np.float32(C), opaque=opaque.ravel(), real=real.ravel(), cand=cand.ravel())
    E = np.array(eyes)
    ix = np.floor((E - lo) / C).astype(int)
    ok = ((ix >= 0) & (ix < n)).all(axis=1)
    E, ix = E[ok], ix[ok]
    E = E[~opaque[ix[:, 0], ix[:, 1], ix[:, 2]]]
    key = np.unique(np.floor(E / 64.0).astype(int), axis=0, return_index=True)[1]
    E = E[np.sort(key)]
    # ... and everywhere a player can walk to from them (an eye every other cell each way, 64 over the floor)
    seeds = np.floor((np.array(eyes) - [0, 0, 48] - lo) / C).astype(int)
    seeds = seeds[((seeds >= 0) & (seeds < n)).all(axis=1)]
    W = walk(psolid, seeds)
    Wa = W[(W[:, 0] % 2 == 0) & (W[:, 1] % 2 == 0)]
    Wb = W[(W[:, 0] % 2 == 1) & (W[:, 1] % 2 == 1)]
    feet = lambda q: (q + [0.5, 0.5, 0.0]) * C + lo + [0, 0, 64]
    places = len(E)
    E = np.concatenate([E, feet(Wa)])
    step = C / 2.0
    if a.load:
        zz = np.load(a.load)
        seen = np.unpackbits(zz["seen"])[:block.size].reshape(shape).astype(bool)
        prot = np.unpackbits(zz["prot"])[:block.size].reshape(shape).astype(bool)
        sun = None
    else:
        seen, prot = cast(E, sphere(a.rays), step, a.far, a.workers)
        seen, prot = seen.reshape(shape), prot.reshape(shape)
    print("%d places people are and %d more they can walk to (%d cells of floor), %d lines from each: of the clear air %.0f%% is seen at all, %.0f%% is on a line to something real" % (
        places, len(E) - places, len(W), a.rays, 100.0 * seen.sum() / max(1, cand.sum()), 100.0 * prot.sum() / max(1, cand.sum())))
    if sun is not None:
        # from every real cell next to air, toward the sun: a line that ends on something real is a shadow to keep
        edge_cells = real & ndimage.binary_dilation(~block)
        P = (np.argwhere(edge_cells) + 0.5) * C + lo
        P = P[::2] + sun * C * 1.5
        s2, p2 = cast(P, sun[None, :], step, a.far, a.workers, per=200000)
        prot |= p2.reshape(shape)
        print("the sun (%.2f %.2f %.2f): %d surface cells looked from; the clear air on a shadow's line: %.1f%%" % (sun[0], sun[1], sun[2], len(P), 100.0 * p2.sum() / max(1, cand.sum())))
    sizes = [int(v) for v in a.sizes.split(",")]

    def make():
        fill = cand & ~ndimage.maximum_filter(prot, size=2 * a.grow + 1)
        bx = boxes_of(fill, sizes, 100000)
        bx = sorted(bx, key=lambda b: -(b[3] - b[0]) * (b[4] - b[1]) * (b[5] - b[2]))[:a.most]
        took = np.zeros(shape, dtype=bool)
        for b in bx:
            took[b[0]:b[3], b[1]:b[4], b[2]:b[5]] = True
        return fill, bx, took
    fill, bx, took = make()
    if a.check:
        # other eyes (other cells of floor, crouched), other directions: what they find on a line to something real is
        # cleared too; then a third set gives the verdict
        for turn, part, name in ((1.234, Wb[::2], "second"), (2.468, Wb[1::2], "third")):
            G["cand"] = took.ravel()
            E2 = feet(part) + np.array([0.0, 0.0, -18.0])
            s2, p2 = cast(E2, sphere(a.rays // 2 + 77, turn), step, a.far, a.workers)
            found = int(p2.sum())
            print("check, a %s set of lines (%d from each of %d other places): cells of a block on a line to something real: %d%s" % (
                name, a.rays // 2 + 77, len(E2), found, " (cleared, blocks cut again)" if found else ""))
            if found:
                prot |= p2.reshape(shape)
                fill, bx, took = make()
    print("%d blocks: %.0f%% of the air the outside reaches is now solid (%.0f%% of what may be filled)" % (len(bx), 100.0 * took.sum() / max(1, void.sum()), 100.0 * took.sum() / max(1, fill.sum())))
    if a.save:
        np.savez_compressed(a.save, lo=lo, n=n, C=C, void=np.packbits(void), took=np.packbits(took), block=np.packbits(block), prot=np.packbits(prot), seen=np.packbits(seen),
                            fill=np.packbits(fill), boxes=np.array(bx))
    world = [tuple(int(round(lo[k % 3] + b[k] * C)) for k in range(6)) for b in bx]
    if a.list:
        for wb in sorted(world, key=lambda q: -(q[3] - q[0]) * (q[4] - q[1]) * (q[5] - q[2]))[:40]:
            print("  x %d..%d y %d..%d z %d..%d" % (wb[0], wb[3], wb[1], wb[4], wb[2], wb[5]))
    if a.check:
        # each block against the map itself, by the brushes' and entities' own boxes (not the grid)
        bad = 0
        for wb in world:
            wlo, whi = np.array(wb[:3], dtype=float), np.array(wb[3:], dtype=float)
            for b in rest:
                if all(q in NOTHING for q in b["mats"]) and not b["skin"]:
                    continue
                if (b["lo"] < whi - 0.5).all() and (b["hi"] > wlo + 0.5).all():
                    if b["skin"]:
                        P = np.concatenate([S.reshape(-1, 3) for S in b["skin"]])
                        if not ((P > wlo).all(axis=1) & (P < whi).all(axis=1)).any():
                            continue
                    elif not all(((nn * np.where(nn > 0, wlo, whi)).sum() - dd) < -0.5 for nn, dd in b["planes"]):
                        continue      # (the block's nearest corner is outside one of the brush's planes: they do not meet)
                    bad += 1
            for cls, kv in d["points"]:
                o = np.array(kv["_o"])
                if (o > wlo - 32).all() and (o < whi + 32).all():
                    bad += 1
        print("check: brushes, displacements or entities in or against a block: %d" % bad)
    if a.dry or not a.out:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    import map_build
    v = map_build.Vmf()
    sky = "tools/toolsskybox"
    nd = map_build.MAT["nodraw"]
    covered = took      # (a face wholly against another block, or against the sky box, is never drawn)
    names = (("west", 0, 0), ("south", 1, 0), ("bottom", 2, 0), ("east", 0, 1), ("north", 1, 1), ("top", 2, 1))
    drawn = 0
    for b, wb in zip(bx, world):
        mats = {}
        for name, ax, far in names:
            sl = [slice(b[0], b[3]), slice(b[1], b[4]), slice(b[2], b[5])]
            k = b[ax + 3] if far else b[ax] - 1
            hidden = k < 0 or k >= shape[ax]
            if not hidden:
                sl[ax] = slice(k, k + 1)
                hidden = bool(covered[tuple(sl)].all())
            mats[name] = nd if hidden else sky
            drawn += not hidden
        v.world_box(wb, sky, top=mats["top"], bottom=mats["bottom"], vis=VIS, faces={q: mats[q] for q in ("west", "south", "east", "north")})
    print("%d of the blocks' %d faces meet air and are sky; the rest lie against the sky box or another block (nodraw)" % (drawn, 6 * len(bx)))
    with tempfile.TemporaryDirectory() as tmp:
        piece, empty = os.path.join(tmp, "fill.vmf"), os.path.join(tmp, "empty.vmf")
        open(piece, "w").write(v.text())
        open(empty, "w").write('versioninfo\n{\n\t"editorversion" "400"\n}\nvisgroups\n{\n}\nworld\n{\n\t"id" "1"\n\t"classname" "worldspawn"\n}\n')
        r = subprocess.run([sys.executable, os.path.join(here, "map_owner_delta.py"), empty, piece, a.vmf, a.out], capture_output=True, text=True)
        print((r.stdout or r.stderr).strip())
        if r.returncode:
            sys.exit("STOP: map_owner_delta.py failed")
    print("written: " + a.out)


if __name__ == "__main__":
    main()
