"""Record date -> JDN. Path A: sanmiao Goryeo calendar tables. Path B: own lunisolar reconstruction."""
from __future__ import annotations

import csv
import os
from functools import lru_cache

import sanmiao

from calendar_utils import ganzhi_to_index, ganzhi_index

SM = os.path.join(os.path.dirname(sanmiao.__file__), "data")
GORYEO_STREAM = 8
GORYEO_DYN = 141

# Section headings of 高麗史 卷47 -> (sanmiao person_id, which reign row if the person reigned twice)
KING_IDS = {
    "穆宗": (16574, 0), "顯宗": (16576, 0), "德宗": (16577, 0), "靖宗": (16578, 0), "文宗": (16579, 0),
    "順宗": (16580, 0), "宣宗": (16581, 0), "獻宗": (16582, 0), "肅宗": (16583, 0), "睿宗": (16584, 0),
    "仁宗": (16585, 0), "毅宗": (16586, 0), "明宗": (16587, 0), "神宗": (16588, 0), "熙宗": (16589, 0),
    "康宗": (16590, 0), "高宗": (16591, 0), "元宗": (16593, 0), "忠烈王": (16594, 0), "忠宣王": (16595, 0),
    "忠肅王": (16596, 0), "忠惠王": (16597, 0), "忠肅王後": (16596, 1), "忠惠王後": (16597, 1),
    "忠穆王": (16598, 0), "忠定王": (16599, 0), "恭愍王": (16600, 0), "辛禑": (16601, 0), "辛昌": (16602, 0),
    "恭讓王": (16603, 0),
}


@lru_cache(maxsize=1)
def ruler_rows():
    rows = {}
    with open(os.path.join(SM, "ruler_table.csv")) as f:
        for r in csv.DictReader(f):
            if r["dyn_id"] == str(GORYEO_DYN):
                rows.setdefault(int(r["person_id"]), []).append(int(float(r["emp_start_year"])))
    return rows


@lru_cache(maxsize=1)
def ruler_names():
    names = {}
    with open(os.path.join(SM, "rul_can_name.csv")) as f:
        for r in csv.DictReader(f):
            names.setdefault(int(r["person_id"]), []).append(r["string"])
    return names


# Amendment A3 (FREEZE.md): sanmiao 0.2.12 ruler_table puts 宣宗 year 1 in 1083 (his accession year); the Goryeosa
# counts from the following year: 高麗史 卷10 宣宗世家 heads 元年 with (甲子) = 1084 and 八年 with (辛未) = 1091.
YEAR1_OVERRIDE = {"宣宗": 1084}


def julian_year(king, year):
    if king in YEAR1_OVERRIDE:
        return YEAR1_OVERRIDE[king] + year - 1
    pid, which = KING_IDS[king]
    return sorted(ruler_rows()[pid])[which] + year - 1


@lru_cache(maxsize=1)
def goryeo_months():
    out = {}
    with open(os.path.join(SM, "lunar_table_dump.csv")) as f:
        for r in csv.DictReader(f):
            if r["cal_stream"] != str(GORYEO_STREAM):
                continue
            key = (int(r["ind_year"]), int(r["month"]), int(r["intercalary"]))
            out[key] = (int(float(r["nmd_jdn"]) + 0.5), int(float(r["max_day"])))
    return out


def _ordered_months():
    ms = goryeo_months()
    return sorted(ms.items(), key=lambda kv: kv[1][0])


@lru_cache(maxsize=1)
def _month_index():
    om = _ordered_months()
    return om, {k: i for i, (k, _) in enumerate(om)}


def resolve_a(king, year, month, leap, gz, month_tol=1):
    """Path A. Returns dict(jdn, month_offset, day_in_month, jy) or None."""
    jy = julian_year(king, year)
    om, idx = _month_index()
    key = (jy, month, 1 if leap else 0)
    if key not in idx and leap:
        key = (jy, month, 0)
    if key not in idx:
        return None
    i0 = idx[key]
    offs = [0] + [s * k for k in range(1, month_tol + 1) for s in (-1, 1)]
    for off in offs:
        j = i0 + off
        if not 0 <= j < len(om):
            continue
        start, length = om[j][1]
        if gz is None:
            return dict(jdn=start, month_offset=off, day_in_month=1, jy=jy)
        d = start + (ganzhi_to_index(gz) - ganzhi_index(start)) % 60
        if d < start + length:
            return dict(jdn=d, month_offset=off, day_in_month=d - start + 1, jy=jy)
    return None


