# AI-assisted (Claude), 2026-12-26, see ai_log.md
import numpy as np
import pandas as pd

from squallnet import daylight


def test_sun_elevation_at_known_times():
    t = pd.DatetimeIndex(["2024-03-20 12:07", "2024-12-21 12:00", "2024-12-21 00:00"], tz="UTC")
    e = daylight.sun_elevation([0.0, 43.0, 43.0], [0.0, 0.0, 0.0], t)
    np.testing.assert_allclose(e, [90.0, 90 - 43 - 23.44, -70.4], atol=1.0)


def test_shifts_remove_a_planted_night_bias():
    rng = np.random.default_rng(0)
    n = 200_000
    night, p = rng.random(n) < 0.5, rng.uniform(0.001, 0.05, n)
    truth = np.where(night, 0.5 * p, 1.2 * p)
    y, w = (rng.random(n) < truth).astype(float), rng.choice([1.0, 5.0], n)
    s = daylight.fit_shifts(p, y, w, night)
    assert s[0] < -0.4 and s[1] > 0.05
    q = daylight.shift(p, night, s)
    for g in (night, ~night):
        assert abs(np.average(q[g], weights=w[g]) / np.average(y[g], weights=w[g]) - 1) < 1e-6


def test_group_without_onsets_is_left_alone():
    p, y = np.full(10, 0.01), np.zeros(10)
    assert daylight.fit_shifts(p, y, np.ones(10), np.arange(10) < 5) == (0.0, 0.0)
