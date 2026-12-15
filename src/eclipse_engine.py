"""Local solar-eclipse circumstances from JPL DE441 via Skyfield, with a free Delta-T.

Geocentric apparent (of-date) Sun and Moon positions depend only on TT. Delta-T enters
only through Earth's rotation angle, so for a Delta-T offset dD (seconds, added to the
nominal model value) the apparent sidereal time is shifted by -1.00273781191 * dD seconds.
That lets one ephemeris evaluation serve a whole grid of Delta-T values.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
from skyfield.api import load
from skyfield import almanac

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")
EPH_OLD = os.path.join(DATA, "de441_part-1.bsp")   # -13200 .. 1969
EPH_NEW = os.path.join(DATA, "de440s.bsp")         # 1849 .. 2150 (used only for modern test eclipses)
JD_SWITCH = 2415020.5                               # AD 1900

R_EQ = 6378.137  # km, WGS84
F = 1 / 298.257223563
R_MOON = 1737.4  # km (IAU mean radius; k = 0.2725076 * 6378.137 = 1738.1; see FREEZE)
K_MOON = 0.2725076  # IAU 1982 lunar radius ratio used by NASA canons
R_SUN = 696000.0  # km (Espenak canon value 959.63" at 1 au)
SIDEREAL_RATE = 1.00273781191135448
DEG = np.pi / 180


@lru_cache(maxsize=1)
def timescale():
    return load.timescale()


@lru_cache(maxsize=2)
def _load(path):
    eph = load(path)
    return eph, eph["earth"], eph["sun"], eph["moon"]


def _eph(jd_tt=0.0):
    path = EPH_NEW if np.min(jd_tt) > JD_SWITCH else EPH_OLD
    return (timescale(),) + _load(path)


@lru_cache(maxsize=1)
def _hmnao():
    rows = [l.split() for l in open(os.path.join(DATA, "hmnao_a_2021.eop")) if l.strip() and not l.startswith("#")]
    mjd = np.array([float(r[0]) for r in rows])
    return mjd, -np.array([float(r[3]) for r in rows]) + 32.184, np.array([float(r[8]) for r in rows])


def delta_t_sigma(jd_tt):
    """1-sigma Delta-T uncertainty (s), interpolated from the HMNAO 2021 table (UT1-ERR column)."""
    mjd, _, err = _hmnao()
    return np.interp(np.asarray(jd_tt) - 2400000.5, mjd, err)


def delta_t_table(jd_tt):
    mjd, dT, _ = _hmnao()
    return np.interp(np.asarray(jd_tt) - 2400000.5, mjd, dT)


def nominal_delta_t(jd_tt):
    """Delta-T (s) from Skyfield's bundled Stephenson-Morrison-Hohenkerk 2016 (2020 update) spline."""
    ts = timescale()
    return ts.delta_t_function(np.asarray(jd_tt, dtype=float))


def geocentric(jd_tt):
    """Apparent of-date geocentric RA, Dec (rad), distances (km) of Sun and Moon; GAST (h) at nominal Delta-T."""
    ts, eph, earth, sun, moon = _eph(jd_tt)
    t = ts.tt_jd(np.asarray(jd_tt, dtype=float))
    e = earth.at(t)
    s_ra, s_dec, s_d = e.observe(sun).apparent().radec(epoch="date")
    m_ra, m_dec, m_d = e.observe(moon).apparent().radec(epoch="date")
    return dict(
        s_ra=s_ra.radians, s_dec=s_dec.radians, s_km=s_d.km,
        m_ra=m_ra.radians, m_dec=m_dec.radians, m_km=m_d.km,
        gast=t.gast, dT=t.delta_t,
    )


def _vec(ra, dec, d):
    cd = np.cos(dec)
    return np.stack([d * cd * np.cos(ra), d * cd * np.sin(ra), d * np.sin(dec)], axis=-1)


def _observer(lat_deg, lst_rad, h_km=0.0):
    phi = lat_deg * DEG
    e2 = F * (2 - F)
    n = R_EQ / np.sqrt(1 - e2 * np.sin(phi) ** 2)
    rxy = (n + h_km) * np.cos(phi)
    rz = (n * (1 - e2) + h_km) * np.sin(phi)
    return np.stack([rxy * np.cos(lst_rad), rxy * np.sin(lst_rad), rz * np.ones_like(lst_rad)], axis=-1)


@dataclass
class Local:
    mag: np.ndarray        # eclipse magnitude (fraction of solar diameter covered), clipped at 0
    sun_alt: np.ndarray    # topocentric geometric altitude of Sun centre (deg)
    jd_ut: np.ndarray      # UT of each sample
    mag_raw: np.ndarray = None  # magnitude before clipping at 0 (negative = Moon clear of the Sun)


