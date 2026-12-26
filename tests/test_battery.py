# AI-assisted (Claude), 2026-12-26, see ai_log.md
import numpy as np
import pandas as pd

from squallnet import battery


def _rows():
    st = pd.read_csv(battery.config.PROCESSED / "stations_v1.csv")["station"].head(40)
    issues = pd.date_range("2022-01-01 00:20", periods=72, freq="h", tz="UTC")
    d = pd.MultiIndex.from_product([issues, st], names=["issue", "station"]).to_frame(index=False)
    rng = np.random.default_rng(3)
    d["station"], d["weight"], d["winter"] = d["station"].astype("category"), 1.0, 2021
    for h in battery.HORIZONS:
        d[f"y_{h}"] = 0
        d[f"m_p{h}"] = rng.random(len(d))
    hit = (d["issue"] == issues[30]) & d["station"].isin(st[:4])
    d.loc[hit, [f"y_{h}" for h in battery.HORIZONS]] = 1
    return d


def test_oracles_never_lower_ap_and_area_contains_its_own_station():
    d = _rows()
    o = battery.oracles(d, "m", 60)
    for k in ("right_day", "right_hour", "right_area_300km", "right_area_40km"):
        assert o[k]["ap"] >= o["as_is"] - 1e-12
    near = battery._near_onset(d, 60, 40)
    assert near[d["y_60"].to_numpy(bool)].all() and not near[(d["issue"] != d["issue"].iloc[30 * 40]).to_numpy()].any()


def test_day_leverage_with_identical_models_is_zero():
    d = _rows()
    for h in battery.HORIZONS:
        d[f"n_p{h}"] = d[f"m_p{h}"]
    r = battery.day_leverage(d, "n", "m", 60)
    assert r["diff"] == 0 and r["onset_days"] == 1


def test_false_alarm_anatomy_separates_near_misses_from_empty_alarms():
    d = _rows()
    d["m_p60"] = 0.0
    d["vis_min_60"], d["radar_cov10"], d["radar_ring0_25_max"], d["radar_eta_min"] = 10.0, 0.0, 5.0, 240.0
    first = d.index[d["y_60"] == 1][0]
    late = d.index[(d["station"] == d.at[first, "station"]) & (d["issue"] == d.at[first, "issue"] - pd.Timedelta(hours=1))][0]
    far = d.index[(d["station"] == d.at[first, "station"]) & (d["issue"] == d["issue"].iloc[0])][0]
    d.loc[late, "y_180"] = 1
    d.loc[[first, late, far], "m_p60"] = [0.9, 0.8, 0.7]
    r = battery.false_alarm_anatomy(d, "m", alarms_per_event=0.75)
    assert r["hits"] == 1
    assert r["rows"] == {"onset 1-3 h later": 1, "echo did not come": 1}
