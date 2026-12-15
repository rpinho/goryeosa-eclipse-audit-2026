"""Calendar helpers: proleptic Julian calendar <-> Julian Day Number, sexagenary day.

Conventions (frozen in FREEZE.md):
- Years are astronomical: 1 BC = 0, 2 BC = -1.
- JDN is the integer Julian Day Number of the civil day (the day whose noon is JD = JDN).
- Sexagenary (ganzhi) day index: 0 = jiazi 甲子 ... 59 = guihai 癸亥; index = (JDN + 49) mod 60.
"""
from __future__ import annotations

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
GANZHI = [STEMS[i % 10] + BRANCHES[i % 12] for i in range(60)]


def jdn_from_julian(year: int, month: int, day: int) -> int:
    """JDN of a proleptic Julian-calendar date (astronomical year)."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - 32083


def julian_from_jdn(jdn: int) -> tuple[int, int, int]:
    c = jdn + 32082
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = d - 4800 + m // 10
    return year, month, day


def jdn_from_gregorian(year: int, month: int, day: int) -> int:
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def ganzhi_index(jdn: int) -> int:
    return (jdn + 49) % 60


def ganzhi_name(jdn: int) -> str:
    return GANZHI[ganzhi_index(jdn)]


def ganzhi_to_index(name: str) -> int:
    return GANZHI.index(name)


def year_label(year: int) -> str:
    return f"{1 - year} BC" if year <= 0 else f"AD {year}"
