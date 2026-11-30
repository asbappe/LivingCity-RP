#!/usr/bin/env python3
"""Run the owner's own map compilers (vbsp++ and vvis++, Windows programs) in a chat, under Wine, to count a map's leaves
and portals and to time its vis BEFORE a file is sent (the owner's City 18, 30 November: two files sent on a guess both
passed vvis's limit of 32,768 portals; with this the right answer was found in an afternoon).

    python3 map_compile.py setup FILE.vmf        the game folder: gameinfo.txt and this map's materials
    python3 map_compile.py vbsp FILE.vmf         compile it: clusters, portals, the errors that matter
    python3 map_compile.py vvis FILE [--fast] [--limit SECONDS]       its vis: time, or how far it got
    python3 map_compile.py counts A.bsp [B.bsp ...]                    each compiled map against the engine's limits, and their sum

What it needs, once in a chat:
  - Wine:  apt-get update && apt-get install -y --no-install-recommends wine64 wine
  - the two programs, from the owner (they are not ours to keep in the repo): ask for
        zip -j ~/c18_for_claude.zip ~/.local/share/Steam/steamapps/common/GarrysMod/bin/win64/vbsp++.exe \\
            ~/.local/share/Steam/steamapps/common/GarrysMod/bin/win64/vvis++.exe ~/mapwork/gma/maps/NAME.prt
    unzip it in a folder of its own and name that folder in LC_COMPILERS.
  - the map's materials: 'setup' takes Valve's own .vmt files from dl/ValveVMTs (map_assets.py's list) and writes a plain
    stand-in for a material that is not Valve's. vbsp reads from them what a brush is to it (see-through, sky, nodraw,
    a clip, water...); the textures themselves are not needed ("Failed to find texture on disk" is harmless here, and so
    is every "unable to load" of a model).
Check a new setup against the owner's own compile: the first three lines of their .prt (PRT1, clusters, portals) must be
the same as here. City 18 matched to the leaf once the stand-in for "black_outline" (Garry's Mod's own, see-through) was
made see-through: SEE_THROUGH below. Wine is started with a clean environment and a prefix under the home folder (with
the chat's own environment it stopped with "free(): invalid pointer")."""
import argparse
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.expanduser(os.environ.get("LC_COMPILE_DIR", "~/.cache/lc_compile"))
GAME = os.path.join(ROOT, "garrysmod")
SEE_THROUGH = {"black_outline"}      # (not Valve's: stand-ins that must be see-through to match the owner's compile)


def wine(tool, args, timeout=None):
    exe = os.path.join(os.environ.get("LC_COMPILERS", ""), tool + ".exe")
    if not os.path.exists(exe):
        sys.exit("STOP: %s.exe not found: name the folder holding the owner's compilers in LC_COMPILERS (see this tool's first lines)" % tool)
    win = ["Z:" + a.replace("/", "\\") if a.startswith("/") else a for a in args]
    env = {"HOME": os.path.expanduser("~"), "PATH": "/usr/bin:/bin", "WINEPREFIX": os.path.join(ROOT, "wineprefix"), "WINEDEBUG": "-all"}
    os.makedirs(ROOT, exist_ok=True)
    try:
        r = subprocess.run(["/usr/lib/wine/wine64", exe] + win, capture_output=True, text=True, errors="replace", env=env, timeout=timeout, cwd=os.path.dirname(exe))
        return r.stdout.replace("\r", ""), True
    except subprocess.TimeoutExpired as e:
        subprocess.run(["pkill", "-f", tool + ".exe"], capture_output=True)
        out = e.stdout or ""
        return (out.decode("utf-8", "replace") if isinstance(out, bytes) else out).replace("\r", ""), False


def setup(vmf):
    sys.path.insert(0, HERE)
    import map_assets
    got = map_assets.lists(os.path.join(HERE, "dl"), False)
    if not got:
        sys.exit("STOP: the list of Valve's materials is not here and could not be fetched (map_assets.py)")
    repo, index = got["ValveVMTs"]
    _models, mats = map_assets.read_vmf(vmf)
    order = ("hl2", "episodic", "ep2", "lostcoast", "hl2mp", "cstrike", "garrysmod")
    paths, miss = {}, []
    for m in sorted(mats):
        hit = index.get("materials/" + m + ".vmt") or index.get(m + ".vmt")
        if hit:
            paths[m] = hit[next((g for g in order if g in hit), sorted(hit)[0])]
        else:
            miss.append(m)
    tmp = os.path.join(ROOT, "vmt")
    os.makedirs(tmp, exist_ok=True)
    lst = os.path.join(ROOT, "paths.txt")
    open(lst, "w").write("\n".join(sorted(set(paths.values()))) + "\n")
    r = subprocess.run(["git", "-C", repo, "--work-tree=" + tmp, "checkout", "HEAD", "--pathspec-from-file=" + lst], capture_output=True, text=True)
    subprocess.run(["git", "-C", repo, "read-tree", "--empty"], capture_output=True)
    if r.returncode:
        sys.exit("STOP: Valve's material files could not be fetched: " + r.stderr.strip()[-200:])
    for m, p in paths.items():
        dst = os.path.join(GAME, "materials", m + ".vmt")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(tmp, p), dst)
    for m in miss:
        dst = os.path.join(GAME, "materials", m.lstrip("/") + ".vmt")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        see = any(m.lstrip("/") == s for s in SEE_THROUGH)
        open(dst, "w").write('"%s"\n{\n\t"$basetexture" "%s"\n%s}\n' % ("UnlitGeneric" if see else "LightmappedGeneric", m.lstrip("/"), '\t"$translucent" 1\n' if see else ""))
    open(os.path.join(GAME, "gameinfo.txt"), "w").write(
        '"GameInfo"\n{\n\tgame\t"Garry\'s Mod"\n\ttitle\t""\n\ttype\tmultiplayer_only\n\tFileSystem\n\t{\n\t\tSteamAppId\t4000\n\t\tSearchPaths\n\t\t{\n\t\t\tgame\t|gameinfo_path|.\n\t\t}\n\t}\n}\n')
    print("game folder %s: %d of Valve's materials, %d stand-ins (%s)" % (GAME, len(paths), len(miss), ", ".join(miss[:12])))


