import os
"""Independent (blind) solar-eclipse visibility check with astropy + JPL DE441.

For each row of dates.csv (proleptic Julian civil date, Kaesong local day),
find the new moon within the local day +-2 days and compute local circumstances
at Kaesong (37.97 N, 126.55 E, sea level).

Delta-T = TT - UT1 from the HMNAO 2021 EOP file (SMH 2016/2020),
Delta-T = -(UT1-TAI) + 32.184 s, linear in MJD.

Time handling: we build astropy Times in the UT1 scale from our own UT JD and
set delta_ut1_utc per element. For pre-1960 dates ERFA's TAI-UTC is 0, so
UTC == TAI and delta_ut1_utc = UT1 - TAI = 32.184 - DeltaT. astropy then gets
TT = UT1 + DeltaT for the ephemeris and uses UT1 for the Earth rotation angle.
selftest_deltat() verifies both.
"""
import csv
import sys
import warnings

import numpy as np
from astropy import units as u
from astropy.coordinates import (AltAz, EarthLocation, GeocentricTrueEcliptic,
                                 get_body, solar_system_ephemeris)
from astropy.time import Time
from astropy.utils import iers

warnings.filterwarnings("ignore")
iers.conf.auto_download = False
iers.conf.auto_max_age = None
iers.conf.iers_degraded_accuracy = "ignore"

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # lane root (was hard-coded; R2 MINOR 10)
DE441 = f"{HERE}/data/de441_part-1.bsp"
DE440S = f"{HERE}/data/de440s.bsp"
EOP = f"{HERE}/data/hmnao_a_2021.eop"

R_SUN = 696000.0  # km
R_MOON = 0.2725076 * 6378.137  # km
R_EARTH = 6378.137
H0 = -0.8333  # deg, sun centre altitude threshold

KAESONG = (37.97, 126.55)


# ---------------------------------------------------------------- Delta-T
def load_eop():
    mjd, ut1tai = [], []
    with open(EOP, "rb") as f:
        for raw in f.read().replace(b"\x00", b" ").splitlines():
            line = raw.decode("ascii", "ignore").strip()
            if not line or line.startswith("#"):
                continue
            p = line.split()
            mjd.append(float(p[0]))
            ut1tai.append(float(p[3]))
    mjd = np.array(mjd)
    o = np.argsort(mjd)
    return mjd[o], np.array(ut1tai)[o]


_EOP_MJD, _EOP_UT1TAI = load_eop()


def delta_t(mjd):
    """TT - UT1 in seconds, linear interpolation in MJD."""
    return -np.interp(mjd, _EOP_MJD, _EOP_UT1TAI) + 32.184


# ---------------------------------------------------------------- calendars
def julian_cal_to_jd0(y, m, d):
    """JD at 0h UT of a proleptic Julian-calendar date (astronomical year)."""
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    jdn = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083
    return jdn - 0.5


def gregorian_to_jd0(y, m, d):
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    jdn = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    return jdn - 0.5


# ---------------------------------------------------------------- times
def ut_times(jd_ut, dt_extra=0.0):
    """astropy Time in UT1 scale, with delta_ut1_utc set from our Delta-T."""
    jd_ut = np.atleast_1d(np.asarray(jd_ut, dtype=float))
    dt = delta_t(jd_ut - 2400000.5) + dt_extra
    # Build in TT (so ephemeris light-time arithmetic stays in a uniform scale)
    # and attach UT1-UTC so astropy's Earth rotation uses our Delta-T.
    t = Time(jd_ut, dt / 86400.0, format="jd", scale="tt")
    t.delta_ut1_utc = 32.184 - dt  # UT1 - UTC with UTC == TAI pre-1960
    return t, dt


def ut_times_modern(jd_ut):
    """For the 2017 self test: let astropy use its built-in IERS/leap seconds."""
    jd_ut = np.atleast_1d(np.asarray(jd_ut, dtype=float))
    return Time(jd_ut, format="jd", scale="utc")


# ---------------------------------------------------------------- geometry
def geo_elong_lon(t):
    """Moon - Sun apparent ecliptic longitude difference (deg, wrapped), geocentric."""
    s = get_body("sun", t).transform_to(GeocentricTrueEcliptic(equinox=t))
    m = get_body("moon", t).transform_to(GeocentricTrueEcliptic(equinox=t))
    d = (m.lon.deg - s.lon.deg + 180.0) % 360.0 - 180.0
    return d


