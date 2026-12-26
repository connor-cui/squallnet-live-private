# AI-assisted (Claude), 2026-12-26, see ai_log.md
"""Strict squalls as a small correction to a model of any collapse.

The catalogue holds about five times as many collapses as strict squalls. The
first stage learns any collapse from all of them; the second starts from its
log-odds and may only add a few very shallow, strongly shrunk trees that say how
a strict squall differs. Training rows get first-stage scores from a model that
never saw their winter."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .dataset import HORIZONS
from .model_v3 import any_event_targets

BROAD_TREES = 300
STRICT = dict(num_leaves=4, max_depth=2, learning_rate=0.01, reg_lambda=50.0, n_estimators=1500)


def _log_odds(m, X):
    p = np.clip(m.predict_proba(X)[:, 1], 1e-8, 1 - 1e-8)
    return np.log(p / (1 - p))


class TwoStageGBM:
    def __init__(self, features: list, catalog: pd.DataFrame, params: dict, seed: int = 0, broad_trees: int = BROAD_TREES):
        self.features, self.catalog, self.broad_trees = list(features), catalog, broad_trees
        self.params = {**params, "random_state": seed}

    def _broad(self, X, y, w):
        import lightgbm as lgb
        return lgb.LGBMClassifier(**{**self.params, "n_estimators": self.broad_trees, "metric": "binary_logloss"}).fit(X, y, sample_weight=w)

    def fit(self, train, valid):
        import lightgbm as lgb
        X, Xv = train[self.features].astype(np.float32), valid[self.features].astype(np.float32)
        w, winter = train["weight"].to_numpy(float), train["winter"].to_numpy()
        broad = any_event_targets(train, self.catalog)
        self.broad, self.strict, self.shift = {}, {}, {}
        for h in HORIZONS:
            y, z = broad[f"y_any_{h}"].to_numpy(), train[f"y_{h}"].to_numpy(int)
            start = np.empty(len(X))
            for k in np.unique(winter):
                out = winter == k
                start[out] = _log_odds(self._broad(X[~out], y[~out], w[~out]), X[out])
            self.broad[h] = self._broad(X, y, w)
            self.shift[h] = float(np.log(np.average(z, weights=w) / np.average(y, weights=w)))
            m = lgb.LGBMClassifier(**{**self.params, **STRICT})
            m.fit(X, z, sample_weight=w, init_score=start + self.shift[h],
                  eval_set=[(Xv, valid[f"y_{h}"])], eval_sample_weight=[valid["weight"]],
                  eval_init_score=[_log_odds(self.broad[h], Xv) + self.shift[h]],
                  callbacks=[lgb.early_stopping(150, first_metric_only=True, verbose=False)])
            self.strict[h] = m
        return self

    def predict(self, df):
        X = df[self.features].astype(np.float32)
        p = [1 / (1 + np.exp(-(_log_odds(self.broad[h], X) + self.shift[h] + self.strict[h].predict(X, raw_score=True))))
             for h in HORIZONS]
        return pd.DataFrame(np.maximum.accumulate(np.column_stack(p), axis=1), columns=[f"p_{h}" for h in HORIZONS], index=df.index)
