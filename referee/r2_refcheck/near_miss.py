"""Referee R2: is the copy_baseline null fair? Restrict the 'invisible at both' set to eclipses that an East-Asian
prediction method could plausibly have predicted (near misses), and redo the hypergeometric test."""
import csv, json, os, sys
import numpy as np
from scipy.stats import hypergeom
ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "src"))
import eclipse_engine as E
from audit import KAESONG, M_MIN, chinese_capitals
T = lambda s: s == "True"
rows = list(csv.DictReader(open(os.path.join(ROOT, ".shipped/results/copy_baseline_eclipses.csv"))))
inv = [r for r in rows if not T(r["vis_kaesong"]) and not T(r["vis_cn"])]
grid = np.arange(-4 * 3600.0, 4 * 3600.1, 300.0)
out = []
for r in inv:
    c = float(r["jd_tt"]); y = int(r["year"])
    sites = [("Kaesong", KAESONG)] + chinese_capitals(y)
    best_shift = {}
    any_h = 0.0
    for name, (la, lo) in sites:
        vs = E.visibility(c, la, lo, dD_grid=grid)
        any_h = max(any_h, vs[len(vs) // 2].max_mag_any)
        for h in (1, 2, 3, 4):
            m = max(v.max_mag for v, d in zip(vs, grid) if abs(d) <= h * 3600 + 1)
            best_shift[h] = max(best_shift.get(h, 0.0), m)
    out.append(dict(r, any_horizon=round(any_h, 4), **{f"vis_shift_{h}h": round(best_shift[h], 4) for h in best_shift}))
with open(os.path.join(ROOT, "refcheck/near_miss.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
res = {}
for era, lo, hi in (("1012-1259", 1012, 1259), ("1260-1367", 1260, 1367)):
    R = [r for r in out if lo <= int(r["year"]) <= hi]
    for setname, sel in [("all_invisible_both", lambda r: True),
                         ("any_horizon>=0.05", lambda r: r["any_horizon"] >= M_MIN),
                         ("vis_within_1h", lambda r: r["vis_shift_1h"] >= M_MIN),
                         ("vis_within_2h", lambda r: r["vis_shift_2h"] >= M_MIN),
                         ("vis_within_3h", lambda r: r["vis_shift_3h"] >= M_MIN),
                         ("vis_within_4h", lambda r: r["vis_shift_4h"] >= M_MIN),
                         ("any_horizon_or_3h", lambda r: r["any_horizon"] >= M_MIN or r["vis_shift_3h"] >= M_MIN)]:
        S = [r for r in R if sel(r)]
        N = len(S); K = sum(T(r["in_cn"]) for r in S)
        d = dict(N=N, K_cn=K, K_cn_total_in_era=sum(T(r["in_cn"]) for r in R))
        for lab, pick in (("all", lambda r: T(r["in_goryeosa"])), ("observed", lambda r: "observed" in r["goryeosa_types"].split(";"))):
            n = sum(pick(r) for r in S); x = sum(pick(r) and T(r["in_cn"]) for r in S)
            d[lab] = dict(n=n, n_total_in_era=sum(pick(r) for r in R), shared=x, expected=round(n * K / N, 3) if N else None,
                          p_ge=float(hypergeom.sf(x - 1, N, K, n)) if N else None,
                          p_le=float(hypergeom.cdf(x, N, K, n)) if N else None)
        res[f"{era} {setname}"] = d
json.dump(res, open(os.path.join(ROOT, "refcheck/near_miss.json"), "w"), indent=1)
for k, v in res.items():
    print(k, "N", v["N"], "K", v["K_cn"], "/", v["K_cn_total_in_era"], "| all", v["all"], "| obs", v["observed"])
