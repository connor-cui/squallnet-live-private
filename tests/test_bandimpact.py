# AI-assisted (Claude), 2026-12-26, see ai_log.md
import numpy as np
import pandas as pd

from squallnet import bandimpact as bi
from squallnet import features


def _obs(times, vis, tmpc=None, snow=True):
    n = len(times)
    return pd.DataFrame({"vis_mi": vis, "sknt": 10.0, "gust_kt": [25.0] * n, "tmpc": tmpc if tmpc is not None else [-2.0] * n,
                         "dwpc": -5.0, "drct": 280.0, "altim_hpa": np.linspace(1010, 1012, n), "wx": ["SN" if snow else ""] * n},
                        index=pd.DatetimeIndex(times))


ISSUE = pd.Timestamp("2022-01-10 12:20", tz="UTC")
# B lies 80 km east of A; C lies 80 km north of B
ST = pd.DataFrame({"station": ["A", "B", "C"], "lat": [43.0, 43.0, 43.0 + 80 / 111.2],
                   "lon": [-78.0, -78.0 + 80 / (111.2 * np.cos(np.radians(43.0))), -77.0]})


def _run(obs_a, u=1.0, v=0.0):
    rep = bi.report_table(features.prepare_obs({"A": obs_a}), list(ST["station"]))
    x = bi.impact_at(ISSUE.value, np.full(3, u), np.full(3, v), np.arange(3), rep, *bi.separations(ST))
    return pd.DataFrame(x, columns=bi.COLUMNS, index=ST["station"])


def _t(*ages):
    return [ISSUE - pd.Timedelta(minutes=a) for a in ages]


def test_band_that_collapsed_visibility_upstream_is_due_downstream():
    r = _run(_obs(_t(90, 30), [10.0, 0.25], tmpc=[0.0, -4.0]))
    b = r.loc["B"]                                  # 80 min of travel, 30 min old: due in 50 min
    assert b["impact_vis_min_1h"] == 0.25 and b["impact_vis_drop_1h"] == 9.75 and b["impact_temp_drop_1h"] == 4.0
    assert abs(b["impact_eta_collapse"] - 50) < 1.5
    assert r.loc["A", "impact_n_1h"] == 0           # its own report is never used
    assert r.loc["C", "impact_n_1h"] == 0           # 80 km off the track


def test_motion_away_from_the_station_gives_nothing():
    assert _run(_obs(_t(30), [0.25]), u=-1.0).loc["B", "impact_n_1h"] == 0


def test_reports_after_the_cutoff_do_not_change_anything():
    early = _obs(_t(90, 30), [10.0, 0.5])
    late = pd.concat([early, _obs(_t(5, -20), [0.1, 0.1])])
    pd.testing.assert_frame_equal(_run(early), _run(late))
