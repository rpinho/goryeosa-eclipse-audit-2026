"""Classify each Goryeosa eclipse record (FREEZE.md rules) and run the copy test.

Usage: python src/audit.py  -> results/goryeosa_audit.csv, results/summary.json
"""
from __future__ import annotations

import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eclipse_engine as E
from calendar_utils import julian_from_jdn, ganzhi_name
from parse_records import goryeosa_records
from resolve import resolve_a, resolve_b

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
KAESONG = (37.97, 126.55)
M_MIN = 0.05
M_SENS = (0.0, 0.05, 0.15)
BAND_1H = np.arange(-3600.0, 3600.1, 60.0)


CAPITALS = [  # (court, name, lat, lon, first year, last year) -- R1 MINOR 8: all contemporaneous courts with a list here
    ("Song", "Kaifeng", 34.79, 114.35, 960, 1126), ("Song", "Lin'an", 30.25, 120.17, 1127, 1279),
    ("Jin", "Huining", 45.51, 126.97, 1115, 1152), ("Jin", "Zhongdu", 39.90, 116.40, 1153, 1213),
    ("Jin", "Kaifeng", 34.79, 114.35, 1214, 1234),
    ("Yuan", "Shangdu", 42.36, 116.18, 1260, 1266), ("Yuan", "Dadu", 39.90, 116.40, 1267, 1368),
]


def chinese_capitals(jy):
    return [(f"{c}:{n}", (la, lo)) for c, n, la, lo, a, b in CAPITALS if a <= jy <= b]


def kaesong_local_jdn(jd_tt, lon=KAESONG[1]):
    jd_ut = jd_tt - float(E.nominal_delta_t(jd_tt)) / 86400.0
    return int(math.floor(jd_ut + 0.5 + lon / 360.0))


def find_conjunction(jdn, tol=2):
    best = None
    for c in E.new_moons(jdn - 4, jdn + 4):
        d = kaesong_local_jdn(c) - jdn
        if abs(d) <= tol and (best is None or abs(d) < abs(best[1])):
            best = (float(c), d)
    return best


def band3(jd_tt):
    s = float(E.delta_t_sigma(jd_tt))
    n = max(1, int(round(3 * s / 5.0)))
    return np.linspace(-3 * s, 3 * s, 2 * n + 1), s