def vbsp(vmf):
    """{'ok', 'clusters', 'portals', 'errors', 'seconds'}; the whole log beside the map, NAME.vbsp.log."""
    base = os.path.abspath(vmf)[:-4]
    for ext in (".prt", ".bsp"):
        if os.path.exists(base + ext):
            os.remove(base + ext)
    t0 = time.time()
    log, _ = wine("vbsp++", ["-game", GAME, base + ".vmf"], timeout=3600)
    open(base + ".vbsp.log", "w").write(log)
    out = {"ok": False, "clusters": None, "portals": None, "seconds": time.time() - t0,
           "errors": [ln for ln in log.split("\n") if re.search(r"areaportal brush|LEAKED|leaked|MAX_MAP|Error|overflow|FloatPlane", ln) and "texture" not in ln][:8]}
    if os.path.exists(base + ".prt") and os.path.exists(base + ".bsp"):
        head = open(base + ".prt").read(64).replace("\r", "").split("\n")
        out.update(ok=True, clusters=int(head[1]), portals=int(head[2]))
    return out


def vvis(base, fast=False, limit=None):
    """{'done', 'seconds', 'flow' (how far PortalFlow got, in tenths), 'average' (clusters visible), 'errors'}"""
    base = os.path.abspath(base)
    base = base[:-4] if base.endswith((".vmf", ".bsp")) else base
    t0 = time.time()
    log, ended = wine("vvis++", ["-game", GAME] + (["-fast"] if fast else []) + [base], timeout=limit)
    open(base + ".vvis.log", "w").write(log)
    flow = re.findall(r"PortalFlow:\s+([0-9.]+)", log)
    avg = re.search(r"Average clusters visible: (\d+)", log)
    return {"done": ended and "visdatasize" in log, "seconds": time.time() - t0, "flow": flow[-1].rstrip(".").split("...")[-1] if flow else None,
            "average": int(avg.group(1)) if avg else None, "errors": [ln for ln in log.split("\n") if re.search(r"overflow|Error|failed", ln)][:4]}


# what a compiled map holds, lump by lump, and Garry's Mod's limit for each (as the owner's vrad++ prints them)
LIMITS = (("vertexes", 3, 12, 65536), ("faces", 7, 56, 65536), ("planes", 1, 20, 65536), ("nodes", 5, 32, 65536), ("leaves", 10, 32, 65536),
          ("leaffaces", 16, 2, 65536), ("leafbrushes", 17, 2, 65536), ("primindices", 39, 2, 65536), ("brushes", 18, 12, 65536),
          ("brushsides", 19, 8, 655350), ("texinfos", 6, 72, 32768), ("dispinfos", 26, 176, 16384), ("overlays", 45, 352, 8192),
          ("edges", 12, 4, 256000), ("surfedges", 13, 4, 512000), ("entdata", 0, 1, 393216))


def counts(paths):
    """Each map's counts against the limits; with several, their sum too (what one map of them all would need, about)."""
    import struct
    cols = []
    for p in paths:
        d = open(p, "rb").read()
        lumps = [struct.unpack_from("<ii", d, 8 + 16 * k) for k in range(64)]
        cols.append((os.path.basename(p)[:-4][:20], {name: lumps[k][1] // size for name, k, size, _lim in LIMITS}))
    print("%-12s %8s " % ("", "limit") + " ".join("%20s" % n for n, _ in cols) + ("  %14s" % "all together" if len(cols) > 1 else ""))
    for name, _k, _size, lim in LIMITS:
        vals = [t[name] for _, t in cols]
        print("%-12s %8d " % (name, lim) + " ".join("%13d (%3.0f%%)" % (v, 100.0 * v / lim) for v in vals) + ("  %7d (%3.0f%%)" % (sum(vals), 100.0 * sum(vals) / lim) if len(cols) > 1 else ""))


def main():
    ap = argparse.ArgumentParser(description="Run the owner's vbsp++ and vvis++ under Wine: count portals and time vis before sending a map.")
    ap.add_argument("what", choices=("setup", "vbsp", "vvis", "counts"))
    ap.add_argument("file", nargs="+")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--limit", type=float)
    a = ap.parse_args()
    if a.what == "counts":
        return counts(a.file)
    a.file = a.file[0]
    if a.what == "setup":
        return setup(a.file)
    if a.what == "vbsp":
        r = vbsp(a.file)
        print("vbsp++: %s in %.0f s; clusters %s, portals %s of 32,768" % ("done" if r["ok"] else "FAILED", r["seconds"], r["clusters"], r["portals"]))
        for e in r["errors"]:
            print("  " + e[:200])
        sys.exit(0 if r["ok"] else 1)
    r = vvis(a.file, a.fast, a.limit)
    print("vvis++%s: %s in %.0f s; PortalFlow %s; average clusters visible %s" % (" -fast" if a.fast else "", "done" if r["done"] else "NOT done", r["seconds"], "to the end" if r["done"] else "at %s tenths" % r["flow"], r["average"]))
    for e in r["errors"]:
        print("  " + e[:200])
    sys.exit(0 if r["done"] else 1)


if __name__ == "__main__":
    main()
