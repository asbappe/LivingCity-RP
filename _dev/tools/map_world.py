#!/usr/bin/env python3
"""Big, solid func_detail walls, floors and ceilings made world brushes again, so vvis can see that they block the view
(the owner, 29 November, of City 18's full vis: "we've been on Portal Flow for like 6 hours and barely at 65%"). The
decompile has most of its walls, floors and ceilings as func_detail, which vvis looks straight through: from nearly
anywhere it saw through the buildings into the space inside the sky box and on to almost everything else.

    python3 map_world.py IN.vmf OUT.vmf [--min 128] [--dry]

A func_detail brush becomes a world brush when it is a wall, floor or ceiling (two of its three sizes --min or more)
and none of these: a displacement; one with a face vbsp sees through (material_facts.json, map_leak.seals: glass,
grates, fences, gates, water) or a face that seals nothing (clip, trigger, hint...); one an areaportal passes through
or touches (it could cut the portal); one with an entity's origin inside it (a light, a node or a prop in solid would
be dropped or misbehave). It looks and collides exactly as before; it now cuts the map into leaves and blocks vvis's
view. A brush entity left with no brush is removed. Check afterwards: map_areas.py and map_leak.py --void all
--entities.

NOT FOR CITY 18 (the owner's compile of 29 November): every world brush adds leaves, and the 277 this made there took
the map from 30,656 portals past vvis's limit of 32,768. City 18's slow vis is answered by map_fill.py."""
import argparse
import re

import numpy as np

import map_leak as ml


def planes_of(body):
    pls = [np.array([float(x) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", p)][:9]).reshape(3, 3) for p in re.findall(r'"plane" "([^"]+)"', body)]
    P = np.array([q for pl in pls for q in pl])
    cen = P.mean(axis=0)
    out = []
    for pl in pls:
        nn = np.cross(pl[1] - pl[0], pl[2] - pl[0])
        L = np.linalg.norm(nn)
        if L == 0:
            continue
        nn = nn / L
        d = nn.dot(pl[0])
        if nn.dot(cen) - d > 0:
            nn, d = -nn, -d
        out.append((nn, d))
    return P.min(axis=0), P.max(axis=0), out


def main():
    ap = argparse.ArgumentParser(description="Make big solid func_detail brushes world brushes again.")
    ap.add_argument("vmf")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--min", type=float, default=128.0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    text = open(a.vmf, encoding="utf-8", errors="surrogateescape", newline="").read()
    eol = "\r\n" if "\r\n" in text[:2000] else "\n"
    w = text.index(eol + "world" + eol)
    we = text.index(eol + "}" + eol, w)
    ents = []
    pos = we
    pat_ent = re.compile(re.escape(eol) + r"entity" + re.escape(eol) + r"\{" + re.escape(eol) + r".*?" + re.escape(eol) + r"\}(?=" + re.escape(eol) + ")", re.S)
    for m in pat_ent.finditer(text, we):
        ents.append((m.start() + len(eol), m.end()))
    portals, points = [], []
    for s0, e0 in ents:
        b = text[s0:e0]
        c = re.search(r'"classname" "([^"]+)"', b)
        c = c.group(1) if c else ""
        if c.startswith("func_areaportal"):
            nums = [float(x) for p in re.findall(r'"plane" "([^"]+)"', b) for x in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", p)]
            P = np.array(nums).reshape(-1, 3)
            portals.append((P.min(axis=0) - 2, P.max(axis=0) + 2))
        elif "\tsolid" not in b:
            o = re.search(r'"origin" "([^"]+)"', b)
            if o:
                try:
                    points.append([float(v) for v in o.group(1).split()[:3]])
                except ValueError:
                    pass
    points = np.array(points)
    pat = re.compile(r'\tsolid' + re.escape(eol) + r'\t\{' + re.escape(eol) + r'.*?' + re.escape(eol) + r'\t\}' + re.escape(eol), re.S)
    move, kept = [], {"displacement": 0, "see-through or tool face": 0, "small": 0, "by an areaportal": 0, "an entity inside": 0}
    for s0, e0 in ents:
        b = text[s0:e0]
        if '"classname" "func_detail"' not in b:
            continue
        for m in pat.finditer(text, s0, e0):
            body = m.group(0)
            if "dispinfo" in body:
                kept["displacement"] += 1
                continue
            mats = [x.lower() for x in re.findall(r'"material" "([^"]+)"', body)]
            if not ml.seals(mats) or any(q in ml.SEE_FACT for q in mats):
                kept["see-through or tool face"] += 1
                continue
            lo, hi, planes = planes_of(body)
            if sorted(hi - lo)[1] < a.min:
                kept["small"] += 1
                continue
            if any((lo <= ph).all() and (hi >= pl).all() for pl, ph in portals):
                kept["by an areaportal"] += 1
                continue
            if len(points):
                near = points[((points >= lo - 1) & (points <= hi + 1)).all(axis=1)]
                if any(all(nn.dot(p) - d < 1.0 for nn, d in planes) for p in near):
                    kept["an entity inside"] += 1
                    continue
            move.append((m.start(), m.end()))
    print("%d func_detail brushes made world brushes; kept as detail: %s" % (len(move), ", ".join("%s %d" % kv for kv in kept.items())))
    if a.dry or not a.out:
        return
    blocks = [text[s:e] for s, e in move]
    for s, e in sorted(move, reverse=True):
        text = text[:s] + text[e:]
    # func_detail entities left with no brush go
    emptied = 0
    for m in sorted(pat_ent.finditer(text), key=lambda m: m.start(), reverse=True):
        b = m.group(0)
        if '"classname" "func_detail"' in b and "\tsolid" not in b:
            text = text[:m.start()] + text[m.end():]
            emptied += 1
    w = text.index(eol + "world" + eol)
    we = text.index(eol + "}" + eol, w)
    text = text[:we + len(eol)] + "".join(blocks) + text[we + len(eol):]
    open(a.out, "w", encoding="utf-8", errors="surrogateescape", newline="").write(text)
    print("func_detail entities left empty and removed: %d" % emptied)
    print("written: " + a.out)


if __name__ == "__main__":
    main()