def geo_global(t):
    """Geocentric separation and global eclipse limit (deg)."""
    s = get_body("sun", t)
    m = get_body("moon", t)
    sep = s.separation(m).deg
    ds = s.distance.to_value(u.km)
    dm = m.distance.to_value(u.km)
    pim = np.degrees(np.arcsin(R_EARTH / dm))
    pis = np.degrees(np.arcsin(R_EARTH / ds))
    ssun = np.degrees(np.arcsin(R_SUN / ds))
    smoon = np.degrees(np.arcsin(R_MOON / dm))
    return sep, pim - pis + ssun + smoon


def topo(t, loc):
    """Topocentric apparent circumstances. Returns mag, sun_alt (geometric)."""
    frame = AltAz(obstime=t, location=loc, pressure=0 * u.hPa)
    s = get_body("sun", t, loc).transform_to(frame)
    m = get_body("moon", t, loc).transform_to(frame)
    sep = np.radians(s.separation(m).deg)
    ds = s.distance.to_value(u.km)
    dm = m.distance.to_value(u.km)
    ssun = np.arcsin(R_SUN / ds)
    smoon = np.arcsin(R_MOON / dm)
    mag = np.clip((ssun + smoon - sep) / (2 * ssun), 0, None)
    return mag, s.alt.deg


def find_new_moon(jd_center, half_days=3.0, mk=ut_times):
    """Conjunction in ecliptic longitude within jd_center +- half_days (UT JD)."""
    jd = np.arange(jd_center - half_days, jd_center + half_days + 1e-9, 1 / 12)
    t = mk(jd)[0] if mk is ut_times else mk(jd)
    d = geo_elong_lon(t)
    idx = np.where((d[:-1] < 0) & (d[1:] >= 0))[0]
    if len(idx) == 0:
        return None
    i = idx[0]
    a, b = jd[i], jd[i + 1]
    for _ in range(30):  # bisection
        c = 0.5 * (a + b)
        tc = mk(c)[0] if mk is ut_times else mk(c)
        if geo_elong_lon(tc)[0] < 0:
            a = c
        else:
            b = c
    return 0.5 * (a + b)


def circumstances(jd_nm, lat, lon, dt_extra=0.0, modern=False, step_min=1.0):
    loc = EarthLocation.from_geodetic(lon * u.deg, lat * u.deg, 0 * u.m)
    jd = jd_nm + np.arange(-8 * 60, 8 * 60 + 1e-9, step_min) / 1440.0
    t = ut_times_modern(jd) if modern else ut_times(jd, dt_extra)[0]
    mag, alt = topo(t, loc)
    sep, lim = geo_global(t)
    glob = bool(np.any(sep < lim))
    vis = alt > H0
    if np.any(vis & (mag > 0)):
        k = np.argmax(np.where(vis, mag, -1))
        vmag = float(mag[k])
        jd_vmax = float(jd[k])
    else:
        vmag, jd_vmax = 0.0, None
    kk = int(np.argmax(mag))
    return dict(glob=glob, vmag=vmag, jd_vmax=jd_vmax, mag_any=float(mag[kk]),
                jd_max_any=float(jd[kk]), alt_at_max_any=float(alt[kk]))


def local_mean_h(jd_ut, lon):
    if jd_ut is None:
        return float("nan")
    frac = (jd_ut + 0.5) % 1.0  # UT hours since 0h UT
    return ((frac * 24.0 + lon / 15.0) % 24.0)