def evaluate(jdn, lat=KAESONG[0], lon=KAESONG[1], extra_sites=()):
    """Full classification for a resolved civil date. Returns a dict."""
    out = dict(jdn=jdn)
    cj = find_conjunction(jdn)
    if cj is None:
        out.update(cls="D", conj_tt=None)
        return out
    c, dd = cj
    out.update(conj_tt=c, conj_day_offset=dd)
    glob, margin = E.geocentric_eclipse_possible(c)
    out.update(global_eclipse=glob, global_margin_deg=round(margin, 4))
    grid3, sig = band3(c)
    v3 = E.visibility(c, lat, lon, dD_grid=grid3)
    v1h = E.visibility(c, lat, lon, dD_grid=BAND_1H)
    nom = v3[len(v3) // 2]
    out.update(
        dT_nom=round(float(E.nominal_delta_t(c)), 1), dT_sigma=round(sig, 1),
        mag_nominal=round(nom.max_mag, 4), mag_any_horizon=round(nom.max_mag_any, 4),
        sun_alt_at_max=round(nom.sun_alt_at_max, 2),
        local_time_max_h=(round(((nom.jd_ut_max + 0.5 + lon / 360.0) % 1) * 24, 2) if nom.max_mag > 0 else None),
        mag_band3_max=round(max(v.max_mag for v in v3), 4), mag_band3_min=round(min(v.max_mag for v in v3), 4),
        mag_band1h_max=round(max(v.max_mag for v in v1h), 4),
    )
    for m in M_SENS:
        if out["mag_band3_max"] >= m and out["mag_band3_max"] > 0:
            k = "V"
        elif glob:
            k = "E"
        else:
            k = "N"
        out[f"cls_m{m:.2f}"] = k
    out["cls"] = out[f"cls_m{M_MIN:.2f}"]
    out["E_robust_1h"] = (out["cls"] == "E") and out["mag_band1h_max"] < M_MIN
    for name, (la, lo) in extra_sites:
        v = E.visibility(c, la, lo, dD_grid=grid3)
        out[f"mag_{name}"] = round(max(x.max_mag for x in v), 4)
    return out


def misdate_search(rows, years=2):
    """Exploratory (not frozen): eclipses visible at Kaesong within +-`years` of a misfit's resolved date, flagged
    when they keep the recorded ganzhi (month error) or the recorded month with a one-character ganzhi change."""
    from resolve import goryeo_months
    out = []
    for r in rows:
        jdn = int(r["jdn"])
        cands = []
        for c in E.new_moons(jdn - 366 * years, jdn + 366 * years):
            glob, _ = E.geocentric_eclipse_possible(c)
            if not glob:
                continue
            grid, _ = band3(c)
            mag = max(v.max_mag for v in E.visibility(c, *KAESONG, dD_grid=grid))
            if mag < M_MIN:
                continue
            d = kaesong_local_jdn(c)
            gz = ganzhi_name(d)
            mm = [k for k, (st, ln) in goryeo_months().items() if st <= d < st + ln]
            same_gz = gz == r["ganzhi"]
            same_month = bool(mm) and mm[0][1] == int(r["month"]) and abs(mm[0][0] - int(r["julian_date"][:4])) <= 1
            one_char = sum(x != y for x, y in zip(gz, r["ganzhi"])) == 1
            if same_gz or (same_month and one_char):
                y, mo, dd = julian_from_jdn(d)
                cands.append(dict(date=f"{y:04d}-{mo:02d}-{dd:02d}", ganzhi=gz, goryeo_month=mm[0] if mm else None,
                                  mag=round(mag, 3), kind="same ganzhi" if same_gz else "same month, one-character ganzhi change"))
        out.append(dict(rid=r["rid"], record=f'{r["king"]} {r["year"]}/{r["month"]} {r["ganzhi"]}', resolved=r["julian_date"],
                        cls=r["cls"], candidates=cands))
    return out


def chinese_index():
    recs = json.load(open(os.path.join(RES, "chinese_records.json")))
    return [r for r in recs if r.get("jdn") is not None]


def main():
    recs = goryeosa_records(os.path.join(ROOT, "data", "raw", "goryeosa_47.json"))
    cn = chinese_index()
    rows = []
    for r in recs:
        a = resolve_a(r["king"], r["year"], r["month"], r["leap"], r["ganzhi"])
        b = resolve_b(r["king"], r["year"], r["month"], r["leap"], r["ganzhi"])
        row = {k: r[k] for k in ("rid", "king", "year", "month", "leap", "ganzhi", "tag", "type", "total", "text")}
        if a is None:
            row.update(cls="U")
            rows.append(row)
            continue
        y, mo, d = julian_from_jdn(a["jdn"])
        row.update(jdn=a["jdn"], julian_date=f"{y:04d}-{mo:02d}-{d:02d}", day_in_month=a["day_in_month"],
                   month_offset=a["month_offset"], pathB_agree=(b is not None and b["jdn"] == a["jdn"]))
        caps = chinese_capitals(y)
        ev = evaluate(a["jdn"], extra_sites=[(n, c) for n, c in caps])
        row.update(ev)
        row["cn_capital"] = ";".join(n for n, _ in caps)
        mags = [ev.get(f"mag_{n}") for n, _ in caps if ev.get(f"mag_{n}") is not None]
        row["mag_cn_capital"] = max(mags) if mags else None
        for n, _ in caps:
            row.pop(f"mag_{n}", None)
        m = [c for c in cn if abs(c["jdn"] - a["jdn"]) <= 1]
        row["cn_match"] = bool(m)
        row["cn_match_src"] = ";".join(f'{c["source"]}:{c["type"]}' for c in m)
        rows.append(row)
        print(row["rid"], row.get("julian_date"), row["type"], row["cls"], row.get("mag_nominal"), row["cn_match_src"], flush=True)
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(os.path.join(RES, "goryeosa_audit.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    summarize(rows)


def summarize(rows):
    from collections import Counter
    from scipy.stats import fisher_exact
    S = {}
    S["n_records"] = len(rows)
    S["by_type"] = dict(Counter(r["type"] for r in rows))
    S["class_by_type"] = {t: dict(Counter(r["cls"] for r in rows if r["type"] == t)) for t in S["by_type"]}
    obs = [r for r in rows if r["type"] == "observed"]
    S["observed_classes_by_mmin"] = {f"{m:.2f}": dict(Counter(r.get(f"cls_m{m:.2f}", r["cls"]) for r in obs)) for m in M_SENS}
    E_ = [r for r in obs if r["cls"] == "E"]
    V_ = [r for r in obs if r["cls"] == "V"]
    S["observed_E_robust_1h"] = sum(bool(r.get("E_robust_1h")) for r in E_)
    # copy test restricted to years covered by a Chinese list (960-1367)
    def ct(lo, hi):
        inr = lambda r: r.get("julian_date") and lo <= int(r["julian_date"][:4]) <= hi
        e_in, v_in = [r for r in E_ if inr(r)], [r for r in V_ if inr(r)]
        a, b = sum(r["cn_match"] for r in e_in), len(e_in)
        c, d = sum(r["cn_match"] for r in v_in), len(v_in)
        out = dict(E_matched=a, E_total=b, V_matched=c, V_total=d,
                   E_matched_rids=[r["rid"] for r in e_in if r["cn_match"]])
        if b and d:
            out["fisher_p_two_sided"] = fisher_exact([[a, b - a], [c, d - c]])[1]
        return out
    S["copy_test"] = ct(960, 1367)                       # as frozen
    S["copy_test_by_era"] = {"960-1259 Song/Jin": ct(960, 1259), "1260-1367 Yuan": ct(1260, 1367)}
    S["E_visible_at_cn_capital"] = sum(float(r.get("mag_cn_capital") or 0) >= M_MIN for r in E_)
    S["E_visible_at_cn_capital_rids"] = [r["rid"] for r in E_ if float(r.get("mag_cn_capital") or 0) >= M_MIN]
    S["predicted_type"] = [{k: r.get(k) for k in ("rid", "julian_date", "cls", "text")} for r in rows if r["type"] == "predicted"]
    S["E_records"] = [{k: r.get(k) for k in ("rid", "king", "year", "month", "ganzhi", "julian_date", "mag_any_horizon",
                                                "sun_alt_at_max", "mag_band1h_max", "mag_cn_capital", "cn_capital",
                                                "cn_match_src", "global_margin_deg")} for r in E_]
    S["N_D_records"] = [{k: r.get(k) for k in ("rid", "king", "year", "month", "ganzhi", "julian_date", "day_in_month",
                                                  "month_offset", "cls")} for r in obs if r["cls"] in ("N", "D", "U")]
    S["total_marked"] = [{k: r.get(k) for k in ("rid", "julian_date", "mag_nominal", "mag_band3_min", "cls")} for r in rows if r.get("total")]
    for r in E_:
        r["E_reason"] = "sun_below_horizon" if float(r.get("mag_any_horizon") or 0) >= M_MIN else "outside_eclipse_zone"
    S["observed_E_reason"] = dict(Counter(r["E_reason"] for r in E_))
    S["observed_by_century"] = {}
    for r in obs:
        if r.get("julian_date"):
            cen = f'{int(r["julian_date"][:4]) // 100 * 100}s'
            S["observed_by_century"].setdefault(cen, Counter())[r["cls"]] += 1
    S["observed_by_century"] = {k: dict(v) for k, v in sorted(S["observed_by_century"].items())}
    S["clouded_E"] = [{k: r.get(k) for k in ("rid", "julian_date", "mag_any_horizon", "mag_band3_max", "mag_band1h_max", "text")}
                      for r in rows if r["type"] == "clouded" and r["cls"] == "E"]
    S["misdate_candidates_exploratory"] = misdate_search([r for r in obs if r["cls"] in ("N", "D")])
    json.dump(S, open(os.path.join(RES, "summary.json"), "w"), ensure_ascii=False, indent=1, default=str)
    print(json.dumps({k: S[k] for k in ("n_records", "by_type", "class_by_type", "observed_classes_by_mmin",
                                         "observed_E_robust_1h", "copy_test", "E_visible_at_cn_capital")},
                     ensure_ascii=False, indent=1, default=str))


if __name__ == "__main__":
    main()
