#!/usr/bin/env python3
"""Close the open edges of a map's sky lids with sky walls standing on the roofs beside them (the owner's City 18, 29
November: its full vis ran six hours to 65%; the streets under its sky lids looked out over the lids' open edges into
the empty space above the roofs, and from there vvis saw nearly everything).

    python3 map_lidwalls.py IN.vmf OUT.vmf [--dry] [--list]

A sky lid is a world brush whose underside is sky. Each of its four edges is walked every 16 units; at each step the
columns 8 to 64 out from the edge are read in turn (only what seals counts: map_leak.seals):
  - something there stands as high as the lid's underside: the strip between it and the edge is capped at the lid's
    height (right at the edge: nothing needed);
  - else the highest roof or wall top under the lid's height among them: a sky wall from it up to the lid's top,
    reaching out over that column (so no slit is left between the wall and the roof it stands on);
  - nothing at all out there: the city's outer side: a sky wall from what is under the edge inside up.
Nothing is needed where a wall stands right under the edge, inside, up to the lid. The face toward the lid and the
underside are sky, the rest nodraw. The walls go in a visgroup "LC: sky walls closing the lids' edges (map_lidwalls.py)";
brushes are only added. Needs numpy.

Not in City 18's file: its walls were never seen in game, and map_fill.py does the job without changing what a player
sees (it fills only air off every line of sight to something real)."""
import argparse
import os
import re
import subprocess
import sys
import tempfile

import numpy as np

import map_leak as ml

STEP = 16
T = 16


