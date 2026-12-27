# SPDX-License-Identifier: MIT

# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy"]
# ///
"""Compute the eclipse of Io by Ganymede on 24 December 2026.

Source: JPL Horizons (https://ssd.jpl.nasa.gov/horizons/), vectors in TDB,
fetched on each run. Prints contact times in IST and Io's remaining light.

Model: spherical moons, a uniformly bright Sun, and a uniformly bright face of
Io as seen from the Sun. The real minimum can differ slightly.
"""
import datetime as dt
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import numpy as np

C, R_SUN, R_GAN, R_IO = 299792.458, 695700.0, 2631.2, 1821.6  # km/s, km
TDB_UT = 69.2 / 86400  # days
START = 2461399.25  # 2026-12-24 18:00 UT = 23:30 IST


def vectors(target, center):
    q = {"format": "text", "COMMAND": f"'{target}'", "EPHEM_TYPE": "VECTORS", "CENTER": f"'{center}'",
         "START_TIME": "'2026-12-24 16:30'", "STOP_TIME": "'2026-12-24 19:00'", "STEP_SIZE": "'1m'",
         "VEC_TABLE": "1", "VEC_CORR": "'LT'" if center == "500@399" else "'NONE'", "CSV_FORMAT": "YES"}
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
    body = urllib.request.urlopen(url, timeout=40).read().decode()
    rows = body.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    return np.array([[float(r.split(",")[i]) for i in (0, 2, 3, 4)] for r in rows])


def at(table, t):
    k = int(round((t - table[0, 0]) * 1440))
    w = table[k - 2:k + 3]
    return np.array([np.polyfit((w[:, 0] - t) * 1440, w[:, i], 3)[-1] for i in (1, 2, 3)])


def sun_left(d, rs, rp):
    """Visible fraction of a disk of radius rs behind a disk of radius rp."""
    d = np.maximum(d, 1e-9)
    hidden = np.where(d <= rp - rs, 1.0, 0.0)
    m = (d > rp - rs) & (d < rp + rs)
    x = d[m]
    a = np.arccos((x**2 + rs**2 - rp**2) / (2 * x * rs))
    b = np.arccos((x**2 + rp**2 - rs**2) / (2 * x * rp))
    hidden[m] = (rs**2 * (a - np.sin(2 * a) / 2) + rp**2 * (b - np.sin(2 * b) / 2)) / (np.pi * rs**2)
    return 1 - hidden


def main():
    jobs = [("501", "500@399"), ("503", "500@599"), ("501", "500@599"), ("10", "500@599")]
    with ThreadPoolExecutor(2) as pool:
        seen, gan, io, sun = pool.map(lambda j: vectors(*j), jobs)
    g = np.linspace(-1, 1, 161)
    X, Y = np.meshgrid(g, g)
    disk = X**2 + Y**2 <= 1
    rows = []
    for s in range(-720, 1081, 5):
        t = START + s / 86400 + TDB_UT
        ti = t - np.linalg.norm(at(seen, t)) / C / 86400  # light leaves Io
        i, S = at(io, ti), at(sun, ti)
        p = at(gan, ti - np.linalg.norm(i - at(gan, ti)) / C / 86400)
        D = np.linalg.norm(p - S)
        u = (p - S) / D
        d = (i - p) @ u
        off = i - p - d * u
        e1 = np.cross(u, [0, 0, 1])
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(e1, u)
        r = np.hypot(off @ e1 + X * R_IO, off @ e2 + Y * R_IO) / d
        light = sun_left(r, R_SUN / (D + d), R_GAN / d)[disk].mean()
        rows.append((s, np.linalg.norm(off), R_GAN - d * (R_SUN - R_GAN) / D, R_GAN + d * (R_SUN + R_GAN) / D, light))
    a = np.array(rows)

    def ist(s):
        return (dt.datetime(2026, 12, 24, 23, 30) + dt.timedelta(seconds=float(s))).strftime("%H:%M:%S")

    for name, limit in (("Penumbra", a[:, 3] + R_IO), ("Umbra", a[:, 2] + R_IO)):
        on = a[a[:, 1] < limit, 0]
        print(f"{name:9s} {ist(on[0])} to {ist(on[-1])} IST")
    k = a[:, 4].argmin()
    print(f"Minimum   {ist(a[k, 0])} IST, {100 * a[k, 4]:.1f}% of light left ({-2.5 * np.log10(a[k, 4]):.1f} mag fainter)")
    table = a[(a[:, 0] >= -600) & (a[:, 0] <= 780)][::6, 4]
    print("LIGHT =", ",".join(f"{100 * v:.1f}" for v in table))


main()
