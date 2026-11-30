#!/usr/bin/env python3
"""Where a compiled map spends its vertices: the data and the page of the interactive 3D map the owner asked for (30
November: "can you make a 3D heatmap of the most intensive vertices/brush areas in the map? ... I don't know where the
biggest offenders are").

    python3 map_heat.py MAP.bsp MAP.vmf OUTDIR

MAP.bsp is MAP.vmf compiled by vbsp (map_compile.py vbsp). Written to OUTDIR: cells128.json, cells256.json and
cells512.json (one block of the map a line: its corner x y z, the vertices in it that a face uses, the faces, the brushes,
and the two textures most of its vertices are on), edges.json (the map's longer edges, without the sky box's own, to find
one's way) and c18-vertex-map.html (map_heat_page.html with the map's numbers put in). Publish the page with the four
data files beside it (the Artifact tool; the owner's page is claude.ai/artifact/QGM2h4voDsM6qTdyJgYvmA: publish to that
address so their link stays).

What is counted: the vertices a drawn face uses. The compiled map's vertex lump holds about a quarter more that nothing
uses (left over where vbsp joined faces again): vbsp++ drops those by itself when the limit is reached (-cullverts
does it always), so they are not what fills a map. Needs numpy."""
import collections
import json
import os
import re
import sys

import numpy as np

import map_fill as mf
import map_viscluster as mv

HERE = os.path.dirname(os.path.abspath(__file__))
BSP, VMF, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
b = mv.Bsp(BSP)
V = np.frombuffer(b.lump(3), dtype="<f4").reshape(-1, 3).astype(np.float64)
E = np.frombuffer(b.lump(12), dtype="<u2").reshape(-1, 2)
SE = np.frombuffer(b.lump(13), dtype="<i4")
F = np.frombuffer(b.lump(7), dtype=np.dtype([("planenum", "<u2"), ("side", "u1"), ("onNode", "u1"), ("firstedge", "<i4"), ("numedges", "<i2"), ("texinfo", "<i2"),
                                             ("dispinfo", "<i2"), ("fog", "<i2"), ("styles", "4u1"), ("lightofs", "<i4"), ("area", "<f4"), ("lmmins", "2<i4"),
                                             ("lmsize", "2<i4"), ("origFace", "<i4"), ("numPrims", "<u2"), ("firstPrim", "<u2"), ("smooth", "<u4")]))
TI = np.frombuffer(b.lump(6), dtype=np.dtype([("tv", "8<f4"), ("lv", "8<f4"), ("flags", "<i4"), ("texdata", "<i4")]))
TD = np.frombuffer(b.lump(2), dtype=np.dtype([("refl", "3<f4"), ("name", "<i4"), ("dims", "4<i4")]))
table = np.frombuffer(b.lump(44), dtype="<i4"); sdata = b.lump(43)
names = [sdata[o:sdata.index(b"\0", o)].decode("latin1").lower() for o in table]
def matname(n):
    if n.startswith("maps/"): n = re.sub(r"_-?\d+_-?\d+_-?\d+$", "", n.split("/", 2)[2])
    return n
# each face's corners; how many faces use each vertex
fv, fm = [], []
deg = np.zeros(len(V), dtype=np.int64)
for f in F:
    se = SE[f["firstedge"]:f["firstedge"] + f["numedges"]]
    idx = np.where(se >= 0, E[np.abs(se), 0], E[np.abs(se), 1])
    fv.append(idx); fm.append(matname(names[TD[TI[f["texinfo"]]["texdata"]]["name"]]))
    np.add.at(deg, np.unique(idx), 1)
used = deg > 0
print("vertices %d (used by a face: %d); faces %d; edges %d" % (len(V), used.sum(), len(F), len(E)))
mats = sorted(set(fm)); mi = {m: k for k, m in enumerate(mats)}
d = mf.read(VMF)
brushes = [(bb["lo"] + bb["hi"]) / 2 for bb in d["brushes"] if not mf.is_box(bb) and bb["cls"] != "func_viscluster"]
BC = np.array(brushes)
total_by_mat = collections.Counter()
for idx, m in zip(fv, fm):
    u = np.unique(idx)
    total_by_mat[m] += float((1.0 / deg[u]).sum())