def brushes(path):
    out = []
    text = open(path, encoding="utf-8", errors="replace").read()
    w = text.index("\nworld")
    end = text.index("\nentity", w)
    for m in re.finditer(r'\tsolid\r?\n\t*\{(.*?)\n\t\}', text[w:end], re.S):
        body = m.group(1)
        if "dispinfo" in body:
            continue
        mats = [x.lower() for x in re.findall(r'"material" "([^"]+)"', body)]
        if not ml.seals(mats):
            continue
        pls = [np.array([float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", p)][:9]).reshape(3, 3) for p in re.findall(r'"plane" "([^"]+)"', body)]
        P = np.array([q for pl in pls for q in pl])
        cen = P.mean(axis=0)
        planes, lid = [], False
        for pl, mat in zip(pls, mats):
            nn = np.cross(pl[1] - pl[0], pl[2] - pl[0])
            L = np.linalg.norm(nn)
            if L == 0:
                continue
            nn = nn / L
            d = nn.dot(pl[0])
            if nn.dot(cen) - d > 0:
                nn, d = -nn, -d
            planes.append((nn, d))
            if "skybox" in mat and nn[2] < -0.9:
                lid = True
        lo, hi = P.min(axis=0), P.max(axis=0)
        out.append({"lo": lo, "hi": hi, "planes": planes, "lid": lid,
                    "box": sorted(hi - lo)[1] > 5000})      # (the sky box's own six brushes: they close nothing here)
    return out


class Columns:
    def __init__(self, bs):
        self.bs = bs
        self.lo = np.array([b["lo"] for b in bs])
        self.hi = np.array([b["hi"] for b in bs])

    def at(self, x, y):
        k = np.where((self.lo[:, 0] <= x) & (self.hi[:, 0] >= x) & (self.lo[:, 1] <= y) & (self.hi[:, 1] >= y))[0]
        out = []
        for i in k:
            t0, t1, ok = -1e9, 1e9, True
            for nn, d in self.bs[i]["planes"]:
                a = nn[0] * x + nn[1] * y - d
                if abs(nn[2]) < 1e-9:
                    if a > 0.01:
                        ok = False
                        break
                elif nn[2] > 0:
                    t1 = min(t1, -a / nn[2])
                else:
                    t0 = max(t0, -a / nn[2])
            if ok and t0 < t1 - 0.01:
                out.append((t0, t1))
        return sorted(out)


def walls_for(cols, lid):
    x1, y1, zb = lid["lo"]
    x2, y2, zt = lid["hi"]
    out = []
    edges = (("south", "y", y1, x1, x2, -1), ("north", "y", y2, x1, x2, 1), ("west", "x", x1, y1, y2, -1), ("east", "x", x2, y1, y2, 1))
    for name, ax, at, a1, a2, sgn in edges:
        runs = []
        a = a1
        while a < a2:
            b = min(a + STEP, a2)
            m = (a + b) / 2.0

            def pt(d):
                return (m, at + sgn * d) if ax == "y" else (at + sgn * d, m)
            fix = None
            if not any(t1 >= zb - 0.5 and t0 <= zb - 32 for t0, t1 in cols.at(*pt(-8))):
                best, bd = None, None
                for d in (8, 16, 24, 32, 40, 48, 64):
                    iv = cols.at(*pt(d))
                    if any(t1 >= zb - 0.5 for t0, t1 in iv):
                        fix = None if (d == 8 or (best is not None and best >= zb - 0.5)) else ("cap", zb, d - 8)
                        break
                    below = [t1 for t0, t1 in iv if t1 <= zb + 0.5]
                    if below and (best is None or max(below) > best):
                        best, bd = max(below), d
                else:
                    if best is not None:
                        fix = ("wall", int(np.floor(best / 8.0) * 8), bd + 8)
                    else:
                        inside = [t1 for t0, t1 in cols.at(*pt(-8)) if t1 <= zb + 0.5]
                        if inside:
                            fix = ("wall", int(np.floor(max(inside) / 8.0) * 8), T)
                if fix is not None and fix[0] == "wall" and fix[1] >= zb - 0.5:
                    fix = None
                if fix is not None and fix[2] < 1:
                    fix = None
            if fix is not None:
                key = (fix[0], fix[1], fix[2])
                if runs and runs[-1][2] == key and runs[-1][1] == a:
                    runs[-1][1] = b
                else:
                    runs.append([a, b, key])
            a = b
        for ra, rb, (kind, h, reach) in runs:
            reach = int(reach)
            z0 = int(zb) if kind == "cap" else h
            if ax == "y":
                box = (ra, at, z0, rb, at + reach, zt) if sgn > 0 else (ra, at - reach, z0, rb, at, zt)
                inward = "south" if sgn > 0 else "north"
            else:
                box = (at, ra, z0, at + reach, rb, zt) if sgn > 0 else (at - reach, ra, z0, at, rb, zt)
                inward = "west" if sgn > 0 else "east"
            out.append((tuple(int(round(v)) for v in box), inward, "%s edge (%s)" % (name, kind)))
    return out


def main():
    ap = argparse.ArgumentParser(description="Close the open edges of a map's sky lids with sky walls.")
    ap.add_argument("vmf")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    bs = brushes(a.vmf)
    cols = Columns([b for b in bs if not b["box"]])
    lids = [b for b in bs if b["lid"] and not b["box"]]
    walls = []
    for lid in lids:
        walls += walls_for(cols, lid)
    walls = [w for w in walls if all(w[0][k + 3] - w[0][k] >= 1 for k in range(3))]
    print("%d sealing world brushes, %d sky lids; %d sky walls to close their open edges" % (len(bs), len(lids), len(walls)))
    if a.list:
        for box, face, edge in walls:
            print("  %s: x %d..%d y %d..%d z %d..%d" % (edge, box[0], box[3], box[1], box[4], box[2], box[5]))
    if a.dry or not a.out:
        return
    here = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, here)
    import map_build
    v = map_build.Vmf()
    nd = map_build.MAT["nodraw"]
    for box, face, edge in walls:
        v.world_box(box, nd, top=nd, bottom="tools/toolsskybox", vis="LC: sky walls closing the lids' edges (map_lidwalls.py)", faces={face: "tools/toolsskybox"})
    with tempfile.TemporaryDirectory() as tmp:
        piece = os.path.join(tmp, "walls.vmf")
        empty = os.path.join(tmp, "empty.vmf")
        open(piece, "w").write(v.text())
        open(empty, "w").write('versioninfo\n{\n\t"editorversion" "400"\n}\nvisgroups\n{\n}\nworld\n{\n\t"id" "1"\n\t"classname" "worldspawn"\n}\n')
        r = subprocess.run([sys.executable, os.path.join(here, "map_owner_delta.py"), empty, piece, a.vmf, a.out], capture_output=True, text=True)
        print((r.stdout or r.stderr).strip())
        if r.returncode:
            sys.exit("STOP: map_owner_delta.py failed")
    print("written: " + a.out)


if __name__ == "__main__":
    main()
