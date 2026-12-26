# AI-assisted (Claude), 2026-12-26, see ai_log.md
"""Night offset for cached forecasts.

The same snow gives a longer reported visibility at night (a lamp is seen
further than a dark object), so fewer bands reach the squall threshold, and no
model here has a daylight input. One number per fold and horizon, the shift in
log-odds at night, is fitted on the validation winter and applied to the test
winter."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit

NIGHT_DEG = -6.0                    # civil twilight


def sun_elevation(lat_deg, lon_deg, when) -> np.ndarray:
    """Solar elevation in degrees (within about half a degree)."""
    t = pd.DatetimeIndex(when).tz_convert("UTC")
    doy, hour = t.dayofyear.to_numpy(), t.hour.to_numpy() + t.minute.to_numpy() / 60
    dec = np.radians(-23.44) * np.cos(2 * np.pi * (doy + 10) / 365.25)
    b = 2 * np.pi * (doy - 81) / 364
    eot_h = (9.87 * np.sin(2 * b) - 7.53 * np.cos(b) - 1.5 * np.sin(b)) / 60
    ha = np.radians(15 * (hour + np.asarray(lon_deg, float) / 15 + eot_h - 12))
    lat = np.radians(np.asarray(lat_deg, float))
    return np.degrees(np.arcsin(np.sin(lat) * np.sin(dec) + np.cos(lat) * np.cos(dec) * np.cos(ha)))


def fit_shifts(p, y, w, night) -> tuple[float, float]:
    """Log-odds shifts (night, day) that make the weighted mean forecast match the
    weighted onset count in each group. A group without onsets keeps its forecast."""
    z = logit(np.clip(p, 1e-9, 1 - 1e-9))
    out = []
    for g in (night, ~night):
        hits = np.sum(w[g] * y[g])
        out.append(0.0 if hits == 0 else brentq(lambda a: np.sum(w[g] * expit(z[g] + a)) - hits, -10, 10))
    return tuple(out)


def shift(p, night, shifts) -> np.ndarray:
    return expit(logit(np.clip(p, 1e-9, 1 - 1e-9)) + np.where(night, *shifts))
