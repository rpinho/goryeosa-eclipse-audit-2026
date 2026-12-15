"""Referee R2: every peninsula grid cell (extras.py grid) where the observed-type E records reach m>=0.05 in the 3-sigma band."""
import csv, json, os, sys
import numpy as np
ROOT = sys.argv[1]; sys.path.insert(0, os.path.join(ROOT, "src"))
import eclipse_engine as E
from audit import band3, M_MIN
G = {r["rid"]: r for r in csv.DictReader(open(os.path.join(ROOT, ".shipped/results/goryeosa_audit.csv")))}
grid = [(float(la), float(lo)) for la in np.arange(33.0, 42.51, 0.5) for lo in np.arange(124.5, 130.51, 0.5)]
out = {}
for rid in [r for r in G if G[r]["cls"] == "E" and G[r]["type"] == "observed"]:
    c = float(G[rid]["conj_tt"]); g3 = band3(c)[0]
    cells = [(la, lo, round(max(v.max_mag for v in E.visibility(c, la, lo, dD_grid=g3)), 3)) for la, lo in grid]
    hit = [x for x in cells if x[2] >= M_MIN]
    out[rid] = hit
    print(rid, len(hit), "cells >= 0.05", "southmost", min(hit)[:2] if hit else None)
json.dump(out, open(os.path.join(ROOT, "refcheck/g085_grid.json"), "w"), indent=0)
for la, lo, m in sorted(out["G085"]): print("G085", la, lo, m)
for la, lo, m in sorted(out["G116"]): print("G116", la, lo, m)
