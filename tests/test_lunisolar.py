import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import lunisolar as L
from calendar_utils import jdn_from_gregorian, jdn_from_julian, ganzhi_to_index


def first(y, m, leap=False):
    return L.month_start(y, m, leap, qi="true")[2]


def test_modern_new_years():
    # Chinese New Year (true qi, UTC+8): 2020-01-25, 2023-01-22, 2024-02-10
    assert first(2020, 1) == jdn_from_gregorian(2020, 1, 25)
    assert first(2023, 1) == jdn_from_gregorian(2023, 1, 22)
    assert first(2024, 1) == jdn_from_gregorian(2024, 2, 10)


def test_modern_leap_months():
    assert first(2020, 4, True) == jdn_from_gregorian(2020, 5, 23)   # leap 4th month 2020
    assert first(2023, 2, True) == jdn_from_gregorian(2023, 3, 22)   # leap 2nd month 2023
    assert len(L.lunar_year(2023, qi="true")) == 13
    assert len(L.lunar_year(2024, qi="true")) == 12


def test_year_lengths_plausible():
    for y in range(900, 960):
        ms = L.lunar_year(y)
        assert len(ms) in (12, 13)
        assert [m[0] for m in ms if not m[1]] == list(range(1, 13))
        for a, b in zip(ms, ms[1:]):
            assert a[3] == b[2] and 29 <= a[3] - a[2] <= 30


def test_resolve_chunqiu_709bc_style():
    # a record "month 7, renchen" in a year whose month 7 begins on that day resolves to day 1
    y, m = 1000, 7
    start = L.month_start(y, m)[2]
    from calendar_utils import ganzhi_index
    c = L.resolve_record(y, m, False, ganzhi_index(start))
    assert c[0]["jdn"] == start and c[0]["day_in_month"] == 1 and c[0]["month_offset"] == 0


def test_resolve_month_11_12_belong_to_same_lunar_year():
    # regression: months 11/12 of lunar year Y start in Nov/Dec of Julian Y, not of Y-1
    for y in (1013, 1024, 1350):
        for mo in (11, 12):
            st = L.month_start(y, mo)[2]
            c = L.resolve_record(y, mo, False, __import__("calendar_utils").ganzhi_index(st))
            assert c[0]["jdn"] == st
            assert jdn_from_julian(y, 10, 15) < st < jdn_from_julian(y + 1, 2, 20)
