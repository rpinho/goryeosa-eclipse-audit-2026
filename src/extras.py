"""Numbers quoted in REPORT.md that are not in audit/controls output (referee R1 MINOR 9).
Usage: python src/extras.py -> results/extras.json
"""
import csv
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eclipse_engine as E
from audit import KAESONG, M_MIN, band3, find_conjunction
from calendar_utils import jdn_from_julian
from controls import conj_near_jdn

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")


SITES = [("Kaesong", 37.97, 126.55), ("Ganghwa", 37.75, 126.49), ("Pyongyang", 39.02, 125.75), ("Uiju", 40.20, 124.53),
         ("Hamhung", 39.92, 127.54), ("Gyeongju", 35.84, 129.21), ("Naju", 35.03, 126.72), ("Jeju", 33.50, 126.53)]


def vmax(c, la, lo, dD=None):
    grid = band3(c)[0] if dD is None else dD
    return round(max(v.max_mag for v in E.visibility(c, la, lo, dD_grid=grid)), 4)


def main():
    X = {}
    c = conj_near_jdn(jdn_from_julian(-762, 6, 15))
    X["763BC_nominal"] = {n: round(E.visibility(c, la, lo)[0].max_mag, 4) for n, la, lo in
                          [("Assur", 35.46, 43.26), ("Nineveh", 36.36, 43.15), ("Kalhu", 36.10, 43.33), ("Guzana", 36.83, 40.03)]}
    c = find_conjunction(jdn_from_julian(1358, 12, 31))[0]
    X["1358_jeolla"] = {n: vmax(c, la, lo) for n, la, lo in
                        [("Kaesong", *KAESONG), ("Jeonju", 35.82, 127.15), ("Naju", 35.03, 126.72)]}
    c = find_conjunction(jdn_from_julian(1322, 12, 9))[0]
    v = E.visibility(c, *KAESONG)[0]
    g = E.geocentric(np.linspace(c - 8 / 24, c + 8 / 24, 961))
    L = E.local_circumstances(g, np.linspace(c - 8 / 24, c + 8 / 24, 961), *KAESONG)
    i = int(np.argmax(L.mag))
    X["1322_kaesong_night"] = dict(mag_ignoring_horizon=round(float(L.mag[i]), 4), sun_alt_deg=round(float(L.sun_alt[i]), 1),
                                   local_mean_time_h=round(((L.jd_ut[i] + 0.5 + KAESONG[1] / 360) % 1) * 24, 2))
    rows = list(csv.DictReader(open(os.path.join(RES, "goryeosa_audit.csv"))))
    grid = [(la, lo) for la in np.arange(33.0, 42.51, 0.5) for lo in np.arange(124.5, 130.51, 0.5)]
    pen, gang = [], []
    for r in rows:
        if r["cls"] != "E":
            continue
        c = float(r["conj_tt"])
        g3 = band3(c)[0]
        g3 = g3[:: max(1, len(g3) // 4)]
        cells = [(vmax(c, la, lo, g3), (float(la), float(lo))) for la, lo in grid]
        best = max(cells, key=lambda t: t[0])
        vis_cells = [w for m, w in cells if m >= M_MIN]
        # R2 MAJOR 1: report the visible AREA, not only its peak
        pen.append(dict(rid=r["rid"], type=r["type"], date=r["julian_date"], max_mag_grid=best[0],
                        peak_at=best[1] if best[0] > 0 else None, n_cells_visible=len(vis_cells),
                        n_cells=len(cells), visible_lat_range=[min(w[0] for w in vis_cells), max(w[0] for w in vis_cells)] if vis_cells else None,
                        named_sites={n: vmax(c, la, lo) for n, la, lo in SITES}))
        gang.append(dict(rid=r["rid"], kaesong=float(r["mag_band3_max"]), ganghwa=vmax(c, 37.75, 126.49)))
    X["E_peninsula_grid"] = dict(box="33.0-42.5N 124.5-130.5E step 0.5 deg", records=pen,
                                 observed_visible_somewhere=[p["rid"] for p in pen if p["type"] == "observed" and p["max_mag_grid"] >= M_MIN])
    X["E_ganghwa_vs_kaesong_max_abs_diff_note"] = "computed for E-class records only"
    X["E_ganghwa_vs_kaesong_max_abs_diff"] = round(max(abs(a["kaesong"] - a["ganghwa"]) for a in gang), 4)
    json.dump(X, open(os.path.join(RES, "extras.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in X.items() if k != "E_peninsula_grid"}, indent=1))
    print("observed E visible somewhere on grid:", X["E_peninsula_grid"]["observed_visible_somewhere"])


if __name__ == "__main__":
    main()