# ---------------------------------------------------------------- main
def run_dates():
    solar_system_ephemeris.set(DE441)
    lat, lon = KAESONG
    rows = list(csv.DictReader(open(f"{HERE}/independent_check/dates.csv")))
    out = []
    for r in rows:
        y, m, d = map(int, r["julian_calendar_date_civil"].split("-"))
        jd0 = julian_cal_to_jd0(y, m, d)
        # local mean midnight starting the civil day, in UT
        jd_loc0 = jd0 - lon / 360.0
        win_lo, win_hi = jd_loc0 - 2.0, jd_loc0 + 3.0
        jd_mid = jd_loc0 + 0.5
        nm = find_new_moon(jd_mid, 3.0)
        nm_in = nm is not None and win_lo <= nm < win_hi
        if nm is None:
            res = dict(rid=r["rid"], date=r["julian_calendar_date_civil"],
                       newmoon_found=False, global_eclipse=False, visible_mag=0.0,
                       mag_ignoring_horizon=0.0, local_time_h=float("nan"))
        else:
            c = circumstances(nm, lat, lon)
            # visible maximum must fall in the +-2 local-day window to count
            vmag = c["vmag"]
            if c["jd_vmax"] is not None and not (win_lo <= c["jd_vmax"] < win_hi):
                vmag = 0.0
            res = dict(rid=r["rid"], date=r["julian_calendar_date_civil"],
                       newmoon_found=bool(nm_in), global_eclipse=c["glob"] and nm_in,
                       visible_mag=round(vmag if nm_in else 0.0, 4),
                       mag_ignoring_horizon=round(c["mag_any"] if nm_in else 0.0, 4),
                       local_time_h=round(local_mean_h(c["jd_vmax"], lon), 3)
                       if (nm_in and vmag > 0) else float("nan"))
        out.append(res)
        print(res, flush=True)
    with open(f"{HERE}/independent_check/indep_results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    n = len(out)
    a = sum(1 for o in out if o["visible_mag"] >= 0.05)
    b = sum(1 for o in out if o["global_eclipse"] and o["visible_mag"] < 0.05)
    c_ = sum(1 for o in out if o["newmoon_found"] and not o["global_eclipse"])
    dn = sum(1 for o in out if not o["newmoon_found"])
    print(f"\nN={n}  visible_mag>=0.05: {a}  global but visible<0.05: {b}  "
          f"no global eclipse (new moon found): {c_}  no new moon within +-2d: {dn}")


def selftest_deltat():
    """Check astropy TT-UT1 equals our Delta-T and that +3600 s shifts local circumstances."""
    solar_system_ephemeris.set(DE441)
    jd = julian_cal_to_jd0(-135, 4, 15) + 0.4
    t, dt = ut_times(jd)
    got = (t.tt.jd - t.ut1.jd) * 86400
    print(f"[deltat] 136 BC: our DeltaT={dt[0]:.1f}s astropy TT-UT1={got[0]:.1f}s")
    lat, lon = 32.55, 44.42
    nm = find_new_moon(jd, 2.0)
    c0 = circumstances(nm, lat, lon, step_min=0.5)
    c1 = circumstances(nm, lat, lon, dt_extra=3600.0, step_min=0.5)
    # With DeltaT +1 h, same TT event happens 1 h earlier in UT -> local max at UT-1h,
    # and the shadow path is displaced 15 deg west, so local circumstances change.
    print(f"[deltat] Babylon max (ignoring horizon) UT JD {c0['jd_max_any']:.5f} mag {c0['mag_any']:.3f}"
          f" | DeltaT+3600s: UT JD {c1['jd_max_any']:.5f} mag {c1['mag_any']:.3f}"
          f" | UT shift {(c1['jd_max_any']-c0['jd_max_any'])*24:+.3f} h")


def selftest_2017():
    solar_system_ephemeris.set(DE440S)
    lat, lon = 44.633, -121.129
    jd = gregorian_to_jd0(2017, 8, 21) + 0.7
    nm = find_new_moon(jd, 2.0, mk=ut_times_modern)
    c = circumstances(nm, lat, lon, modern=True, step_min=0.1)
    ut = ((c["jd_vmax"] + 0.5) % 1) * 24
    print(f"[2017] Madras OR: visible mag {c['vmag']:.4f} at {int(ut):02d}:{(ut%1)*60:05.2f} UT; global={c['glob']}")


def selftest_babylon():
    solar_system_ephemeris.set(DE441)
    lat, lon = 32.55, 44.42
    jd = julian_cal_to_jd0(-135, 4, 15) + 0.5 - lon / 360
    nm = find_new_moon(jd, 2.0)
    c = circumstances(nm, lat, lon, step_min=0.25)
    print(f"[-135] Babylon: new moon UT JD {nm:.4f}; visible mag {c['vmag']:.4f} at LMT "
          f"{local_mean_h(c['jd_vmax'], lon):.3f} h; DeltaT={delta_t(nm-2400000.5):.0f}s; global={c['glob']}")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("selftest", "all"):
        selftest_2017()
        selftest_babylon()
        selftest_deltat()
    if what in ("run", "all"):
        run_dates()
