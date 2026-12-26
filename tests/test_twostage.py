# AI-assisted (Claude), 2026-12-26, see ai_log.md
import numpy as np
import pandas as pd

from squallnet.challenger import TunedGBM
from squallnet.evaluate import average_precision
from squallnet.twostage import HORIZONS, TwoStageGBM


def _winter(winter, rng, n_st=20, n_t=200):
    t = pd.date_range(f"{winter}-12-01", periods=n_t, freq="3h", tz="UTC")
    d = pd.MultiIndex.from_product([[f"S{i}" for i in range(n_st)], t], names=["station", "issue"]).to_frame(index=False)
    d["a"], d["b"] = rng.normal(size=len(d)), rng.normal(size=len(d))
    fall = rng.random(len(d)) < 1 / (1 + np.exp(3.5 - 2.0 * d["a"]))
    strict = fall & (rng.random(len(d)) < 1 / (1 + np.exp(1.5 - 1.5 * d["b"])))
    d["winter"], d["weight"] = winter, 1.0
    for h in HORIZONS:
        d[f"y_{h}"] = strict.astype(int)
    cat = pd.DataFrame({"station": d["station"][fall], "onset": d["issue"][fall] + pd.Timedelta(minutes=20), "winter": winter})
    return d, cat


def test_two_stage_learns_both_the_collapse_and_what_makes_it_strict():
    rng = np.random.default_rng(1)
    parts = [_winter(w, rng) for w in (2020, 2021, 2022, 2023)]
    train = pd.concat([d for d, _ in parts[:2]], ignore_index=True)
    cat = pd.concat([c for _, c in parts[:2]], ignore_index=True)
    valid, test = parts[2][0], parts[3][0]
    params = {**TunedGBM(seed=0).params, "min_child_samples": 20, "n_jobs": 1}
    m = TwoStageGBM(["a", "b"], cat, params, broad_trees=60).fit(train, valid)
    p = m.predict(test)
    y = test["y_60"].to_numpy(bool)
    w = np.ones(len(test))
    broad_only = m.broad[60].predict_proba(test[["a", "b"]].astype(np.float32))[:, 1]
    assert average_precision(p["p_60"].to_numpy(), y, w) > average_precision(broad_only, y, w) * 1.1
    assert (np.diff(p.to_numpy(), axis=1) >= 0).all()
    assert 0.5 < p["p_60"].mean() / y.mean() < 2
