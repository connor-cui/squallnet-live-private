# AI-assisted (Claude), 2026-12-26, see ai_log.md
"""Wide evaluation of cached development predictions, and oracle tests that
locate the lost skill (wrong day, wrong area, wrong station or wrong hour).

Reads only cached fold predictions and a few feature columns, so it fits in
about 1 GB. Development winters only; nothing here is a verdict."""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from . import config
from .challenger import CACHE, DEV_WINTERS, _guard, fold_plan
from .diagnostics import calibration, discrimination
from .evaluate import PlattCalibrator, average_precision

HORIZONS = (30, 60, 120, 180)
ROWS = ["station", "issue", "weight", "event_day", "winter", "tau_min"] + [f"y_{h}" for h in HORIZONS]
CONTEXT = ["ssp_max_1h", "ssp_max_3h", "vis_last", "vis_min_60", "snow_60", "up_n_snow_lowvis_60", "hrrr_refc_max_3h",
           "instability", "rh_0_2km", "wind_0_2km", "tw2_c", "dpres_60", "dtemp_60"]
RADAR = ["radar_cov10", "radar_cov100", "radar_eta_min", "radar_motion_ok", "radar_ring0_25_max",
         "obj_eta_min", "obj_miss_km"]


def cached(name: str, winter: int, seed: int) -> pd.DataFrame:
    hits = [p for p in CACHE.glob(f"{name}_test{winter}_seed{seed}_*.parquet")
            if re.fullmatch(rf"{re.escape(name)}_test{winter}_seed{seed}_[0-9a-f]+", p.stem)]
    if len(hits) != 1:
        raise FileNotFoundError(f"{name} test={winter} seed={seed}: {len(hits)} cached files, need exactly 1")
    return pd.read_parquet(hits[0])


def load_rows(winters=DEV_WINTERS) -> pd.DataFrame:
    _guard(winters)
    parts = []
    for w in sorted(winters):
        d = pd.read_parquet(config.PROCESSED / f"features_{w}.parquet", columns=ROWS + CONTEXT)
        r = pd.read_parquet(config.PROCESSED / f"radar_features_{w}.parquet", columns=["station", "issue"] + RADAR)
        if not (r["station"].to_numpy() == d["station"].to_numpy()).all():
            raise RuntimeError(f"radar rows of {w} do not line up")
        parts.append(pd.concat([d, r[RADAR]], axis=1))
    out = pd.concat(parts, ignore_index=True)
    small = CONTEXT + RADAR
    out[small] = out[small].astype(np.float32)
    out["issue"] = pd.to_datetime(out["issue"], utc=True)
    out["station"] = out["station"].astype("category")
    return out


def add_model(rows: pd.DataFrame, name: str, seeds=(0, 1, 2)) -> None:
    """Out-of-fold probabilities (seed mean, Platt on the validation winter),
    written into `rows` as <name>_p<h>, the same way challenger.oof_predictions does."""
    cols = [f"p_{h}" for h in HORIZONS]
    out = np.full((len(rows), len(HORIZONS)), np.nan)
    winter = rows["winter"].to_numpy()
    for f in fold_plan(sorted(DEV_WINTERS)):
        files = [cached(name, f["test"], s) for s in seeds]
        part = {k: [z[z["part"] == k].reset_index(drop=True) for z in files] for k in ("valid", "test")}
        mean = {k: sum(z[cols] for z in v) / len(v) for k, v in part.items()}
        for k, w in (("valid", f["valid"]), ("test", f["test"])):
            here = rows.loc[winter == w, "station"].astype(str).to_numpy()
            if len(here) != len(mean[k]) or not (part[k][0]["station"].astype(str).to_numpy() == here).all():
                raise RuntimeError(f"{name} test={f['test']}: cached {k} rows do not line up")
        cal = PlattCalibrator().fit(mean["valid"], rows[winter == f["valid"]])
        out[winter == f["test"]] = cal.transform(mean["test"]).to_numpy()
    for j, h in enumerate(HORIZONS):
        rows[f"{name}_p{h}"] = out[:, j]


def scores(rows: pd.DataFrame, models) -> dict:
    out = {}
    for m in models:
        for h in HORIZONS:
            y, w, p = rows[f"y_{h}"].to_numpy(bool), rows["weight"].to_numpy(float), rows[f"{m}_p{h}"].to_numpy(float)
            r = discrimination(p, y, w)
            if m != "ssp":
                r["calibration"] = calibration(p, y, w)
            r["by_winter"] = {int(k): average_precision(p[i], y[i], w[i])
                              for k, i in rows.groupby("winter").indices.items()}
            out[f"{m}@{h}"] = r
    return out