def local_circumstances(g, jd_tt, lat, lon, dD=0.0):
    """Topocentric magnitude and solar altitude for samples g (from geocentric) at Delta-T = nominal + dD."""
    gast = g["gast"] - SIDEREAL_RATE * dD / 3600.0
    lst = (gast * 15.0 + lon) * DEG
    obs = _observer(lat, lst)
    vs = _vec(g["s_ra"], g["s_dec"], g["s_km"]) - obs
    vm = _vec(g["m_ra"], g["m_dec"], g["m_km"]) - obs
    ds = np.linalg.norm(vs, axis=-1)
    dm = np.linalg.norm(vm, axis=-1)
    cos_sep = np.sum(vs * vm, axis=-1) / (ds * dm)
    sep = np.arccos(np.clip(cos_sep, -1, 1))
    rs = np.arcsin(R_SUN / ds)
    rm = np.arcsin(K_MOON * R_EQ / dm)
    mag_raw = (rs + rm - sep) / (2 * rs)
    mag = np.clip(mag_raw, 0, None)
    # altitude of Sun: angle between topocentric Sun vector and local vertical (geodetic normal)
    phi = lat * DEG
    up = np.stack([np.cos(phi) * np.cos(lst), np.cos(phi) * np.sin(lst), np.sin(phi) * np.ones_like(lst)], axis=-1)
    alt = np.degrees(np.arcsin(np.sum(vs * up, axis=-1) / ds))
    jd_ut = np.asarray(jd_tt) - (g["dT"] + dD) / 86400.0
    return Local(mag=mag, sun_alt=alt, jd_ut=jd_ut, mag_raw=mag_raw)


def new_moons(jd_tt_start, jd_tt_end):
    """TT Julian dates of geocentric new moons (Skyfield almanac, ecliptic-longitude conjunction)."""
    ts, eph, *_ = _eph(jd_tt_start)
    t0, t1 = ts.tt_jd(jd_tt_start), ts.tt_jd(jd_tt_end)
    t, ph = almanac.find_discrete(t0, t1, almanac.moon_phases(eph))
    return t.tt[ph == 0]


def geocentric_eclipse_possible(jd_tt_conj, half_window_h=6.0, step_min=2.0):
    """True if a solar eclipse occurs somewhere on Earth near this conjunction, plus min gamma-like margin.

    Criterion: min geocentric Sun-Moon separation < pi_moon - pi_sun + s_moon + s_sun
    (Earth's equatorial radius used for parallax; small polar flattening ignored, see FREEZE).
    Returns (bool, margin_deg) where margin > 0 means an eclipse occurs.
    """
    n = int(2 * half_window_h * 60 / step_min) + 1
    jd = jd_tt_conj + np.linspace(-half_window_h, half_window_h, n) / 24.0
    g = geocentric(jd)
    vs = _vec(g["s_ra"], g["s_dec"], g["s_km"])
    vm = _vec(g["m_ra"], g["m_dec"], g["m_km"])
    sep = np.arccos(np.clip(np.sum(vs * vm, -1) / (g["s_km"] * g["m_km"]), -1, 1))
    lim = np.arcsin(R_EQ / g["m_km"]) - np.arcsin(R_EQ / g["s_km"]) + np.arcsin(K_MOON * R_EQ / g["m_km"]) + np.arcsin(R_SUN / g["s_km"])
    margin = np.degrees(np.max(lim - sep))
    return bool(margin > 0), float(margin)


@dataclass
class Visibility:
    max_mag: float          # max magnitude with Sun above the altitude limit
    max_mag_any: float      # max magnitude ignoring the horizon
    jd_ut_max: float        # UT of max visible magnitude (nan if none)
    sun_alt_at_max: float


def visibility(jd_tt_conj, lat, lon, dD_grid=(0.0,), alt_limit=-0.8333, half_window_h=8.0, step_min=1.0):
    """Max visible eclipse magnitude at (lat, lon) around a conjunction for each Delta-T offset in dD_grid."""
    n = int(2 * half_window_h * 60 / step_min) + 1
    jd = jd_tt_conj + np.linspace(-half_window_h, half_window_h, n) / 24.0
    g = geocentric(jd)
    out = []
    for dD in dD_grid:
        L = local_circumstances(g, jd, lat, lon, dD)
        ok = L.sun_alt > alt_limit
        mm = np.where(ok, L.mag, 0.0)
        i = int(np.argmax(mm))
        vis = float(mm[i])
        if vis <= 0:
            # R2 MINOR 9: with nothing visible, report the Sun's altitude at greatest eclipse ignoring the horizon
            # (or, with no eclipse at this place at all, at closest topocentric approach: magnitude before clipping)
            i = int(np.argmax(L.mag)) if L.mag.max() > 0 else int(np.argmax(L.mag_raw))
        out.append(Visibility(
            max_mag=vis, max_mag_any=float(L.mag.max()),
            jd_ut_max=float(L.jd_ut[i]) if vis > 0 else float("nan"),
            sun_alt_at_max=float(L.sun_alt[i]),
        ))
    return out
