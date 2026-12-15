"""Referee R2: restrict the copy_baseline null to eclipses whose shadow axis passes north of Earth's centre
(Moon north of the Sun at greatest eclipse, as seen from the geocentre) -- those an East-Asian method would target."""
import csv, json, os, sys
import numpy as np
from scipy.stats import hypergeom
ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "src"))
import eclipse_engine as E
T = lambda s: s == "True"
rows = list(csv.DictReader(open(os.path.join(ROOT, "refcheck/near_miss.csv"))))
for r in rows:
    c = float(r["jd_tt"])
    jd = c + np.linspace(-6, 6, 721) / 24
    g = E.geocentric(jd)
    vs = E._vec(g["s_ra"], g["s_dec"], g["s_km"]); vm = E._vec(g["m_ra"], g["m_dec"], g["m_km"])
    us, um = vs / g["s_km"][:, None], vm / g["m_km"][:, None]
    sep = np.arccos(np.clip((us * um).sum(-1), -1, 1)); i = int(np.argmin(sep))
    # ecliptic north pole (of date approx, J2000 obliquity is enough for the sign)
    eps = np.radians(23.44); npole = np.array([0, -np.sin(eps), np.cos(eps)])
    r["beta_rel_deg"] = float(np.degrees(np.arcsin(um[i] @ npole) - np.arcsin(us[i] @ npole)))
    r["min_sep_deg"] = float(np.degrees(sep[i]))
res = {}
for era, lo, hi in (("1012-1259", 1012, 1259), ("1260-1367", 1260, 1367)):
    R = [r for r in rows if lo <= int(r["year"]) <= hi]
    for name, sel in (("all", lambda r: True), ("north (beta_rel>0)", lambda r: r["beta_rel_deg"] > 0),
                      ("north, sep<0.9deg", lambda r: r["beta_rel_deg"] > 0 and r["min_sep_deg"] < 0.9)):
        S = [r for r in R if sel(r)]; N = len(S); K = sum(T(r["in_cn"]) for r in S)
        d = dict(N=N, K=K)
        for lab, pick in (("all", lambda r: T(r["in_goryeosa"])), ("observed", lambda r: "observed" in r["goryeosa_types"].split(";"))):
            n = sum(pick(r) for r in S); x = sum(pick(r) and T(r["in_cn"]) for r in S)
            d[lab] = dict(n=n, shared=x, expected=round(n * K / N, 3), p_ge=float(hypergeom.sf(x - 1, N, K, n)))
        res[f"{era} {name}"] = d
        print(era, name, d)
    for r in R:
        if T(r["in_cn"]) or T(r["in_goryeosa"]):
            print("  ", r["year"], "cn" if T(r["in_cn"]) else "  ", r["goryeosa_rids"] or "-", r["goryeosa_types"] or "",
                  "beta_rel=%.2f" % r["beta_rel_deg"], "sep=%.2f" % r["min_sep_deg"], "vis3h=", r["vis_shift_3h"], "anyhor=", r["any_horizon"])
json.dump(res, open(os.path.join(ROOT, "refcheck/gamma_null.json"), "w"), indent=1)
