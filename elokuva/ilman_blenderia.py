"""Elokuvan omat laskut (otoslista, porolauman radat, kamera) ilman Blenderiä: bpy ja mathutils korvataan tyhjillä, laskenta on numpya."""
import sys
from pathlib import Path
from unittest.mock import MagicMock

for m in ("bpy", "mathutils", "mathutils.noise", "mathutils.bvhtree", "mathutils.kdtree", "bmesh", "bpy_extras", "bpy_extras.object_utils", "gpu", "openvdb", "pyopenvdb"):
    sys.modules.setdefault(m, MagicMock())
sys.path.insert(0, "elokuva")


def otokset():
    import importlib
    out = {}
    for m in ("alku", "metsa", "harju", "paluu", "koti"):
        for n, t0, t1, _ in importlib.import_module(m).otokset():
            out[n] = (float(t0), float(t1))
    return out


if __name__ == "__main__":
    import json
    o = otokset()
    Path("build/shorts").mkdir(parents=True, exist_ok=True)
    json.dump(o, open("build/shorts/otokset.json", "w"))
    print(len(o), "otosta")
