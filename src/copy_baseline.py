"""Post-freeze copy test with a base rate (referee R1 MAJOR 1 and 4).

Every eclipse on Earth 1012-1367: is it visible at Kaesong, at a contemporaneous Chinese capital, listed in the Song/Jin/
Yuan treatise lists, listed in the Goryeosa? Among eclipses invisible at BOTH Kaesong and the Chinese capitals, are the
Goryeosa entries listed by the Chinese courts more often than chance (hypergeometric)? Split by era.
Usage: python src/copy_baseline.py -> results/copy_baseline.json
"""
import csv
import json
import numpy as np
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eclipse_engine as E
from audit import KAESONG, M_MIN, band3, chinese_capitals, kaesong_local_jdn
from calendar_utils import jdn_from_julian, julian_from_jdn
from scipy.stats import fisher_exact, hypergeom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")


def moon_north(c):
    """True if at greatest geocentric eclipse the Moon is north of the Sun in declination (shadow axis north of the
    geocentre, gamma > 0): the eclipses an East-Asian method could hope to predict as visible (R2 MINOR 3)."""
    jd = c + np.linspace(-6, 6, 361) / 24.0
    g = E.geocentric(jd)
    sep = np.hypot((g["m_ra"] - g["s_ra"]) * np.cos(g["s_dec"]), g["m_dec"] - g["s_dec"])
    i = int(np.argmin(sep))
    return bool(g["m_dec"][i] > g["s_dec"][i])


def vis(c, la, lo):
    grid, _ = band3(c)
    return max(v.max_mag for v in E.visibility(c, la, lo, dD_grid=grid))


def main():
    cn = [r for r in json.load(open(os.path.join(RES, "chinese_records.json"))) if r.get("jdn")]
    cn_days = {}
    for r in cn:
        cn_days.setdefault(r["jdn"], []).append(r["source"])
    gy = [r for r in csv.DictReader(open(os.path.join(RES, "goryeosa_audit.csv"))) if r.get("conj_tt")]
    rows = []
    for c in E.new_moons(jdn_from_julian(1012, 1, 1), jdn_from_julian(1368, 1, 1)):
        if not E.geocentric_eclipse_possible(c)[0]:
            continue
        d = kaesong_local_jdn(c)
        y = julian_from_jdn(d)[0]
        caps = chinese_capitals(y)
        mk = vis(c, *KAESONG)
        mc = max([vis(c, la, lo) for _, (la, lo) in caps] or [0.0])
        in_cn = any(d + k in cn_days for k in range(-2, 3))
        g = [r for r in gy if abs(float(r["conj_tt"]) - c) < 0.5]
        rows.append(dict(jd_tt=float(c), year=y, vis_kaesong=mk >= M_MIN, vis_cn=mc >= M_MIN, in_cn=in_cn,
                         moon_north=moon_north(c),
                         in_goryeosa=bool(g), goryeosa_types=";".join(r["type"] for r in g),
                         goryeosa_rids=";".join(r["rid"] for r in g)))
    out = {"n_eclipses": len(rows)}
    for era, lo, hi in (("1012-1259 Song/Jin", 1012, 1259), ("1260-1367 Yuan", 1260, 1367)):
        R = [r for r in rows if lo <= r["year"] <= hi]
        both_vis = [r for r in R if r["vis_kaesong"] and r["vis_cn"]]
        inv = [r for r in R if not r["vis_kaesong"] and not r["vis_cn"]]
        e = dict(eclipses=len(R), visible_both=len(both_vis),
                 cn_list_rate_visible_both=sum(r["in_cn"] for r in both_vis) / max(1, len(both_vis)),
                 invisible_both=len(inv), cn_list_rate_invisible_both=sum(r["in_cn"] for r in inv) / max(1, len(inv)))
        picks = (("all_types", lambda r: r["in_goryeosa"]),
                 ("observed_only", lambda r: "observed" in r["goryeosa_types"].split(";")),
                 ("prediction_types", lambda r: bool(set(r["goryeosa_types"].split(";")) & {"failed", "clouded", "predicted", "announced"})))
        for null, S in (("uniform", inv), ("north_only", [r for r in inv if r["moon_north"]])):
            for label, pick in picks:
                N, K = len(S), sum(r["in_cn"] for r in S)
                n = sum(pick(r) for r in S)
                x = sum(pick(r) and r["in_cn"] for r in S)
                e[f"{label}__{null}"] = dict(N_invisible_both=N, K_in_cn_list=K, n_in_goryeosa=n, shared=x,
                                             expected_shared=round(n * K / N, 3) if N else None,
                                             p_ge_shared=float(hypergeom.sf(x - 1, N, K, n)) if N else None,
                                             shared_rids=[r["goryeosa_rids"] for r in S if pick(r) and r["in_cn"]])
        out[era] = e
    # contrasts (R2 MINOR 3, 5): plain entries shared, Yuan era vs Song/Jin era; and, before 1260, prediction-type vs plain
    a = out["1260-1367 Yuan"]["observed_only__uniform"]
    b = out["1012-1259 Song/Jin"]["observed_only__uniform"]
    out["contrast_plain_yuan_vs_songjin"] = dict(
        yuan=[a["shared"], a["n_in_goryeosa"]], songjin=[b["shared"], b["n_in_goryeosa"]],
        fisher_p=float(fisher_exact([[a["shared"], a["n_in_goryeosa"] - a["shared"]], [b["shared"], b["n_in_goryeosa"] - b["shared"]]])[1]))
    c = out["1012-1259 Song/Jin"]["prediction_types__uniform"]
    out["contrast_songjin_prediction_vs_plain"] = dict(
        prediction=[c["shared"], c["n_in_goryeosa"]], plain=[b["shared"], b["n_in_goryeosa"]],
        fisher_p=float(fisher_exact([[c["shared"], c["n_in_goryeosa"] - c["shared"]], [b["shared"], b["n_in_goryeosa"] - b["shared"]]])[1]))
    json.dump(out, open(os.path.join(RES, "copy_baseline.json"), "w"), indent=1)
    with open(os.path.join(RES, "copy_baseline_eclipses.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