res = {}
for size in (128, 256, 512):
    cv = collections.Counter(map(tuple, np.floor(V[used] / size).astype(int).tolist()))
    cf = collections.Counter(); cm = collections.defaultdict(collections.Counter)
    for idx, m in zip(fv, fm):
        u = np.unique(idx)
        cf[tuple(np.floor(V[idx].mean(axis=0) / size).astype(int).tolist())] += 1
        cells = np.floor(V[u] / size).astype(int)
        w = 1.0 / deg[u]
        for c, ww in zip(map(tuple, cells.tolist()), w): cm[c][m] += ww
    cb = collections.Counter(map(tuple, np.floor(BC / size).astype(int).tolist()))
    rows = []
    for c in set(cv) | set(cb):
        top = [mi[m] for m, _ in cm[c].most_common(2)] if c in cm else []
        rows.append([c[0] * size, c[1] * size, c[2] * size, cv.get(c, 0), cf.get(c, 0), cb.get(c, 0)] + top)
    rows.sort(key=lambda r: -r[3])
    res[size] = rows
    with open(OUT + "/cells%d.json" % size, "w") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]\n")
    vs = np.array([r[3] for r in rows])
    print("cells of %d: %d with something; vertices in the busiest %d; cells over 50: %d; over 100: %d; over 200: %d" % (size, len(rows), vs.max(), (vs > 50).sum(), (vs > 100).sum(), (vs > 200).sum()))
# the map's lines, for finding one's way: the longer edges
P1, P2 = V[E[:, 0]], V[E[:, 1]]
L = np.linalg.norm(P2 - P1, axis=1)
keep = L >= 96
ed = np.round(np.hstack([P1[keep], P2[keep]])).astype(int)
ed = np.unique(ed, axis=0)
vlo, vhi = np.floor(V[used].min(axis=0)), np.ceil(V[used].max(axis=0))
on = np.zeros(len(ed), dtype=bool)
for k in range(3):
    for v in (vlo[k], vhi[k]):        # (an edge lying on one of the sky box's own walls)
        on |= (np.abs(ed[:, k] - v) <= 1) & (np.abs(ed[:, 3 + k] - v) <= 1)
ed = ed[~on]
with open(OUT + "/edges.json", "w") as fh:
    fh.write("[\n" + ",\n".join(json.dumps(r, separators=(",", ":")) for r in ed.tolist()) + "\n]\n")
print("edges kept (96 long or more): %d of %d" % (len(ed), len(E)))
tot = int(used.sum())
summary = {"vertices": tot, "raw_vertices": int(len(V)), "limit": 65536, "faces": int(len(F)), "brushes": int(len(BC)), "materials": mats,
           "by_material": [[m, round(v)] for m, v in total_by_mat.most_common(14)],
           "lo": np.floor(V[used].min(axis=0)).astype(int).tolist(), "hi": np.ceil(V[used].max(axis=0)).astype(int).tolist()}
page = open(os.path.join(HERE, "map_heat_page.html")).read()
page = page.replace("/*SUMMARY*/null/*END*/", json.dumps(summary, separators=(",", ":"))).replace("MAPNAME", os.path.basename(VMF)[:-4])
open(OUT + "/c18-vertex-map.html", "w").write(page)
print("by material:", [(m.split("/")[-1], round(v)) for m, v in total_by_mat.most_common(8)])
print("box of the vertices:", summary["lo"], summary["hi"])
for f in sorted(os.listdir(OUT)):
    if f.endswith((".json", ".html")):
        print("  %s %d KB" % (f, os.path.getsize(OUT + "/" + f) // 1024))