def _near_onset(rows: pd.DataFrame, h: int, radius_km: float) -> np.ndarray:
    """True where any station within radius_km has an onset in (issue, issue + h]."""
    st = pd.read_csv(config.PROCESSED / "stations_v1.csv").set_index("station").loc[rows["station"].cat.categories]
    lat, lon = np.radians(st["lat"].to_numpy()), np.radians(st["lon"].to_numpy())
    cosd = np.sin(lat)[:, None] * np.sin(lat) + np.cos(lat)[:, None] * np.cos(lat) * np.cos(lon[:, None] - lon)
    near = 6371 * np.arccos(np.clip(cosd, -1, 1)) <= radius_km
    t, _ = pd.factorize(rows["issue"])
    grid = np.zeros((t.max() + 1, len(st)), bool)
    code = rows["station"].cat.codes.to_numpy()
    grid[t, code] = rows[f"y_{h}"].to_numpy(bool)
    return (grid.astype(np.float32) @ near.astype(np.float32) > 0)[t, code]


def oracles(rows: pd.DataFrame, m: str, h: int) -> dict:
    """AP when the model is told part of the answer. A big jump means that part
    is what the model gets wrong."""
    y, w, p = rows[f"y_{h}"].to_numpy(bool), rows["weight"].to_numpy(float), rows[f"{m}_p{h}"].to_numpy(float)
    day = rows["issue"].dt.normalize()
    hour_hit = rows.groupby("issue")[f"y_{h}"].transform("max").to_numpy(bool)
    masks = {"right_day": pd.Series(y).groupby(day.to_numpy()).transform("max").to_numpy(bool),
             "right_hour": hour_hit}
    for km in (300, 150, 75, 40):
        masks[f"right_area_{km}km"] = _near_onset(rows, h, km)
    out = {"as_is": average_precision(p, y, w)}
    for k, mask in masks.items():
        rate = np.sum(w * (y & mask)) / np.sum(w * mask)
        out[k] = {"ap": average_precision(np.where(mask, p, -1.0), y, w), "ap_no_model": float(rate),
                  "roc_auc_inside": float(roc_auc_score(y[mask], p[mask], sample_weight=w[mask]))}
    return out


def day_ranking(rows: pd.DataFrame, m: str, h: int) -> dict:
    """How well the day's highest forecast separates days with and without an onset."""
    g = rows.assign(day=rows["issue"].dt.normalize()).groupby("day")
    d = pd.DataFrame({"top": g[f"{m}_p{h}"].max(), "hit": g[f"y_{h}"].max(), "w": g["weight"].first()})
    return {"days": len(d), "onset_days": int(d["hit"].sum()),
            "roc_auc": float(roc_auc_score(d["hit"], d["top"], sample_weight=d["w"])),
            "ap": average_precision(d["top"].to_numpy(), d["hit"].to_numpy(bool), d["w"].to_numpy())}