def resolve_b(king, year, month, leap, gz, month_tol=1):
    """Path B: own lunisolar reconstruction (mean qi, UTC+8), same reign-year table."""
    import lunisolar as L
    jy = julian_year(king, year)
    if gz is None:
        m = L.month_start(jy, month, leap) or L.month_start(jy, month, False)
        return None if m is None else dict(jdn=m[2], month_offset=0, day_in_month=1, jy=jy)
    c = L.resolve_record(jy, month, leap, ganzhi_to_index(gz), month_tol=month_tol)
    if not c:
        return None
    r = c[0]
    return dict(jdn=r["jdn"], month_offset=r["month_offset"], day_in_month=r["day_in_month"], jy=jy)


@lru_cache(maxsize=1)
def era_rows():
    rows = []
    with open(os.path.join(SM, "era_table.csv")) as f:
        for r in csv.DictReader(f):
            rows.append(r)
    return rows


def dynasty_eras(dyn_id):
    return [r for r in era_rows() if r["dyn_id"] == str(dyn_id)]


@lru_cache(maxsize=8)
def stream_months(stream):
    out = {}
    with open(os.path.join(SM, "lunar_table_dump.csv")) as f:
        for r in csv.DictReader(f):
            if r["cal_stream"] == str(stream):
                out[(int(r["ind_year"]), int(r["month"]), int(r["intercalary"]))] = (int(float(r["nmd_jdn"]) + 0.5), int(float(r["max_day"])))
    return out


def _jyear(jd):
    from calendar_utils import julian_from_jdn
    return julian_from_jdn(int(jd + 0.5))[0]


def resolve_chinese(recs, dyn_id, stream):
    """Year from era (chronological carry: the era start >= previous resolved year), then month/ganzhi on the stream."""
    eras = dynasty_eras(dyn_id)
    by_name = {}
    for r in eras:
        # use the start JDN (some rows carry an era_start_year that disagrees with their own start JDN)
        y0, yj = int(r["era_start_year"]), _jyear(float(r["era_start_jdn"]))
        by_name.setdefault(r["era_name"], []).append(y0 if abs(y0 - yj) <= 1 else yj)
    # sanmiao splits an era at ruler changes; the era's year count runs from the first start of each cluster
    for k, v in by_name.items():
        v = sorted(set(v))
        by_name[k] = [c for c in v if c == v[0] or all(c - d > 8 for d in v if d < c)]
    ms = stream_months(stream)
    prev_y = -10 ** 6
    out = []
    for r in recs:
        jy = None
        if r["era"] and r["year"]:
            starts = sorted(set(by_name.get(r["era"], [])))
            ok = [s for s in starts if s + r["year"] - 1 >= prev_y - 1]
            if ok:
                jy = ok[0] + r["year"] - 1
        jdn = None
        if jy is not None and r["month"]:
            key = (jy, r["month"], 1 if r["leap"] else 0)
            if key not in ms:
                key = (jy, r["month"], 0)
            if key in ms:
                st, ln = ms[key]
                d = st + (ganzhi_to_index(r["ganzhi"]) - ganzhi_index(st)) % 60
                r = dict(r, day_in_month=d - st + 1)
                # R1 MAJOR 3: a ganzhi that does not fall in the stated month cannot be dated; flag it, do not match it
                dim = d - st + 1
                if d > st + ln:  # one day of overflow allowed (calendar-vs-astronomy 朔 differences)
                    r = dict(r, flag="ganzhi_not_in_month")
                elif "朔" in r.get("text", "")[:4] and dim not in (1, 2, ln, ln + 1):
                    # R2 MINOR 7: an entry written as 朔 must fall on day 1 (+-1 day); otherwise it cannot be dated
                    r = dict(r, flag="shuo_not_at_month_start")
                else:
                    jdn = d
        if jy is not None:
            prev_y = jy
        out.append(dict(r, jy=jy, jdn=jdn))
    return out
