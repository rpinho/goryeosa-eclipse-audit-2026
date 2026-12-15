import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from calendar_utils import (jdn_from_julian, julian_from_jdn, jdn_from_gregorian,
                            ganzhi_index, ganzhi_name, ganzhi_to_index, GANZHI)


def test_julian_anchor_points():
    assert jdn_from_julian(-4712, 1, 1) == 0           # JD epoch
    assert jdn_from_julian(1582, 10, 4) == 2299160     # last Julian day before the Gregorian reform
    assert jdn_from_gregorian(1582, 10, 15) == 2299161
    assert jdn_from_gregorian(2000, 1, 1) == 2451545   # J2000.0 civil day
    assert jdn_from_julian(1999, 12, 19) == 2451545    # same day, Julian calendar


def test_roundtrip_random():
    rng = random.Random(1)
    for _ in range(20000):
        j = rng.randint(0, 2500000)
        assert jdn_from_julian(*julian_from_jdn(j)) == j


def test_julian_leap_years_bc():
    # astronomical year 0 (1 BC) and -4 (5 BC) are leap years in the proleptic Julian calendar
    assert jdn_from_julian(0, 3, 1) - jdn_from_julian(0, 2, 28) == 2
    assert jdn_from_julian(-4, 3, 1) - jdn_from_julian(-4, 2, 28) == 2
    assert jdn_from_julian(-1, 3, 1) - jdn_from_julian(-1, 2, 28) == 1
    assert jdn_from_julian(1, 1, 1) - jdn_from_julian(0, 1, 1) == 366


def test_ganzhi_anchor():
    # 2000-01-01 (Gregorian) is wuwu 戊午 (standard Chinese almanac value)
    assert ganzhi_name(jdn_from_gregorian(2000, 1, 1)) == "戊午"
    # Chunqiu, Duke Huan year 3, 7th month, renchen 壬辰 day: total eclipse identified as 709 BC July 17
    assert ganzhi_name(jdn_from_julian(-708, 7, 17)) == "壬辰"


def test_ganzhi_cycle():
    assert len(set(GANZHI)) == 60
    assert GANZHI[0] == "甲子" and GANZHI[59] == "癸亥"
    for j in range(2451545, 2451545 + 120):
        assert ganzhi_index(j + 60) == ganzhi_index(j)
        assert ganzhi_to_index(ganzhi_name(j)) == ganzhi_index(j)