def slices(rows: pd.DataFrame, m: str, h: int) -> dict:
    hour = rows["issue"].dt.hour
    st = pd.read_csv(config.PROCESSED / "stations_v1.csv").set_index("station")["state"]
    eta = rows["radar_eta_min"]
    groups = {"month": rows["issue"].dt.month, "utc_block": (hour // 6 * 6),
              "state": rows["station"].astype(str).map(st),
              "snowing_now": np.where(rows["snow_60"] > 0, "yes", "no"),
              "ssp_band": pd.cut(rows["ssp_max_1h"], [-np.inf, 0, 1, 2, 5, np.inf], labels=["<=0", "0-1", "1-2", "2-5", ">5"]),
              "radar_state": np.select([eta.isna(), eta == 0, eta <= 60, eta <= 180],
                                       ["no motion", "echo here", "arrives <=60", "arrives 60-180"], "nothing coming")}
    out = {}
    for name, key in groups.items():
        out[name] = {}
        for k, i in rows.groupby(np.asarray(key).astype(str)).indices.items():
            y, w, p = (rows[c].to_numpy()[i] for c in (f"y_{h}", "weight", f"{m}_p{h}"))
            n = int(y.sum())
            rate = float(np.average(y, weights=w))
            r = {"rows": len(i), "onset_rows": n, "event_rate": rate,
                 "forecast_to_observed": float(np.average(p, weights=w) / rate) if n else None}
            if n >= 5:
                r["ap"] = average_precision(p.astype(float), y.astype(bool), w.astype(float))
                r["ap_lift"] = r["ap"] / rate
                r["roc_auc"] = float(roc_auc_score(y, p, sample_weight=w))
            out[name][str(k)] = r
    return out


def day_leverage(rows: pd.DataFrame, a: str, b: str, h: int, top: int = 8) -> dict:
    """AP and AP difference with each onset day left out: does one storm carry the result?"""
    day = rows["issue"].dt.strftime("%Y-%m-%d").to_numpy()
    y, w = rows[f"y_{h}"].to_numpy(bool), rows["weight"].to_numpy(float)
    pa, pb = rows[f"{a}_p{h}"].to_numpy(float), rows[f"{b}_p{h}"].to_numpy(float)
    full = average_precision(pa, y, w), average_precision(pb, y, w)
    recs = []
    for d in np.unique(day[y]):
        ww = np.where(day == d, 0.0, w)
        recs.append((d, int(y[day == d].sum()), average_precision(pa, y, ww), average_precision(pb, y, ww)))
    t = pd.DataFrame(recs, columns=["day", "onset_rows", "ap_a", "ap_b"])
    t["diff"] = t["ap_a"] - t["ap_b"]
    pick = t.iloc[(t["diff"] - (full[0] - full[1])).abs().sort_values(ascending=False).index[:top]]
    return {"a": a, "b": b, "ap": full, "diff": full[0] - full[1], "onset_days": len(t),
            "diff_range_leave_one_day_out": [float(t["diff"].min()), float(t["diff"].max())],
            "most_influential_days": pick.round(5).to_dict("records")}


def missed_onsets(rows: pd.DataFrame, m: str, h: int) -> dict:
    """Where the onsets sit in the ranking, and what the well- and badly-ranked ones look like."""
    y, w, p = rows[f"y_{h}"].to_numpy(bool), rows["weight"].to_numpy(float), rows[f"{m}_p{h}"].to_numpy(float)
    o = np.argsort(-p, kind="stable")
    above = np.empty(len(p))
    above[o] = np.cumsum(np.where(y[o], 0.0, w[o]))
    per_event = above[y] / w[y].sum()
    d = rows.loc[y, CONTEXT + RADAR].assign(third=pd.qcut(per_event, 3, labels=["best", "middle", "worst"]).astype(str))
    return {"false_alarms_per_event_at_each_onset": {f"p{q}": float(np.percentile(per_event, q)) for q in (10, 25, 50, 75, 90)},
            "medians_by_rank_third": d.groupby("third").median().astype(float).round(3).to_dict("index")}


def false_alarm_anatomy(rows: pd.DataFrame, m: str, alarms_per_event: float = 5.0) -> dict:
    """What followed the 60-min false alarms among the model's highest forecasts
    (total alarm weight = alarms_per_event x onset weight). The hour after issue
    is read from the same station's row one hour later, so alarms at the end of a
    sampled run are counted as unknown."""
    w, p, y = rows["weight"].to_numpy(float), rows[f"{m}_p60"].to_numpy(float), rows["y_60"].to_numpy(bool)
    o = np.argsort(-p, kind="stable")
    n = int(np.searchsorted(np.cumsum(w[o]), alarms_per_event * w[y].sum())) + 1
    top = np.zeros(len(p), bool)
    top[o[:n]] = True
    key = ["station", "issue"]
    nxt = rows[key + ["vis_min_60", "radar_cov10", "radar_ring0_25_max"]].copy()
    nxt["issue"] -= pd.Timedelta(hours=1)
    nxt.columns = key + ["vis_next", "cov_next", "max_next"]
    cols = key + ["y_60", "y_180", "weight", "radar_cov10", "radar_eta_min", "vis_min_60"]
    near = _near_onset(rows, 60, 50)
    d = rows.loc[top, cols].assign(near=near[top]).astype({"station": str})
    d = d.merge(nxt.astype({"station": str}), on=key, how="left")
    fa = d[~d["y_60"].astype(bool)]
    echo = fa[["radar_cov10", "cov_next"]].max(axis=1) >= 0.15
    kind = np.select(
        [fa["y_180"].astype(bool), fa["near"], fa["vis_next"].isna(), fa["vis_min_60"] <= 1, fa["vis_next"] <= 1,
         (fa["vis_next"] <= 3) & echo, echo],
        ["onset 1-3 h later", "onset within 50 km", "unknown", "visibility already <=1 mi", "visibility <=1 mi, not a strict onset",
         "echo came, visibility 1-3 mi", "echo came, visibility stayed >3 mi"], "echo did not come")
    share = fa.groupby(kind)["weight"].sum() / fa["weight"].sum()
    return {"alarms": int(n), "hits": int(d["y_60"].sum()), "false_alarm_ratio": float(fa["weight"].sum() / d["weight"].sum()),
            "share_of_false_alarm_weight": share.sort_values(ascending=False).round(4).to_dict(),
            "rows": pd.Series(kind).value_counts().to_dict()}


def why_not_strict(rows: pd.DataFrame, m: str, alarms: int = 200) -> dict:
    """For the top 60-min alarms that are not hits: the catalogued event (any class)
    that started at the station within the hour, and the strict conditions it failed.
    The label tested radar only on events that passed everything else."""
    cat = pd.read_parquet(config.PROCESSED / "catalog_final.parquet")
    cat = cat[cat["winter"].isin(rows["winter"].unique())]
    cat["onset"] = pd.to_datetime(cat["onset"], utc=True)
    top = rows.iloc[np.argsort(-rows[f"{m}_p60"].to_numpy(float), kind="stable")[:alarms]]
    fa = top[~top["y_60"].astype(bool)]
    fails = {"fewer than 2 signals": lambda e: e.n_signals < 2, "no recovery in 90 min": lambda e: not e.recovered,
             "synoptic duration": lambda e: bool(e.synoptic), "lake effect": lambda e: bool(e.lake_effect_final),
             "too warm or unknown": lambda e: bool(e.warm), "radar: echo too broad": lambda e: e.radar_class == "broad_echo",
             "radar: no echo or no data": lambda e: e.radar_class in ("no_echo", "radar_missing")}
    count, with_event = dict.fromkeys(fails, 0), 0
    for r in fa.itertuples(index=False):
        ev = cat[(cat["station"] == str(r.station)) & (cat["onset"] > r.issue) & (cat["onset"] <= r.issue + pd.Timedelta(minutes=60))]
        if len(ev):
            with_event += 1
            for k, f in fails.items():
                count[k] += f(next(ev.itertuples(index=False)))
    return {"false_alarms": len(fa), "with_catalogued_non_strict_event": with_event, "conditions_failed": count}


def any_collapse_scores(rows: pd.DataFrame, models, vis_mi: float = 1.0) -> dict:
    """Skill for a plainer target: visibility above vis_mi over the past hour and at
    or below it in the next one (read from the station's row an hour later)."""
    nxt = rows[["station", "issue", "vis_min_60"]].copy()
    nxt["issue"] -= pd.Timedelta(hours=1)
    d = rows.merge(nxt.rename(columns={"vis_min_60": "vis_next"}), on=["station", "issue"], how="left")
    ok = (d["vis_min_60"] > vis_mi).to_numpy() & d["vis_next"].notna().to_numpy()
    y, w = (d["vis_next"] <= vis_mi).to_numpy()[ok], d["weight"].to_numpy(float)[ok]
    rate = float(np.average(y, weights=w))
    ap = {m: average_precision(d[f"{m}_p60"].to_numpy(float)[ok], y, w) for m in models}
    return {"positives": int(y.sum()), "event_rate": rate, "ap": ap, "lift": {m: v / rate for m, v in ap.items()}}


def run(models=("v1", "lgbm_tuned", "lgbm_radar"), seeds=(0, 1, 2), tag: str = "dev") -> dict:
    rows = load_rows()
    for m in models:
        add_model(rows, m, seeds)
    for h in HORIZONS:
        rows[f"ssp_p{h}"] = rows["ssp_max_1h" if h <= 60 else "ssp_max_3h"].astype(float)
    res = {"models": list(models), "seeds": list(seeds), "rows": len(rows),
           "scores": scores(rows, ["ssp", *models])}
    for m in models:
        res[m] = {str(h): {"oracles": oracles(rows, m, h), "day_ranking": day_ranking(rows, m, h),
                           "slices": slices(rows, m, h), "missed_onsets": missed_onsets(rows, m, h)}
                  for h in (60, 180)}
    for m in models:
        res[m]["false_alarms"] = {str(k): false_alarm_anatomy(rows, m, k) for k in (1, 3, 10)}
    res["leverage"] = {f"{m}-{models[0]}@{h}": day_leverage(rows, m, models[0], h) for m in models[1:] for h in (60, 180)}
    out = config.RESULTS / "challengers" / f"battery_{tag}.json"
    out.write_text(json.dumps(res, indent=1, default=float))
    return res
