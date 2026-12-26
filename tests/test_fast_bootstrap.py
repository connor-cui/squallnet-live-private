# AI-assisted (Claude), 2026-12-26, see ai_log.md
import numpy as np
import pandas as pd

from squallnet.challenger import FastAPBootstrap
from squallnet.evaluate import average_precision


def test_bootstrap_matches_reweighted_average_precision():
    rng = np.random.default_rng(5)
    n = 4000
    d = pd.DataFrame({"issue": pd.Timestamp("2022-01-01", tz="UTC") + pd.to_timedelta(rng.integers(0, 40, n), "D"),
                      "y": rng.random(n) < 0.01, "weight": rng.choice([1.0, 7.5], n),
                      "fine": rng.random(n), "tied": rng.integers(0, 6, n).astype(float)})
    d.loc[rng.random(n) < 0.05, "tied"] = np.nan
    d.loc[d.index[d["y"]][:2], "tied"] = np.nan
    fb = FastAPBootstrap(d, "y", {"fine": "fine", "tied": "tied"})
    for mult in (None, rng.integers(0, 4, fb.n_days).astype(float)):
        w = d["weight"].to_numpy() * (1.0 if mult is None else mult[fb.day_code])
        want = [average_precision(d[c].to_numpy(), d["y"].to_numpy(), w) for c in ("fine", "tied")]
        np.testing.assert_allclose(fb.point(mult), want, rtol=1e-12)
