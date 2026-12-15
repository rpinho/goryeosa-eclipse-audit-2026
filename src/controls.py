"""Controls from FREEZE.md: P1 historical positives, base rate, N1 lunation shift, N2 day shift, P3 canon check.

Usage: python src/controls.py [p1|base|n1|n2|p3|all]  -> results/controls.json (merged)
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
from audit import KAESONG, M_MIN, band3, find_conjunction, evaluate, kaesong_local_jdn
from calendar_utils import jdn_from_julian, julian_from_jdn
from parse_records import goryeosa_records
from resolve import resolve_a

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "controls.json")
SYN = 29.530588853


def load():
    return json.load(open(OUT)) if os.path.exists(OUT) else {}


def save(d):
    cur = load()
    cur.update(d)
    json.dump(cur, open(OUT, "w"), indent=1, default=str)


def vis3(c, lat=KAESONG[0], lon=KAESONG[1]):
    if not E.geocentric_eclipse_possible(c)[0]:
        return 0.0
    grid, _ = band3(c)
    return max(v.max_mag for v in E.visibility(c, lat, lon, dD_grid=grid))


def conj_near_jdn(jdn):
    nm = E.new_moons(jdn - 3, jdn + 3)
    return float(nm[np.argmin(np.abs(nm - jdn))])


def p1():
    cases = [
        ("Assyria 763 BC Jun 15 (Assur)", (-762, 6, 15), 35.46, 43.26, 0.95, True),
        ("Babylon 136 BC Apr 15", (-135, 4, 15), 32.55, 44.42, 0.99, True),
        ("Lu 709 BC Jul 17 (Qufu, disputed)", (-708, 7, 17), 35.60, 116.99, 0.99, False),
    ]
    out = []
    for name, (y, m, d), la, lo, need, required in cases:
        c = conj_near_jdn(jdn_from_julian(y, m, d))
        grid, sig = band3(c)
        vs = E.visibility(c, la, lo, dD_grid=grid)
        nom = vs[len(vs) // 2].max_mag
        out.append(dict(case=name, mag_nominal=round(nom, 4), mag_band3_max=round(max(v.max_mag for v in vs), 4),
                        sigma=round(sig, 1), need=need, required=required, passed=bool(nom >= need)))
        print(out[-1])
    save(dict(P1=out, P1_pass=all(o["passed"] for o in out if o["required"])))


def base():
    j0, j1 = jdn_from_julian(918, 1, 1), jdn_from_julian(1393, 1, 1)
    nm = E.new_moons(j0, j1)
    n_vis = n_glob = 0
    for i, c in enumerate(nm):
        g = E.geocentric_eclipse_possible(c)[0]
        n_glob += g
        if g:
            grid, _ = band3(c)
            if max(v.max_mag for v in E.visibility(c, *KAESONG, dD_grid=grid)) >= M_MIN:
                n_vis += 1
        if i % 500 == 0:
            print(i, len(nm), n_glob, n_vis, flush=True)
    save(dict(base=dict(new_moons=len(nm), global_eclipses=int(n_glob), visible_kaesong=int(n_vis),
                        rate=n_vis / len(nm), global_rate=n_glob / len(nm))))


def observed_conjunctions():
    recs = goryeosa_records(os.path.join(ROOT, "data", "raw", "goryeosa_47.json"))
    out = []
    for r in recs:
        if r["type"] != "observed":
            continue
        a = resolve_a(r["king"], r["year"], r["month"], r["leap"], r["ganzhi"])
        if a is None:
            continue
        cj = find_conjunction(a["jdn"])
        out.append((r["rid"], a["jdn"], cj[0] if cj else None))
    return out


def n1(draws=20, seed=1215):
    rng = np.random.default_rng(seed)
    obs = [o for o in observed_conjunctions() if o[2] is not None]
    n = hits = 0
    for rid, jdn, c in obs:
        for _ in range(draws):
            k = 0
            while k == 0:
                k = int(rng.integers(-120, 121))
            c2 = conj_near_jdn(c + k * SYN)
            hits += vis3(c2) >= M_MIN
            n += 1
    b = load().get("base")
    res = dict(n=n, visible=int(hits), rate=hits / n)
    if b:
        p = b["rate"]
        sd = math.sqrt(p * (1 - p) / n)
        res.update(base_rate=p, z=(res["rate"] - p) / sd, passed=abs(res["rate"] - p) <= 3 * sd)
    print(res)
    save(dict(N1=res))


def n2(seed=1216):
    rng = np.random.default_rng(seed)
    obs = observed_conjunctions()
    n = hits = 0
    for rid, jdn, c in obs:
        for _ in range(5):
            s = int(rng.integers(3, 15)) * (1 if rng.random() < 0.5 else -1)
            ev = evaluate(jdn + s)
            hits += ev["cls"] == "V"
            n += 1
    res = dict(n=n, visible=int(hits), passed=hits == 0)
    print(res)
    save(dict(N2=res))


def n2b(seed=1217):
    """Amendment A2: day shift measured from the record's own conjunction, |s| in 5..14 (outside the +-2 day
    matching window plus the record's own day offset)."""
    rng = np.random.default_rng(seed)
    obs = [o for o in observed_conjunctions() if o[2] is not None]
    n = hits = 0
    for rid, jdn, c in obs:
        base_day = kaesong_local_jdn(c)
        for _ in range(5):
            s = int(rng.integers(5, 15)) * (1 if rng.random() < 0.5 else -1)
            hits += evaluate(base_day + s)["cls"] == "V"
            n += 1
    res = dict(n=n, visible=int(hits), passed=hits == 0)
    print(res)
    save(dict(N2_amended=res))


def canon():
    """NASA 5MCSE: set of Julian-calendar JDNs (TD date of greatest eclipse)."""
    days = set()
    for line in open(os.path.join(ROOT, "data", "5MCSEcatalog.txt"), encoding="latin-1"):
        t = line.split()
        if len(t) < 8 or not t[0].isdigit():
            continue
        try:
            y = int(t[2]); mon = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"].index(t[3]) + 1
            d = int(t[4])
        except (ValueError, IndexError):
            continue
        days.add(jdn_from_julian(y, mon, d) if y < 1582 or (y == 1582 and mon < 10) else None)
    days.discard(None)
    return days


def p3():
    days = canon()
    rows = list(csv.DictReader(open(os.path.join(RES, "goryeosa_audit.csv"))))
    bad = []
    n = 0
    for r in rows:
        if r.get("cls") not in ("V", "E", "N") or not r.get("conj_tt"):
            continue
        n += 1
        c = float(r["conj_tt"])
        jd_c = int(math.floor(c + 0.5))
        in_canon = any(abs(jd_c - d) <= 1 for d in days)
        expect = r["cls"] in ("V", "E")
        if in_canon != expect:
            bad.append(dict(rid=r["rid"], cls=r["cls"], date=r["julian_date"], margin=r.get("global_margin_deg")))
    res = dict(checked=n, disagreements=bad, passed=not bad)
    print(res)
    save(dict(P3=res))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in [("p1", p1), ("base", base), ("n1", n1), ("n2", n2), ("n2b", n2b), ("p3", p3)]:
        if what in (name, "all"):
            fn()
