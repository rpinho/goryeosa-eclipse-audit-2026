import os, sys
import numpy as np
import pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import eclipse_engine as E
from calendar_utils import jdn_from_gregorian, jdn_from_julian


def conj_near(jdn, days=2):
    nm = E.new_moons(jdn - days, jdn + days)
    assert len(nm) == 1
    return nm[0]


def vis(jdn, lat, lon, **kw):
    return E.visibility(conj_near(jdn), lat, lon, **kw)[0]


def test_2017_total_madras_oregon():
    v = vis(jdn_from_gregorian(2017, 8, 21), 44.633, -121.129)
    assert v.max_mag > 1.0
    ut_h = (v.jd_ut_max + 0.5) % 1 * 24
    assert abs(ut_h - (17 + 20 / 60)) < 0.1   # mid-eclipse ~17:20 UT


def test_1999_total_munich():
    v = vis(jdn_from_gregorian(1999, 8, 11), 48.14, 11.58)
    assert v.max_mag > 1.0


def test_2023_annular_albuquerque():
    v = vis(jdn_from_gregorian(2023, 10, 14), 35.08, -106.65)
    # magnitude here = (r_sun + r_moon - sep) / (2 r_sun); at central annular phase that is (1 + k)/2 ~ 0.97-0.98
    assert 0.95 < v.max_mag < 0.99
    assert v.max_mag < 1.0


def test_2017_invisible_sydney():
    v = vis(jdn_from_gregorian(2017, 8, 21), -33.87, 151.21)
    assert v.max_mag == 0.0


def test_horizon_rule_hides_night_eclipse():
    # 2017-08-21 from Beijing: the shadow passes while the Sun is below the horizon
    v = vis(jdn_from_gregorian(2017, 8, 21), 39.9, 116.4)
    assert v.max_mag == 0.0


def test_delta_t_shift_equals_longitude_shift():
    c = conj_near(jdn_from_gregorian(1999, 8, 11))
    a = E.visibility(c, 48.14, 11.58, dD_grid=(3600.0,))[0]
    # +3600 s of Delta-T means UT is earlier, Earth has turned 15.041 deg less: same sky as an observer 15.041 deg further west
    b = E.visibility(c, 48.14, 11.58 - 15.0 * E.SIDEREAL_RATE, dD_grid=(0.0,))[0]
    assert abs(a.max_mag - b.max_mag) < 2e-3


def test_global_count_21st_century():
    # NASA Five Millennium Canon: 224 solar eclipses in 2001-2100
    j0 = jdn_from_gregorian(2001, 1, 1) - 0.5
    j1 = jdn_from_gregorian(2101, 1, 1) - 0.5
    nms = E.new_moons(j0, j1)
    n = sum(E.geocentric_eclipse_possible(c)[0] for c in nms)
    assert n == 224


def test_nominal_delta_t_values():
    # Stephenson-Morrison-Hohenkerk 2016/2020: Delta-T ~ 17000 s at 500 BC, ~ 1600 s at AD 1000 (order of magnitude check)
    dT_m500 = float(E.nominal_delta_t(jdn_from_julian(-499, 1, 1)))
    dT_1000 = float(E.nominal_delta_t(jdn_from_julian(1000, 1, 1)))
    assert 15000 < dT_m500 < 19000
    assert 1200 < dT_1000 < 2000


def test_delta_t_model_matches_hmnao_table():
    for y in (-700, -300, 100, 500, 900, 1300):
        jd = 2451545 + (y - 2000) * 365.25
        assert abs(float(E.nominal_delta_t(jd)) - float(E.delta_t_table(jd))) < 10
    assert 150 <= float(E.delta_t_sigma(2451545 - 2500 * 365.25)) <= 180   # 500 BC
    assert float(E.delta_t_sigma(2451545 - 900 * 365.25)) <= 25            # AD 1100
