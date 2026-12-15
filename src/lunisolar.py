"""Reconstruct East Asian lunisolar months (true new moons; true or mean major solar terms).

Rules (frozen in FREEZE.md):
- A month starts on the local civil day (meridian `tz_hours`, default UTC+8 = 120 E) containing the true new moon.
- Month 11 is the month containing the winter solstice.
- If 13 months lie between two month-11 starts, the first month with no major solar term (zhongqi) is a leap
  month and repeats the previous month's number.
- qi='true': true solar longitude multiples of 30 deg. qi='mean' (pingqi, used before 1645): zhongqi spaced by
  tropical-year/12 from the true winter solstice.
This is an approximation of the historical calendars (which used their own lunar and solar theories); the
record resolver therefore allows month +-1 and day-in-month tolerance (see resolve_record).
"""
from __future__ import annotations

from functools import lru_cache
import numpy as np
from skyfield import almanac

import eclipse_engine as E
from calendar_utils import jdn_from_julian, ganzhi_index

TROP_YEAR = 365.24219


def _local_jdn(jd_tt, tz_hours):
    jd_ut = np.asarray(jd_tt) - E.nominal_delta_t(jd_tt) / 86400.0
    return np.floor(jd_ut + 0.5 + tz_hours / 24.0).astype(int)


@lru_cache(maxsize=4096)
def winter_solstice_tt(year):
    ts, eph, *_ = E._eph(jdn_from_julian(year, 12, 1))
    t0 = ts.tt_jd(jdn_from_julian(year, 11, 25))
    t1 = ts.tt_jd(jdn_from_julian(year + 1, 1, 10))
    t, s = almanac.find_discrete(t0, t1, almanac.seasons(eph))
    return float(t.tt[s == 3][0])


def _major_terms_tt(ws_tt, ws_next_tt, qi, year):
    if qi == "mean":
        return ws_tt + np.arange(0, 13) * (ws_next_tt - ws_tt) / 12.0
    ts, eph, *_ = E._eph(ws_tt)
    from skyfield.almanac_east_asia import solar_terms
    t, idx = almanac.find_discrete(ts.tt_jd(ws_tt - 1), ts.tt_jd(ws_next_tt + 1), solar_terms(eph))
    major = t.tt[idx % 2 == 0]
    return major


@lru_cache(maxsize=4096)
def _sequence(year, qi, tz_hours):
    """Months from month 11 of lunar year `year` (containing WS of Dec `year`) to month 11 of next year."""
    ws1, ws2 = winter_solstice_tt(year), winter_solstice_tt(year + 1)
    nm = E.new_moons(ws1 - 35, ws2 + 35)
    nm_day = _local_jdn(nm, tz_hours)
    ws1_d, ws2_d = int(_local_jdn(ws1, tz_hours)), int(_local_jdn(ws2, tz_hours))
    i0 = int(np.nonzero(nm_day <= ws1_d)[0][-1])
    i1 = int(np.nonzero(nm_day <= ws2_d)[0][-1])
    starts = [int(d) for d in nm_day[i0:i1 + 1]]
    n_months = len(starts) - 1
    zq = _local_jdn(_major_terms_tt(ws1, ws2, qi, year), tz_hours)
    months = []  # (number, leap, start_jdn, end_jdn_exclusive)
    leap_done = n_months == 12
    num = 11
    for k in range(n_months):
        a, b = starts[k], starts[k + 1]
        has_zq = bool(np.any((zq >= a) & (zq < b)))
        if k > 0 and not leap_done and not has_zq:
            months.append((num, True, a, b))
            leap_done = True
            continue
        if k > 0:
            num = num % 12 + 1
        months.append((num, False, a, b))
    return months


def _split(seq):
    k = next(i for i, m in enumerate(seq) if m[0] == 1 and not m[1])
    return seq[:k], seq[k:]


def lunar_year(year, qi="mean", tz_hours=8.0):
    """List of (month, leap, start_jdn, end_jdn) for lunar year `year` (month 1 starts ~Jan/Feb of Julian `year`)."""
    return _split(_sequence(year - 1, qi, tz_hours))[1] + _split(_sequence(year, qi, tz_hours))[0]


def month_start(year, month, leap=False, qi="mean", tz_hours=8.0):
    for m in lunar_year(year, qi, tz_hours):
        if m[0] == month and m[1] == leap:
            return m
    return None


def resolve_record(year, month, leap, ganzhi, qi="mean", tz_hours=8.0, month_tol=1):
    """Candidate JDNs for a record dated (lunar year, month, leap, ganzhi index).

    Returns a list of dicts sorted by preference: exact month first, then +-1 month.
    Each has jdn, month_offset (record month vs reconstructed month), day_in_month (1 = first day).
    """
    prev, cur, nxt = (lunar_year(y, qi, tz_hours) for y in (year - 1, year, year + 1))
    months = prev + cur + nxt
    idx = None
    for i, m in enumerate(cur):
        if m[0] == month and m[1] == leap:
            idx = len(prev) + i
            break
    if idx is None and leap:  # leap month not reconstructed: fall back to the ordinary month of that number
        return resolve_record(year, month, False, ganzhi, qi, tz_hours, month_tol)
    if idx is None:
        return []
    out = []
    for off in range(-month_tol, month_tol + 1):
        j = idx + off
        if not 0 <= j < len(months):
            continue
        a, b = months[j][2], months[j][3]
        for d in range(a, b):
            if ganzhi_index(d) == ganzhi:
                out.append(dict(jdn=d, month_offset=off, day_in_month=d - a + 1, month_len=b - a))
    out.sort(key=lambda r: (abs(r["month_offset"]), r["month_offset"]))
    return out
