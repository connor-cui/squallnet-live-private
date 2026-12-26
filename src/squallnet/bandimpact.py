# AI-assisted (Claude), 2026-12-26, see ai_log.md
"""What an approaching band has already done to the stations it crossed.

Most of the radar model's top false alarms are bands that arrive without
collapsing visibility. Echo strength does not settle that, but the stations
behind the band already reported it. Each METAR from another station is moved
along the observed radar motion at the forecast station: a report `age` minutes
old, `along` km up the track, describes air due here `along / speed - age`
minutes after the issue. Reports within TRACK_KM of the track are summarised
for air due in the next hour and in hours 1-3.

Same cut-offs as features.py: reports at or before issue - OBS_CUTOFF_MIN, and
radar motion from frames available at the issue. Development winters only."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import config, features, radarfx

TRACK_KM, MAX_KM, MIN_KM = 40.0, 300.0, 8.0
MIN_SPEED = 0.2                                  # km/min; slower motion has no usable travel time
LOOKBACK_MIN = 180
WINDOWS = {"1h": (-20.0, 60.0), "3h": (60.0, 180.0)}      # -20: echo just arriving, motion is not exact
STATS = ["n", "vis_min", "low_share", "vis_drop", "temp_drop", "pres_jump", "gust"]
COLUMNS = [f"impact_{s}_{w}" for w in WINDOWS for s in STATS] + ["impact_eta_collapse"]
VERSION = "bandimpact-1"
_MIN = 60_000_000_000


def path_for(winter: int) -> Path:
    return config.PROCESSED / f"radar_impact_{winter}.parquet"


def report_table(obs: dict, stations: list) -> dict:
    """Every report of every station, time-sorted, with its change over the past hour."""
    parts = []
    for k, s in enumerate(stations):
        a = obs.get(s)
        if a is None or not len(a.t):
            continue
        lo = np.searchsorted(a.t, a.t - 60 * _MIN, "left")
        vis = np.where(np.isnan(a.vis), -np.inf, a.vis)
        tmp = np.where(np.isnan(a.tmpc), -np.inf, a.tmpc)
        alt = np.where(np.isnan(a.altim), np.inf, a.altim)
        past = lambda v, f: np.array([f(v[i:j + 1]) for j, i in enumerate(lo)])
        with np.errstate(invalid="ignore"):
            cols = [past(vis, np.max) - a.vis, past(tmp, np.max) - a.tmpc, a.altim - past(alt, np.min)]
        cols = [np.where(np.isfinite(c), c, np.nan) for c in cols]
        gust = np.where(np.isnan(a.gust), a.sknt, a.gust)
        parts.append((a.t, np.full(len(a.t), k), a.vis, a.snow, *cols, gust))
    t, k, vis, snow, dv, dt, dp, gust = (np.concatenate(c) for c in zip(*parts))
    o = np.argsort(t, kind="stable")
    return {"t": t[o], "k": k[o], "vis": vis[o], "snow": snow[o].astype(bool),
            "vis_drop": dv[o], "temp_drop": dt[o], "pres_jump": dp[o], "gust": gust[o]}


def separations(st: pd.DataFrame):
    """East and north km from every station (column) to every station (row)."""
    lat, lon = st["lat"].to_numpy(float), st["lon"].to_numpy(float)
    dy = radarfx.KM_PER_DEG * (lat[:, None] - lat)
    dx = radarfx.KM_PER_DEG * (lon[:, None] - lon) * np.cos(np.radians((lat[:, None] + lat) / 2))
    return dx, dy


def impact_at(issue_ns: int, u, v, rows, rep: dict, dx, dy) -> np.ndarray:
    """COLUMNS for stations `rows` with radar motion (u, v) in km/min."""
    out = np.full((len(rows), len(COLUMNS)), np.nan)
    a, b = np.searchsorted(rep["t"], [issue_ns - LOOKBACK_MIN * _MIN, issue_ns - features.OBS_CUTOFF_MIN * _MIN + 1])
    if b <= a:
        return out
    k, age = rep["k"][a:b], (issue_ns - rep["t"][a:b]) / _MIN
    r = {c: rep[c][a:b] for c in ("vis", "snow", "vis_drop", "temp_drop", "pres_jump", "gust")}
    snow_low = r["snow"] & (r["vis"] <= 1.0)
    speed = np.hypot(u, v)
    for i in np.flatnonzero(np.isfinite(speed) & (speed >= MIN_SPEED)):
        x, y = dx[rows[i], k], dy[rows[i], k]
        along = (x * u[i] + y * v[i]) / speed[i]
        cross = np.abs(x * v[i] - y * u[i]) / speed[i]
        due = along / speed[i] - age
        track = (cross <= TRACK_KM) & (along >= MIN_KM) & (along <= MAX_KM)
        c = 0
        for lo, hi in WINDOWS.values():
            m = track & (due > lo) & (due <= hi)
            out[i, c] = m.sum()
            if m.any():
                out[i, c + 1] = _best(r["vis"][m], np.min)
                out[i, c + 2] = snow_low[m].mean()
                for j, s in enumerate(("vis_drop", "temp_drop", "pres_jump", "gust"), start=3):
                    out[i, c + j] = _best(r[s][m], np.max)
            c += len(STATS)
        hit = track & snow_low & (r["vis_drop"] >= 2.0) & (due > WINDOWS["1h"][0])
        out[i, c] = due[hit].min() if hit.any() else np.nan
    return out


def _best(x, f):
    x = x[~np.isnan(x)]
    return f(x) if len(x) else np.nan


def build_winter(winter: int, log=print) -> Path:
    from .pipeline import load_metars
    if winter in config.SPLITS["holdout"] or winter in config.SPLITS["live"]:
        raise ValueError(f"development winters only, not {winter}")
    st = pd.read_csv(config.PROCESSED / "stations_v1.csv")
    st = st[st["covers_study"]].reset_index(drop=True)
    names = list(st["station"])
    d = pd.read_parquet(radarfx.path_for(winter), columns=["station", "issue", "radar_u", "radar_v"])
    rep = report_table(features.prepare_obs(load_metars(names, winter)), names)
    dx, dy = separations(st)
    row = d["station"].astype(str).map({s: k for k, s in enumerate(names)}).to_numpy(int)
    issue = pd.DatetimeIndex(pd.to_datetime(d["issue"], utc=True)).as_unit("ns").asi8
    u, v = d["radar_u"].to_numpy(float), d["radar_v"].to_numpy(float)
    out = np.full((len(d), len(COLUMNS)), np.nan, np.float32)
    for t, i in pd.Series(np.arange(len(d))).groupby(issue).indices.items():
        out[i] = impact_at(int(t), u[i], v[i], row[i], rep, dx, dy)
    res = pd.concat([d[["station", "issue"]], pd.DataFrame(out, columns=COLUMNS)], axis=1)
    res["version"] = VERSION
    res.to_parquet(path_for(winter), index=False)
    log(f"{winter}: {len(res)} rows, reports due within 1 h in {(res['impact_n_1h'] > 0).mean():.0%} -> {path_for(winter)}")
    return path_for(winter)


def join_impact(df: pd.DataFrame, winter: int) -> pd.DataFrame:
    x = pd.read_parquet(path_for(winter))
    if x["version"].iloc[0] != VERSION:
        raise RuntimeError(f"radar_impact_{winter} is from another version; rebuild it")
    if len(x) != len(df) or not (x["station"].astype(str).to_numpy() == df["station"].astype(str).to_numpy()).all() or \
            not (pd.to_datetime(x["issue"], utc=True).to_numpy() == pd.to_datetime(df["issue"], utc=True).to_numpy()).all():
        raise RuntimeError(f"radar_impact_{winter} rows do not line up with the frame")
    attrs = dict(df.attrs)
    df = pd.concat([df.reset_index(drop=True), x[COLUMNS]], axis=1)
    df.attrs = attrs
    return df
